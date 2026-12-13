import csv
import json
import shutil
from datetime import date
from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit

import pytest

from scripts import setup_taiga
from scripts.taiga_backlog import BacklogError, COLUMNS, EXPECTED, load_backlog, sprint_dates
from scripts.taiga_client import TaigaClient
from tests.test_taiga_client import BASE, response


class TaigaServer:
    """In-memory HTTP fixture using Taiga's response fields and scoped endpoints."""

    def __init__(self):
        self.calls = []
        self.sequence = 100
        self.fail_after_create = None
        self.project = {
            "id": 7, "slug": setup_taiga.DEFAULT_SLUG,
            "is_backlog_activated": True, "is_issues_activated": True, "default_points": 90,
            "my_permissions": sorted(setup_taiga.READ_PERMISSIONS
                                     | set(setup_taiga.CREATE_PERMISSION.values()) | {"modify_us"}),
        }
        self.data = {
            "memberships": [{"id": 1, "user": 42, "role": 20, "is_user_active": True}],
            "roles": [{"id": 20, "name": "Development", "computable": True},
                      {"id": 21, "name": "Stakeholder", "computable": False}],
            "userstory-statuses": [{"id": 31, "name": "New", "is_closed": False}],
            "task-statuses": [{"id": 41, "name": "New", "is_closed": False}],
            "issue-statuses": [{"id": 51, "name": "Closed", "is_closed": True}],
            "issue-types": [{"id": 61, "name": "Bug"}],
            "priorities": [{"id": 71, "name": "High"}],
            "severities": [{"id": 81, "name": "Important"}],
            "points": [{"id": key, "value": value}
                       for key, value in [(90, None), (92, 2), (93, 3), (95, 5)]],
            **{key: [] for key in TaigaClient.WRITABLE},
        }

    def open(self, request, timeout):
        method = request.get_method()
        url = urlsplit(request.full_url)
        path = url.path.removeprefix("/api/v1/")
        self.calls.append((method, path))
        assert request.get_header("Authorization") == "Bearer mock-bearer"
        if path == "users/me":
            return response({"id": 42})
        if path == "projects/by_slug":
            assert parse_qs(url.query) == {"slug": [self.project["slug"]]}
            return response(self.project)
        resource, _, record_id = path.partition("/")
        records = self.data[resource]
        if method == "GET":
            if record_id:
                return response(next(record for record in records if record["id"] == int(record_id)))
            assert parse_qs(url.query) == {"project": ["7"]}
            return response(records)
        payload = json.loads(request.data)
        if method == "PATCH":
            record = next(record for record in records if record["id"] == int(record_id))
            assert payload.pop("version") == record["version"]
            record.update(payload)
            record["version"] += 1
        else:
            assert method == "POST"
            assert payload["project"] == self.project["id"]
            self.sequence += 1
            record = {"id": self.sequence, "ref": self.sequence - 100, "version": 1, **payload}
            records.append(record)
        if resource == "userstories":
            points = {option["id"]: option["value"] for option in self.data["points"]}
            record["total_points"] = sum(points[point] or 0 for point in record["points"].values())
        if method == "POST" and self.fail_after_create == resource:
            self.fail_after_create = None
            raise URLError("simulated connection loss after commit")
        return response(record)

    def writes(self):
        return [call for call in self.calls if call[0] in {"POST", "PATCH"}]


@pytest.fixture
def local_root(tmp_path):
    shutil.copytree(setup_taiga.ROOT / "docs", tmp_path / "docs")
    return tmp_path


@pytest.fixture
def remote(monkeypatch):
    server = TaigaServer()
    monkeypatch.setenv("TAIGA_API_URL", BASE)
    monkeypatch.setenv("TAIGA_AUTH_TOKEN", "mock-bearer")
    monkeypatch.setenv("TAIGA_PROJECT_SLUG", setup_taiga.DEFAULT_SLUG)
    monkeypatch.setattr(setup_taiga, "TaigaClient", lambda url, **kwargs: TaigaClient(
        url, opener=server, **kwargs))
    return server


def command(root, mode, *args):
    return setup_taiga.main([mode, "--start-date", "2030-04-01", *args], root=root)


def modify_csv(root, change):
    path = root / "docs/agile/product-backlog.csv"
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    change(rows)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def test_backlog_parsing_and_sprint_allocation(local_root):
    backlog = load_backlog(local_root)
    assert backlog.stories["US-03"].title == "Authenticate users"
    assert backlog.stories["US-03"].dependencies == ("US-02",)
    assert backlog.task_count == sum(len(story.tasks) for story in backlog.stories.values())
    assert tuple((len(sprint.stories), sum(backlog.stories[key].points for key in sprint.stories))
                 for sprint in backlog.sprints) == EXPECTED
    dates = sprint_dates(date(2030, 4, 1), 14)
    assert dates[1] == ("2030-04-01", "2030-04-14")
    assert dates[2] == ("2030-04-15", "2030-04-28")


def test_validate_default_never_contacts_the_api(local_root, remote):
    assert setup_taiga.main([], root=local_root) == 0
    assert remote.calls == []


@pytest.mark.parametrize("change, message", [
    (lambda rows: rows.pop(), "25 unique"),
    (lambda rows: rows[0].update({"Story points": "5"}), "93 story points"),
    (lambda rows: rows[0].update({"Dependencies": "US-99"}), "invalid dependency"),
    (lambda rows: rows[0].update({"Title": "Changed title"}), "Markdown and CSV disagree for US-01"),
])
def test_validation_rejects_backlog_drift(local_root, change, message):
    modify_csv(local_root, change)
    with pytest.raises(BacklogError, match=message):
        load_backlog(local_root)


