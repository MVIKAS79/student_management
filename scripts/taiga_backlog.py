"""Read the assignment's backlog and cross-check its three published views."""

import csv
import re
from dataclasses import dataclass
from datetime import timedelta


class BacklogError(Exception):
    """An inconsistency in the local assignment material."""


SPRINT_NAMES = (
    "Foundation and Authentication",
    "Student and Subject Management",
    "Attendance Management",
    "Academic Performance",
    "DevOps and Final Integration",
)
EXPECTED = ((8, 30), (6, 22), (3, 11), (4, 16), (4, 14))
COLUMNS = (
    "Story ID", "Title", "User story", "Description", "Acceptance criteria",
    "Priority", "Story points", "Technical tasks", "Dependencies",
    "Proposed sprint", "Current implementation status",
)


@dataclass(frozen=True)
class Story:
    key: str
    title: str
    narrative: str
    description: str
    criteria: tuple
    priority: str
    points: int
    tasks: tuple
    dependencies: tuple
    sprint: int
    status: str

    @property
    def subject(self):
        return f"{self.key} {self.title}"

    @property
    def taiga_description(self):
        dependencies = ", ".join(self.dependencies) or "None"
        criteria = "\n".join(f"- {item}" for item in self.criteria)
        tasks = "\n".join(f"- {item}" for item in self.tasks)
        return (
            f"{self.narrative}\n\n{self.description}\n\n"
            f"Priority: {self.priority}\n\nDependencies: {dependencies}\n\n"
            f"Proposed sprint: {self.sprint}\n\nImplementation status: {self.status}\n\n"
            f"### Acceptance criteria\n\n{criteria}\n\n### Technical tasks\n\n{tasks}"
        )


@dataclass(frozen=True)
class Sprint:
    number: int
    title: str
    alias: str
    stories: tuple

    @property
    def slug(self):
        return f"assignment-sprint-{self.number}"


@dataclass(frozen=True)
class Backlog:
    stories: dict
    sprints: tuple
    issue_title: str
    issue_description: str

    @property
    def task_count(self):
        return sum(len(story.tasks) for story in self.stories.values())


def bullets(value, key, field):
    lines = value.splitlines()
    if not lines or any(not line.startswith("- ") or not line[2:].strip() for line in lines):
        raise BacklogError(f"{key} has an invalid {field} list.")
    items = tuple(line[2:] for line in lines)
    if len({normalize(item) for item in items}) != len(items):
        raise BacklogError(f"{key} repeats an item in {field}.")
    return items


def normalize(value):
    return " ".join(value.split()).casefold()


def load_backlog(root):
    agile = root / "docs" / "agile"
    with (agile / "product-backlog.csv").open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != COLUMNS:
            raise BacklogError("The CSV columns do not match the documented backlog format.")
        rows = list(reader)
    keys = [row["Story ID"] for row in rows]
    if len(keys) != 25 or set(keys) != {f"US-{n:02}" for n in range(1, 26)}:
        raise BacklogError("Expected exactly 25 unique stories from US-01 through US-25.")

    stories = {}
    for row in rows:
        key = row["Story ID"]
        if None in row or any(not row[name] or not row[name].strip()
                             for name in COLUMNS if name != "Dependencies"):
            raise BacklogError(f"{key} has missing or extra CSV fields.")
        (_, title, narrative, description, criteria, priority, points, tasks,
         dependencies, sprint, status) = (row[name] for name in COLUMNS)
        if (points not in {"1", "2", "3", "5", "8", "13"} or sprint not in {"1", "2", "3", "4", "5"}
                or priority not in {"Must", "Should"}
                or not re.fullmatch(r"As an? .+, I want .+, so that .+\.", narrative)):
            raise BacklogError(f"{key} has an invalid estimate, sprint, priority or story sentence.")
        deps = tuple(dependencies.split(", ")) if dependencies else ()
        if len(set(deps)) != len(deps) or any(dep not in keys or dep == key for dep in deps):
            raise BacklogError(f"{key} has an invalid dependency.")
        stories[key] = Story(key, title, narrative, description, bullets(criteria, key, "criteria"),
                             priority, int(points), bullets(tasks, key, "tasks"), deps, int(sprint), status)

    if sum(story.points for story in stories.values()) != 93:
        raise BacklogError("Expected exactly 93 story points.")
    check_markdown(stories, (agile / "product-backlog.md").read_text(encoding="utf-8"))
    sprints = load_sprints(stories, (agile / "sprint-planning.md").read_text(encoding="utf-8"))
    issue = (agile / "taiga-issues.md").read_text(encoding="utf-8")
    bug_log = (root / "docs" / "devops" / "bug-log.md").read_text(encoding="utf-8")
    title = re.search(r"^\| Title \| (.+) \|$", issue, re.M)
    detail = issue.partition("## Description\n")[2].strip()
    required = ("## Steps to reproduce", "## Expected behavior", "## Actual behavior",
                "## Root cause and resolution", "## Test verification", "US-03")
    if not title or not all(part in detail for part in required) or not all(
        phrase in bug_log for phrase in ("Missing user_loader or request_loader", "pytest tests passed")
    ):
        raise BacklogError("The historical issue and local defect verification are incomplete.")
    return Backlog(stories, sprints, title[1], detail.replace(
        "[original local defect record](../devops/bug-log.md)", "`docs/devops/bug-log.md`"
    ))


