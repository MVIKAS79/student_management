"""Validate, preview, apply or verify the documented backlog in an existing project."""

import argparse
import csv
import getpass
import hashlib
import os
import re
import sys
import warnings
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from .taiga_backlog import BacklogError, load_backlog, normalize, sprint_dates
from .taiga_client import TaigaClient, TaigaError

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_API = "https://api.taiga.io/api/v1"
DEFAULT_SLUG = "mvikas79-student-management-system"
STORY_PREFIX = re.compile(r"^\[?(US-[0-9]{2})(?=\s|[:\]–—-]|$)", re.I)
READ_PERMISSIONS = {"view_project", "view_us", "view_tasks", "view_milestones", "view_issues"}
CREATE_PERMISSION = {
    "milestones": "add_milestone", "userstories": "add_us",
    "tasks": "add_task", "issues": "add_issue",
}
ISSUE_TAG = "historical-flask-login-user-loader"


@dataclass(frozen=True)
class Ref:
    key: object


@dataclass
class Operation:
    resource: str
    key: object
    payload: dict
    label: str
    version: int | None = None


@dataclass
class Plan:
    records: dict = field(default_factory=dict)
    operations: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    differences: list = field(default_factory=list)
    blockers: list = field(default_factory=list)

    def add(self, resource, key, payload, label, version=None):
        self.operations.append(Operation(resource, key, payload, label, version))
        self.notes.append(f"{'CREATE' if version is None else 'UPDATE'} {label}")


def require_permissions(project, required):
    permissions = project.get("my_permissions")
    if not isinstance(permissions, list) or not all(isinstance(item, str) for item in permissions):
        raise TaigaError("The project did not provide the current user's permission list.")
    missing = required.difference(permissions)
    if missing:
        raise TaigaError("Taiga project permissions missing: " + ", ".join(sorted(missing)) + ".")


def tags(record):
    result = []
    for item in record.get("tags") or []:
        if isinstance(item, str):
            result.append(item)
        elif isinstance(item, list) and item and isinstance(item[0], str):
            result.append(item[0])
        else:
            raise TaigaError("Taiga returned an invalid tag entry.")
    return result


def unique(records, predicate, label):
    matches = [record for record in records if predicate(record)]
    if len(matches) > 1:
        raise TaigaError(f"Duplicate matches for {label}. Resolve the ambiguity in Taiga.")
    return matches[0] if matches else None


def settings_option(records, label, names, *, closed=None, default=None):
    choices = [record for record in records if closed is None or record.get("is_closed") is closed]
    for name in names:
        match = unique(choices, lambda row: name in (str(row.get("name", "")).casefold(),
                                                   str(row.get("slug", "")).casefold()), label)
        if match:
            return match["id"]
    if closed is False and choices:
        match = next((row for row in choices if row["id"] == default), None)
        return (match or min(choices, key=lambda row: (row.get("order") or 0, row["id"])))["id"]
    if closed is True and len(choices) == 1:
        return choices[0]["id"]
    raise TaigaError(f"Configure an unambiguous {label} in the Taiga project settings.")


def point_configuration(data, selected):
    roles = [role for role in data["roles"] if role.get("computable") is True]
    if selected is not None:
        choices = [role for role in roles if selected.casefold() == role.get("name", "").casefold()
                   or selected == str(role["id"])]
    else:
        choices = roles
    if len(choices) != 1:
        available = ", ".join(str(role["id"]) for role in roles) or "none"
        raise TaigaError(f"Select one computable estimation role with --estimation-role. Available IDs: {available}.")
    points = {}
    for value in (2, 3, 5):
        match = unique(data["points"], lambda row: type(row.get("value")) in (int, float)
                       and row["value"] == value, f"{value}-point option")
        if not match:
            raise TaigaError(f"The Taiga project lacks a {value}-point option.")
        points[value] = match["id"]
    role_id = choices[0]["id"]
    other_roles = [str(role["id"]) for role in roles if role["id"] != role_id]
    return str(role_id), points, other_roles


def neutral_point(options):
    for value in (0, None):
        choices = [item for item in options if item.get("value") == value]
        if len(choices) == 1:
            return choices[0]["id"]
    raise TaigaError("Configure an unambiguous zero or unset point option for other estimation roles.")