def test_validation_rejects_conflicting_sprint_allocation(local_root):
    path = local_root / "docs/agile/sprint-planning.md"
    path.write_text(path.read_text(encoding="utf-8").replace("US-01, US-06", "US-12, US-06", 1),
                    encoding="utf-8")
    with pytest.raises(BacklogError, match="disagrees with the backlog allocation"):
        load_backlog(local_root)


def test_dry_run_previews_all_work_without_http_writes(local_root, remote, capsys):
    assert command(local_root, "dry-run") == 0
    output = capsys.readouterr().out
    for phrase in ("CREATE US-01", "task for US-03", "historical Flask-Login issue", "2030-04-14"):
        assert phrase in output
    assert remote.writes() == []
    assert not (local_root / "docs/agile/taiga-story-mapping.md").exists()


def test_apply_requires_approval_and_available_permissions(local_root, remote, capsys):
    assert command(local_root, "apply") == 1
    assert remote.calls == []
    remote.project["my_permissions"].remove("add_task")
    assert command(local_root, "apply", "--approve") == 1
    assert "add_task" in capsys.readouterr().err
    assert remote.writes() == []


def test_mock_apply_maps_estimates_links_bug_and_is_repeatable(local_root, remote):
    backlog = load_backlog(local_root)
    assert command(local_root, "apply", "--approve", "--assign", "US-03=42") == 0
    assert len(remote.writes()) == 5 + 25 + backlog.task_count + 1
    stories = remote.data["userstories"]
    assert sum(story["total_points"] for story in stories) == 93
    assert all(len(story["points"]) == 1 and story["status"] == 31 for story in stories)
    assert next(story for story in stories if story["subject"].startswith("US-03"))["assigned_to"] == 42
    assert all(task["status"] == 41 for task in remote.data["tasks"])
    issue = remote.data["issues"][0]
    assert issue["status"] == 51 and issue["severity"] == 81 and issue["type"] == 61
    assert f"/us/{stories[0]['ref']}" in issue["description"]
    mapping = (local_root / "docs/agile/taiga-story-mapping.md").read_text(encoding="utf-8")
    assert f"| US-01 | {stories[0]['id']} | #{stories[0]['ref']} |" in mapping
    assert command(local_root, "verify") == 0
    writes = remote.writes()
    assert command(local_root, "apply", "--approve") == 0
    assert remote.writes() == writes


@pytest.mark.parametrize("resource", ["milestones", "userstories", "tasks", "issues"])
def test_duplicate_records_block_apply(local_root, remote, resource, capsys):
    assert command(local_root, "apply", "--approve") == 0
    original = remote.data[resource][0]
    remote.data[resource].append({**original, "id": 90000})
    writes = remote.writes()
    assert command(local_root, "apply", "--approve") == 1
    assert "Duplicate matches" in capsys.readouterr().err
    assert remote.writes() == writes


def test_points_require_an_unambiguous_computable_role(local_root, remote, capsys):
    remote.data["roles"][1]["computable"] = True
    assert command(local_root, "dry-run") == 1
    assert "--estimation-role" in capsys.readouterr().err
    assert command(local_root, "apply", "--approve", "--estimation-role", "21") == 0
    assert all(set(story["points"]) == {"21"} for story in remote.data["userstories"])
    assert sum(story["total_points"] for story in remote.data["userstories"]) == 93


def test_verify_reports_missing_records_and_never_writes_project_data(local_root, remote):
    assert command(local_root, "verify") == 1
    report = (local_root / "reports/taiga-verification.md").read_text(encoding="utf-8")
    assert "Managed stories: 0/25" in report
    assert "Missing US-03" in report
    assert "Historical issue: missing" in report
    assert not remote.writes()
    assert not (local_root / "docs/agile/taiga-story-mapping.md").exists()


def test_apply_preserves_existing_story_until_explicitly_authorized(local_root, remote):
    assert command(local_root, "apply", "--approve") == 0
    story = remote.data["userstories"][0]
    story["description"] = "Manual edit"
    story["tags"] = ["priority:should", ["team-tag", "#211abc"]]
    story["points"]["21"] = 92
    story["total_points"] += 2
    assert command(local_root, "apply", "--approve") == 1
    assert story["description"] == "Manual edit"
    assert command(local_root, "apply", "--approve", "--update-existing", "US-01") == 0
    assert story["version"] == 2 and story["total_points"] == 3
    assert story["points"]["21"] == 90
    assert ["team-tag", "#211abc"] in story["tags"]
    assert "priority:must" in story["tags"] and "priority:should" not in story["tags"]


def test_unknown_explicit_assignee_blocks_apply(local_root, remote, capsys):
    assert command(local_root, "apply", "--approve", "--assign", "US-03=999") == 1
    assert "not an active project member" in capsys.readouterr().err
    assert not remote.writes()


def test_reapply_after_ambiguous_network_failure_does_not_repeat_a_committed_create(local_root, remote, capsys):
    remote.fail_after_create = "userstories"
    assert command(local_root, "apply", "--approve") == 1
    assert "Stopped at US-01 after 5 confirmed writes" in capsys.readouterr().err
    assert len(remote.data["userstories"]) == 1
    assert not (local_root / "docs/agile/taiga-story-mapping.md").exists()
    assert command(local_root, "apply", "--approve") == 0
    assert len(remote.data["userstories"]) == 25


def test_overlapping_unrelated_milestone_blocks_writes(local_root, remote, capsys):
    remote.data["milestones"].append({
        "id": 700, "name": "Another delivery", "slug": "another-delivery",
        "estimated_start": "2030-04-08", "estimated_finish": "2030-04-22",
    })
    assert command(local_root, "apply", "--approve") == 1
    assert "overlaps another Taiga milestone" in capsys.readouterr().out
    assert not remote.writes()
