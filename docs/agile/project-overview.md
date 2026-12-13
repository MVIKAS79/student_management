# Student Management System project overview

## Product goal and assignment scope

Deliver a web application that lets a college maintain student and subject records, record attendance and marks, and show each user the academic information they are authorized to access. Track and demonstrate the incremental delivery through Scrum, version control, automated tests, and CI.

| Area | Scope |
| --- | --- |
| Application | Python Flask with Bootstrap and Jinja2. Admin registers students, searches and manages profiles, manages subjects, assigns Faculty, and enrolls students. |
| Database | MySQL through PyMySQL and Flask-SQLAlchemy, with Flask-Migrate for schema changes. Fast pytest tests use isolated SQLite. |
| Authentication and authorization | Flask-Login sessions and server-side role and record checks. Admin manages records. Faculty see assigned subjects and enter attendance and marks for their rosters. Students see their own profiles, attendance, marks, and grades. |
| Academic workflows | Daily attendance and percentage reports, final subject marks and grades, and a dashboard scoped to Admin, Faculty, or Student. |
| Delivery | Taiga for Scrum and Issues, Git and GitHub for version control and review, pytest and JUnit XML for tests, and Jenkins for CI. Use a basic pipeline in Sprint 1 and improve it in Sprint 5. |

The proposed scope uses Admin-led Student account creation, one assigned Faculty member per subject, one attendance record per enrollment and date, and one final mark per enrollment. The grade cutoffs in US-19 are provisional until the Product Owner confirms them. Billing, timetabling, and integrations with institutional systems are outside the assignment scope.

## Scrum accountabilities

| Accountability | Placeholder | Responsibilities |
| --- | --- | --- |
| Product Owner | `[Product Owner]` | Set the Product Goal, order the Product Backlog, clarify academic policies and acceptance criteria, and incorporate stakeholder feedback. |
| Scrum Master | `[Scrum Master]` | Help the team use Scrum, coach use of the events and Taiga, surface impediments, and help the team improve how it works. |
| Developers | `[Developers]` | Plan each Sprint Backlog, design and deliver the increment, test and review changes, maintain documentation, and adapt the plan toward the Sprint Goal. |

Admin, Faculty, and Student are application roles. The placeholders above are Scrum accountabilities. Assign the placeholders only after real team members and responsibilities are confirmed. [Scrum Guide](https://scrumguides.org/scrum-guide.html)

## Requirement-to-story map

| Assignment requirement | Story IDs |
| --- | --- |
| Flask foundation, Bootstrap/Jinja2, health endpoint | US-01 |
| MySQL, SQLAlchemy, migrations | US-02 |
| Flask-Login and Admin, Faculty, and Student authorization | US-03, US-04 |
| Student registration and linked account | US-05 |
| Git, GitHub, branching, review, and traceability | US-06 |
| Basic Jenkins CI and later CI evidence improvements | US-07, US-23 |
| Taiga Scrum setup, backlog, sprints, and Issues | US-08, US-24 |
| Scrum roles, ceremony templates, and Definition of Done | US-08, US-25 |
| Student listing and search | US-09 |
| Student profile viewing and updates | US-10, US-11 |
| Safe student deletion | US-12 |
| Subject management and Faculty assignment | US-13 |
| Student-subject enrollment | US-14 |
| Attendance recording, percentage calculation, and reports | US-15, US-16, US-17 |
| Marks entry, editing, grade calculation, and performance viewing | US-18, US-19, US-20 |
| Role-aware academic dashboard | US-21 |
| Automated tests and JUnit evidence | US-01, US-07, US-22, US-23 |
| Defect triage and fixes | US-24 |
| Final setup, reviewer guide, and project evidence | US-25 |

## Delivery status

- **Phase 1 application** — The Flask factory, homepage, health endpoint, temporary Flask-Login user loader, and five smoke tests were verified. The local repository is initialized on `main` and has no initial commit at the Phase 2 repository check.
- **Phase 2 assignment work** — Scrum planning and manual Taiga setup material are prepared. The five development sprints are a proposed forecast with no actual dates or ceremonies recorded. The Taiga project, GitHub remote, MySQL integration, Jenkins pipeline, and new application modules remain planned.

Follow the [backlog](product-backlog.md), [sprint plan](sprint-planning.md), [Taiga setup guide](taiga-setup-guide.md), and [Definition of Done](definition-of-done.md). The [historical defect entry](taiga-issues.md) is ready to copy into Taiga.