def replacement_points(current, chosen_role, option, options):
    points = {chosen_role: option}
    by_id = {str(item["id"]): item.get("value") for item in options}
    for role, old_option in (current.get("points") or {}).items():
        if old_option is None:
            continue
        if str(old_option) not in by_id:
            raise TaigaError("An existing story has a point option absent from the project.")
        if role == chosen_role or not by_id[str(old_option)]:
            continue
        points[role] = neutral_point(options)
    return points


def matches_sprint(record, sprint):
    name = normalize(record.get("name", ""))
    aliases = (sprint.title, sprint.alias, f"Sprint {sprint.number} - " + sprint.alias.split(" — ", 1)[1])
    return record.get("slug") == sprint.slug or name in {normalize(alias) for alias in aliases}


def story_index(records, known):
    by_key = {}
    for record in records:
        match = STORY_PREFIX.match(record.get("subject", "").lstrip())
        key = match[1].upper() if match else None
        identifiers = {tag[6:].upper() for tag in tags(record) if tag.startswith("local-us-")}
        if key:
            identifiers.add(key)
        relevant = identifiers.intersection(known)
        if relevant:
            if len(identifiers) != 1:
                raise TaigaError("A remote story has conflicting stable identifiers.")
            key = relevant.pop()
            if key in by_key:
                raise TaigaError(f"Duplicate matches for {key}. Resolve the ambiguity in Taiga.")
            by_key[key] = record
    return by_key


def task_tag(story, title):
    digest = hashlib.sha256(normalize(title).encode()).hexdigest()[:16]
    return f"local-task-{story.lower()}-{digest}"


def inspect(client, project, backlog):
    if project.get("is_backlog_activated") is not True or project.get("is_issues_activated") is not True:
        raise TaigaError("Enable the Scrum backlog and Issues in the existing Taiga project.")
    require_permissions(project, READ_PERMISSIONS)
    project_id = project["id"]
    data = {key: client.project_records(key, project_id) for key in sorted(client.RESOURCES)}
    for resource, records in data.items():
        ids = [item.get("id") for item in records]
        if any(type(value) is not int or value <= 0 for value in ids) or len(set(ids)) != len(ids):
            raise TaigaError(f"Taiga returned missing or repeated IDs for {resource}.")
    managed = story_index(data["userstories"], backlog.stories)
    data["managed"] = {
        key: {**record, **client.detail("userstories", record["id"], project_id)}
        for key, record in managed.items()
    }
    issue = unique(data["issues"], lambda item: normalize(item.get("subject", "")) == normalize(backlog.issue_title)
                   or ISSUE_TAG in tags(item), "the historical Flask-Login issue")
    data["historical_issue"] = client.detail("issues", issue["id"], project_id) if issue else None
    return data


def explicit_assignees(data, assignments):
    result = {}
    for key, username in assignments.items():
        member = unique(data["memberships"], lambda item: (
            (str(item.get("user")) == username if username.isdecimal() else
             str(item.get("user_username") or item.get("username") or "").casefold() == username.casefold())
            and item.get("is_user_active") is True and type(item.get("user")) is int
        ), f"the requested member for {key}")
        if not member:
            raise TaigaError(f"The requested assignee for {key} is not an active project member.")
        result[key] = member["user"]
    return result


def plan_sprints(plan, backlog, dates, data, project_id):
    for sprint in backlog.sprints:
        first, last = dates[sprint.number]
        label = f"{sprint.title} ({first} through {last})"
        current = unique(data["milestones"], lambda item: matches_sprint(item, sprint), sprint.title)
        if current:
            plan.records[sprint.number] = current
            if (current.get("estimated_start"), current.get("estimated_finish")) != (first, last):
                plan.blockers.append(f"{sprint.title} has different dates in Taiga. Reconcile them manually.")
            plan.notes.append("KEEP " + label)
        else:
            plan.add("milestones", sprint.number, {
                "project": project_id, "name": sprint.title, "slug": sprint.slug,
                "estimated_start": first, "estimated_finish": last,
            }, label)
        for existing in data["milestones"]:
            if existing is current:
                continue
            if re.match(rf"^Sprint\s+{sprint.number}\b", existing.get("name", ""), re.I):
                plan.blockers.append(f"{sprint.title} also matches an unrecognized sprint name "
                                     f"(ID {existing['id']}). Review it in Taiga.")
            other_start, other_end = existing.get("estimated_start"), existing.get("estimated_finish")
            if isinstance(other_start, str) and isinstance(other_end, str) and first <= other_end and other_start <= last:
                plan.blockers.append(f"{sprint.title} overlaps another Taiga milestone (ID {existing['id']}).")