def check_markdown(stories, markdown):
    sections = re.findall(r"^## (US-\d{2}) (.*?)(?=^## US-\d{2} |\Z)", markdown, re.M | re.S)
    if len(sections) != len(stories) or {key for key, _ in sections} != set(stories):
        raise BacklogError("Markdown and CSV disagree on which stories exist.")
    mismatches = []
    for key, section in sections:
        story = stories[key]
        dependencies = ", ".join(story.dependencies) or "None"
        criteria = "\n".join(f"- {item}" for item in story.criteria)
        tasks = "\n".join(f"- {item}" for item in story.tasks)
        metadata = (f"| {story.priority} | {story.points} | Sprint {story.sprint} | "
                    f"{story.status} | {dependencies} |")
        expected = (
            f"{story.title}\n\n{story.narrative}\n\n{story.description}\n\n"
            "| Priority | Points | Proposed sprint | Current implementation status | Dependencies |\n"
            f"| --- | ---: | --- | --- | --- |\n{metadata}\n\n"
            f"### Acceptance criteria\n\n{criteria}\n\n### Technical tasks\n\n{tasks}"
        )
        if section.strip() != expected:
            mismatches.append(key)
    if mismatches:
        raise BacklogError("Markdown and CSV disagree for " + ", ".join(mismatches) + ".")


def load_sprints(stories, plan):
    rows = re.findall(r"^\| (\d) \| (US-.*?) \| (\d+) \| (\d+) \|$", plan, re.M)
    headings = dict(re.findall(r"^## Sprint ([1-5]) [—-] (.+)$", plan, re.M))
    if [row[0] for row in rows] != list("12345") or set(headings) != set("12345"):
        raise BacklogError("The sprint plan must contain five ordered sprint allocations.")
    seen = set()
    sprints = []
    for number, members, count, points in rows:
        index = int(number)
        ids = tuple(members.split(", "))
        if len(ids) != int(count) or any(key not in stories or stories[key].sprint != index for key in ids):
            raise BacklogError(f"Sprint {number} disagrees with the backlog allocation.")
        actual = (len(ids), sum(stories[key].points for key in ids))
        if actual != (int(count), int(points)) or actual != EXPECTED[index - 1]:
            raise BacklogError(f"Sprint {number} does not match its expected story count and points.")
        for key in ids:
            if key in seen or not set(stories[key].dependencies) <= seen:
                raise BacklogError(f"{key} is duplicated or has an out-of-order dependency in the sprint plan.")
            seen.add(key)
        sprints.append(Sprint(index, f"Sprint {number}: {SPRINT_NAMES[index - 1]}",
                              f"Sprint {number} — {headings[number]}", ids))
    return tuple(sprints)


def sprint_dates(start, duration):
    if duration < 1:
        raise BacklogError("Sprint duration must be a positive number of calendar days.")
    try:
        return {
            number: (
                (start + timedelta(days=duration * (number - 1))).isoformat(),
                (start + timedelta(days=duration * number - 1)).isoformat(),
            )
            for number in range(1, 6)
        }
    except OverflowError:
        raise BacklogError("Sprint dates fall outside the supported calendar range.") from None