def build_plan(backlog, dates, project, data, *, role=None, updates=(), assignments=None, checking=False):
    plan = Plan()
    project_id = project["id"]
    assignees = explicit_assignees(data, assignments or {})
    selected_role, point_ids, other_roles = (None, {}, []) if checking else point_configuration(data, role)
    baseline = {}
    if other_roles:
        default = next((item for item in data["points"] if item["id"] == project.get("default_points")), None)
        if default is None or default.get("value"):
            baseline = dict.fromkeys(other_roles, neutral_point(data["points"]))
    story_status = settings_option(data["userstory-statuses"], "open story status", ("new",),
                                   closed=False, default=project.get("default_us_status"))
    task_status = settings_option(data["task-statuses"], "open task status", ("new",),
                                  closed=False, default=project.get("default_task_status"))
    plan_sprints(plan, backlog, dates, data, project_id)
    milestones = plan.records.copy()
    backlog_order = max((item.get("backlog_order") or 0 for item in data["userstories"]), default=0)
    for sprint in backlog.sprints:
        milestone_id = milestones.get(sprint.number, {}).get("id")
        sprint_order = max((item.get("sprint_order") or 0 for item in data["userstories"]
                            if milestone_id is not None and item.get("milestone") == milestone_id), default=0)
        for rank, key in enumerate(sprint.stories, 1):
            backlog_order += 1
            story = backlog.stories[key]
            current = data["managed"].get(key)
            allow_update = key in updates and not checking
            order = sprint_order + rank
            new_fields = {"project": project_id, "status": story_status,
                          "sprint_order": order, "backlog_order": backlog_order}
            estimate = {}
            if not checking and current is None:
                estimate = {**baseline, selected_role: point_ids[story.points]}
            elif allow_update and current.get("total_points") != story.points:
                estimate = replacement_points(current, selected_role, point_ids[story.points], data["points"])
            plan_story(plan, story, current, milestone_id, order, new_fields, estimate,
                       allow_update=allow_update, assignee=assignees.get(key))
            plan_tasks(plan, story, current, milestone_id, data["tasks"], project_id, task_status,
                       moving=not checking and key in updates)
        # Preserve visible ordering of existing work. Appending a missing story may
        # require a manual reorder when previously adopted stories are already present.
        managed = [data["managed"][key] for key in sprint.stories if key in data["managed"]]
        orders = [item["sprint_order"] for item in managed if item.get("milestone") == milestone_id
                  and milestone_id is not None and isinstance(item.get("sprint_order"), int)]
        if orders != sorted(set(orders)):
            plan.differences.append(f"Sprint {sprint.number} story order differs. Reorder managed cards in Taiga.")
    plan_issue(plan, backlog, data, project_id)
    return plan


def plan_story(plan, story, current, milestone_id, order, new_fields, estimate, *, allow_update, assignee):
    key = story.key
    tag = f"priority:{story.priority.lower()}"
    marker = f"local-{key.lower()}"
    desired = {
        "subject": story.subject, "description": story.taiga_description,
        "milestone": Ref(story.sprint),
    }
    if assignee is not None:
        desired["assigned_to"] = assignee
    if not current:
        payload = {**desired, **new_fields, "points": estimate, "tags": [tag, marker]}
        plan.add("userstories", key, payload, key)
        return

    plan.records[key] = current
    previous_tags = tags(current)
    changes = {field: value for field, value in desired.items() if field != "milestone"
               and current.get(field) != value}
    if milestone_id is None or current.get("milestone") != milestone_id:
        changes.update(milestone=Ref(story.sprint), sprint_order=order)
    if tag not in previous_tags or any(value in previous_tags for value in
                                       {"priority:must", "priority:should"} - {tag}):
        changes["tags"] = [raw for raw, name in zip(current.get("tags") or [], previous_tags)
                           if name not in {"priority:must", "priority:should"}]
        changes["tags"] += [tag]
        if marker not in previous_tags:
            changes["tags"].append(marker)
    if current.get("total_points") != story.points:
        changes["points"] = estimate
    if not changes:
        plan.notes.append(f"KEEP {key}")
    elif allow_update:
        version = current.get("version")
        if type(version) is not int:
            raise TaigaError(f"{key} has no version for safe concurrent updates.")
        plan.add("userstories", key, changes, f"{key} ({', '.join(changes)})", version)
    else:
        plan.differences.append(f"{key} differs in {', '.join(changes)}. Existing values preserved.")
        plan.notes.append(f"KEEP {key} (review differences)")


def plan_tasks(plan, story, current, milestone_id, tasks, project_id, status, *, moving):
    for title in story.tasks:
        marker = task_tag(story.key, title)
        key = (story.key, title)
        label = f"task for {story.key}: {title}"
        existing = unique(tasks, lambda task: marker in tags(task) or (
            current is not None and task.get("user_story") == current["id"]
            and normalize(task.get("subject", "")) == normalize(title)
        ), label)
        if existing:
            plan.records[key] = existing
            # Taiga may move child tasks when the story moves. Recheck after apply.
            follows_old_story = (moving and current is not None and current.get("milestone") != milestone_id
                                 and existing.get("milestone") == current.get("milestone"))
            if (current is None or existing.get("user_story") != current["id"]
                    or (existing.get("milestone") != milestone_id and not follows_old_story)
                    or normalize(existing.get("subject", "")) != normalize(title)):
                plan.differences.append(f"{label} has a different parent, sprint or title.")
            plan.notes.append("KEEP " + label)
        else:
            if current and current.get("is_closed") is True:
                plan.blockers.append(f"{label} is missing on a closed story. Review it in Taiga.")
            plan.add("tasks", key, {
                "project": project_id, "user_story": Ref(story.key), "milestone": Ref(story.sprint),
                "subject": title, "status": status, "tags": [marker],
            }, label)


def plan_issue(plan, backlog, data, project_id):
    status = settings_option(data["issue-statuses"], "closed issue status", ("closed", "resolved"), closed=True)
    attributes = {
        "type": settings_option(data["issue-types"], "Bug issue type", ("bug",)),
        "priority": settings_option(data["priorities"], "High issue priority", ("high",)),
        "severity": settings_option(data["severities"], "Major or Important issue severity", ("major", "important")),
    }
    current = data["historical_issue"]
    if not current:
        plan.add("issues", ISSUE_TAG, {
            **attributes, "project": project_id, "status": status, "tags": [ISSUE_TAG],
            "subject": backlog.issue_title, "description": (
                "Retrospective record of a Phase 1 defect. The original defect was resolved "
                "before it was entered in Taiga.\n\n" + backlog.issue_description
            ),
        }, "historical Flask-Login issue")
        return
    plan.records[ISSUE_TAG] = current
    plan.notes.append("KEEP historical Flask-Login issue")
    statuses = {item["id"] for item in data["issue-statuses"] if item.get("is_closed") is True}
    story_ref = plan.records.get("US-01", {}).get("ref")
    description = current.get("description") or ""
    if (current.get("status") not in statuses or any(current.get(k) != v for k, v in attributes.items())
            or type(story_ref) is not int or not re.search(rf"/us/{story_ref}(?!\d)|\bTG-{story_ref}\b", description)
            or not all(part in description.casefold() for part in ("user_loader", "historical", "five"))):
        plan.differences.append("Historical issue differs in closure, classification, evidence or its US-01 link.")


def project_web_url(slug):
    return f"https://tree.taiga.io/project/{slug}"


def positive_reference(record, key="ref"):
    value = record.get(key)
    if type(value) is not int or value <= 0:
        raise TaigaError("Taiga did not return a usable record reference. Recheck in verify mode.")
    return value


def planned_permissions(plan):
    return {"modify_us" if op.version is not None else CREATE_PERMISSION[op.resource]
            for op in plan.operations}


def execute_plan(client, plan, project):
    require_permissions(project, planned_permissions(plan))
    completed = 0
    for op in plan.operations:
        payload = {
            name: positive_reference(plan.records[value.key], "id") if isinstance(value, Ref) else value
            for name, value in op.payload.items()
        }
        if op.resource == "issues":
            ref = positive_reference(plan.records["US-01"])
            payload["description"] += (
                f"\n\nRelated story: [US-01 / Taiga #{ref}]"
                f"({project_web_url(project['slug'])}/us/{ref})."
            )
        try:
            if op.version is None:
                result = client.create(op.resource, payload)
            else:
                result = client.update_story(plan.records[op.key]["id"], payload, op.version)
            positive_reference(result, "id")
            if result.get("project") != project["id"]:
                raise TaigaError("The write response did not confirm the expected project.")
            plan.records[op.key] = result
        except TaigaError as exc:
            raise TaigaError(
                f"Stopped at {op.label} after {completed} confirmed writes. {exc} "
                "Review a fresh dry-run before attempting another apply.",
                exc.status,
            ) from None
        completed += 1
    return completed


def verification_summary(backlog, plan):
    story_records = [plan.records[key] for key in backlog.stories if key in plan.records]
    points = sum(record["total_points"] for record in story_records
                 if type(record.get("total_points")) in (float, int))
    lines = [
        f"Managed stories: {len(story_records)}/25. Managed story points: {points:g}/93.",
        f"Milestones: {sum(sprint.number in plan.records for sprint in backlog.sprints)}/5.",
        f"Technical tasks: {sum(isinstance(key, tuple) for key in plan.records)}/{backlog.task_count}.",
        f"Historical issue: {'present' if ISSUE_TAG in plan.records else 'missing'}.",
    ]
    for sprint in backlog.sprints:
        milestone = plan.records.get(sprint.number)
        assigned = [plan.records[key] for key in sprint.stories if key in plan.records
                    and milestone and plan.records[key].get("milestone") == milestone["id"]]
        subtotal = sum(record["total_points"] for record in assigned
                       if type(record.get("total_points")) in (float, int))
        lines.append(f"Sprint {sprint.number}: {len(assigned)}/{len(sprint.stories)} stories, "
                     f"{subtotal:g}/{sum(backlog.stories[key].points for key in sprint.stories)} points.")
    lines.extend("Missing " + op.label for op in plan.operations)
    lines.extend(plan.blockers)
    lines.extend(plan.differences)
    return lines


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_mapping(root, backlog, plan, slug):
    lines = ["# Taiga story mapping", "", f"Project: {project_web_url(slug)}", "",
             "| Local story | Taiga ID | Reference | Story URL | Sprint milestone | Task references |",
             "| --- | ---: | --- | --- | --- | --- |"]
    for sprint in backlog.sprints:
        milestone = plan.records[sprint.number]
        milestone_id = positive_reference(milestone, "id")
        milestone_slug = milestone.get("slug", "")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", milestone_slug):
            raise TaigaError("Taiga returned an unusable milestone slug.")
        sprint_url = f"{project_web_url(slug)}/taskboard/{milestone_slug}"
        for key in sprint.stories:
            story = plan.records[key]
            ref = positive_reference(story)
            task_refs = ", ".join(f"#{positive_reference(plan.records[(key, task)])}"
                                  for task in backlog.stories[key].tasks)
            lines.append(f"| {key} | {positive_reference(story, 'id')} | #{ref} | "
                         f"[Story]({project_web_url(slug)}/us/{ref}) | "
                         f"[Sprint {sprint.number}, ID {milestone_id}]({sprint_url}) | {task_refs} |")
    ref = positive_reference(plan.records[ISSUE_TAG])
    lines.extend(["", f"[Historical issue #{ref}]({project_web_url(slug)}/issue/{ref})"])
    write_text(root / "docs/agile/taiga-story-mapping.md", "\n".join(lines) + "\n")


def secret_prompt(label):
    if not sys.stdin.isatty():
        raise TaigaError("Use an interactive terminal for hidden input or provide a session environment variable.")
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            return getpass.getpass(label)
        except (getpass.GetPassWarning, EOFError):
            raise TaigaError("The terminal cannot accept a secret without echoing it.") from None


def parse_assignments(values, known):
    assignments = {}
    for value in values:
        key, separator, identity = value.partition("=")
        if not separator or key not in known or not re.fullmatch(r"[A-Za-z0-9_.-]+", identity) or key in assignments:
            raise BacklogError("Use --assign US-xx=USER_ID once per documented story.")
        assignments[key] = identity
    return assignments


def cli_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", default="validate", choices=("validate", "dry-run", "apply", "verify"))
    parser.add_argument("--start-date", type=date.fromisoformat, help="Sprint 1 start in YYYY-MM-DD.")
    parser.add_argument("--duration-days", type=int, default=14, help="Inclusive calendar days per sprint (default 14).")
    parser.add_argument("--estimation-role", help="Computable Taiga role ID or exact name.")
    parser.add_argument("--update-existing", action="append", default=[], metavar="US-XX",
                        help="Authorize managed fields on this existing story. Repeat per story.")
    parser.add_argument("--assign", action="append", default=[], metavar="US-XX=USER_ID",
                        help="Explicitly select an active project member for a story.")
    parser.add_argument("--approve", action="store_true", help="Explicit approval for apply mode.")
    login = parser.add_mutually_exclusive_group()
    login.add_argument("--prompt-token", action="store_true", help="Enter a Taiga bearer token with hidden input.")
    login.add_argument("--prompt-github-code", action="store_true", help="Enter the GitHub OAuth code for this Taiga instance.")
    return parser.parse_args(argv)


def print_validation(backlog):
    print(f"Validated 25 stories, 93 points, {backlog.task_count} technical tasks and five sprint allocations.")
    for sprint in backlog.sprints:
        print(f"{sprint.title}: {len(sprint.stories)} stories, "
              f"{sum(backlog.stories[key].points for key in sprint.stories)} points.")


def run(args, root):
    backlog = load_backlog(root)
    print_validation(backlog)
    if args.mode == "validate":
        return 0
    if args.mode == "apply" and not args.approve:
        raise BacklogError("Apply requires explicit --approve after reviewing a dry-run.")
    if args.start_date is None:
        raise BacklogError("Supply the agreed Sprint 1 start date with --start-date YYYY-MM-DD.")
    if set(args.update_existing) - set(backlog.stories):
        raise BacklogError("Use --update-existing with a documented story ID.")
    dates = sprint_dates(args.start_date, args.duration_days)
    assignments = parse_assignments(args.assign, backlog.stories)
    load_dotenv(root / ".env")
    slug = os.getenv("TAIGA_PROJECT_SLUG") or DEFAULT_SLUG
    client = TaigaClient(os.getenv("TAIGA_API_URL") or DEFAULT_API, allow_writes=args.mode == "apply")
    token = secret_prompt("Taiga bearer token: ") if args.prompt_token else os.getenv("TAIGA_AUTH_TOKEN")
    code = None
    username = password = None
    if args.prompt_github_code:
        code = secret_prompt("GitHub authorization code issued for Taiga: ")
        token = None
    elif not token:
        username = os.getenv("TAIGA_USERNAME")
        if not username:
            raise TaigaError("Set TAIGA_USERNAME or use --prompt-token.")
        password = os.getenv("TAIGA_PASSWORD") or secret_prompt("Taiga password: ")
    client.authenticate(token=token, username=username, password=password, github_code=code)
    project = client.project(slug)
    data = inspect(client, project, backlog)
    print(f"Inspected {slug} with {len(data['memberships'])} memberships and {len(data['roles'])} roles.")
    checking = args.mode == "verify"
    plan = build_plan(backlog, dates, project, data, role=args.estimation_role,
                      updates=args.update_existing, assignments=assignments, checking=checking)
    if not checking:
        print("\n".join(plan.notes + plan.blockers + plan.differences))
        counts = Counter("create" if op.version is None else "update" for op in plan.operations)
        print(f"Plan: {counts['create']} creates, {counts['update']} updates.")
        if args.mode == "dry-run":
            require_permissions(project, planned_permissions(plan))
            return 1 if plan.blockers else 0
        if plan.blockers or plan.differences:
            raise BacklogError("Resolve the preserved differences in the plan before applying.")
        print(f"Confirmed {execute_plan(client, plan, project)} Taiga writes.")
        data = inspect(client, client.project(slug), backlog)
        plan = build_plan(backlog, dates, project, data, assignments=assignments, checking=True)
    summary = verification_summary(backlog, plan)
    print("\n".join(summary))
    write_text(root / "reports/taiga-verification.md", "# Taiga backlog verification\n\n"
               + "\n".join(f"- {line}" for line in summary) + "\n")
    if plan.operations or plan.blockers or plan.differences:
        return 1
    if args.mode == "apply":
        write_mapping(root, backlog, plan, slug)
        print("Wrote docs/agile/taiga-story-mapping.md from verified API references.")
    return 0


def main(argv=None, *, root=ROOT):
    args = cli_args(argv)
    try:
        return run(args, root)
    except (BacklogError, TaigaError) as exc:
        print(f"Taiga setup: {exc}", file=sys.stderr)
    except (OSError, UnicodeError, csv.Error):
        print("Taiga setup: could not read or write the local documentation or reports.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
