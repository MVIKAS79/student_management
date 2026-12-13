# Student Management System

A Flask web application for the Agile Software Technology and DevOps college assignment. The project uses Scrum to deliver student records, subject management, attendance, and academic performance in stages.

## Project objectives

- Manage student registration, profiles, search, updates, and deletion.
- Manage subjects and track attendance and attendance percentages.
- Record marks and present academic performance on a dashboard.
- Support Admin, Faculty, and Student roles with appropriate access.
- Use Taiga for Scrum, Git and GitHub for source control, pytest for automated checks, and Jenkins for continuous integration.

## Technology stack

| Area | Tools |
| --- | --- |
| Backend and templates | Python, Flask, Jinja2 |
| Frontend | HTML5, CSS3, Bootstrap 5, and JavaScript as interaction is added |
| Data | SQLite for Phase 1, MySQL with PyMySQL planned, Flask-SQLAlchemy and Flask-Migrate |
| Application configuration | Flask-Login, Flask-WTF, python-dotenv |
| Testing | pytest, pytest-cov, JUnit XML |
| Project delivery | Git locally, GitHub, Taiga, and Jenkins planned |

## Folder structure

```text
app/
  __init__.py        Application factory
  extensions.py      Shared Flask extensions
  main/              Homepage and health blueprint
  models/            Database model package
  auth/              Authentication and roles package
  students/          Student management package
  subjects/          Subject management package
  attendance/       Attendance package
  performance/      Academic performance package
  templates/        Base layout and homepage
  static/           CSS and folders for scripts and images
scripts/            Taiga client, backlog validator, and setup CLI
tests/              Flask tests and mocked Taiga integration tests
docs/agile/         Assignment scope and Scrum planning
docs/devops/        DevOps defect log and verification evidence
config.py           Development, testing, and production profiles
run.py              Local application entry point
requirements.txt    Python dependencies
.env.example        Example environment variables
.gitignore          Rules for excluding local and generated files
```

## Installation on Windows

Use PowerShell from the project root in VS Code. Python 3.12 and Git are the Phase 1 prerequisites. The full Bootstrap stylesheet loads from jsDelivr in the browser.

```powershell
python --version
python -m pip --version
git --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

For local overrides, copy `.env.example` to `.env`. A persistent `SECRET_KEY` lets session signatures survive application restarts. Use the output from the command below as its value and keep `.env` local.

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

| Profile | Database and settings |
| --- | --- |
| `development` (default) | Uses `instance/student_management.db` when database access is added. If `SECRET_KEY` is blank, the application generates a temporary one at startup. |
| `testing` | Creates an isolated in-memory SQLite database per application instance and enables Flask testing mode. |
| `production` | Requires `SECRET_KEY` and `DATABASE_URL` and enables secure session and remember-me cookies. |

Use `APP_CONFIG` to select a profile. A future MySQL database can be supplied through `DATABASE_URL` with the `mysql+pymysql://` scheme shown in `.env.example`. Phase 1 has no models or migration revisions.

## Start the application

```powershell
.\.venv\Scripts\python.exe -m flask --app run run --host 127.0.0.1 --port 5000
```

Open the homepage at `http://127.0.0.1:5000/`. The `GET /health` endpoint returns HTTP 200 with the response below when the application is running.

```json
{"status": "ok", "message": "Student Management System is running."}
```

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v --junitxml=reports/junit.xml
```

The five Flask smoke tests use in-memory SQLite and Flask's test client. The Taiga tests use mocked HTTP responses and require no Taiga account. The command writes a JUnit-compatible report under `reports/`.

If Windows denies write access to `.pytest_cache`, run pytest with its cache provider disabled for that run.

```powershell
.\.venv\Scripts\python.exe -m pytest -v -p no:cacheprovider --junitxml=reports/junit.xml
```

For coverage, add `--cov=app --cov-report=term-missing` to the pytest command.

If Windows denies access to pytest's system temporary directory, use a new workspace-local directory for that run.

```powershell
$env:PYTEST_ADDOPTS = "--basetemp=reports/taiga-pytest-$([guid]::NewGuid().ToString('N'))"
.\.venv\Scripts\python.exe -m pytest -v --junitxml=reports/junit.xml
Remove-Item Env:PYTEST_ADDOPTS
```

## Planned Scrum sprints

| Sprint | Goal | Status |
| --- | --- | --- |
| 1 | Flask foundation, MySQL, authentication, registration, Taiga setup, GitHub, and early Jenkins CI | 8 stories / 30 points. Flask foundation verified during Phase 1. Remaining stories planned. |
| 2 | Student profiles and search, subjects, and enrollment | 6 stories / 22 points. Planned. |
| 3 | Attendance, percentage calculation, and reports | 3 stories / 11 points. Planned. |
| 4 | Marks, grades, academic performance, and dashboard | 4 stories / 16 points. Planned. |
| 5 | Integration, regression, Jenkins improvements, defects, and final documentation | 4 stories / 14 points. Planned. |

Phase 2 produced the Scrum planning package for manual Taiga setup. The forecast contains 25 stories and 93 points, including the completed 3-point Flask foundation. Each development sprint is proposed as two weeks. The team will confirm dates and capacity during planning.

- [Project scope, Scrum roles, and assignment traceability](docs/agile/project-overview.md)
- [Product backlog](docs/agile/product-backlog.md) and [CSV reference](docs/agile/product-backlog.csv)
- [Sprint plan](docs/agile/sprint-planning.md) and [ceremony templates](docs/agile/scrum-ceremonies.md)
- [Taiga setup instructions](docs/agile/taiga-setup-guide.md) and [historical defect entry](docs/agile/taiga-issues.md)
- [Git workflow](docs/agile/git-workflow.md) and [Definition of Done](docs/agile/definition-of-done.md)

## Current implementation status

Phase 1 includes the Flask factory, public homepage, health check, configuration profiles, and smoke tests. Git `main` tracks the project on [GitHub](https://github.com/MVIKAS79/student_management). The [Taiga Scrum project](https://tree.taiga.io/project/mvikas79-student-management-system/backlog) was created manually.

After the dependencies were installed, both homepage tests reproduced a Flask-Login error during template rendering. A temporary user loader now returns `None` so visitors use the anonymous user context. The authentication phase will replace it with a database lookup. See the [DevOps bug log](docs/devops/bug-log.md) for the root cause and verification details.

The Taiga automation has been implemented and tested using mocked HTTP responses. Local validation confirms 25 stories, 93 points, 77 tasks, and five sprint allocations. Live synchronization awaits an approved apply with agreed dates and a Taiga account with the required permissions.

MySQL migrations, authentication and authorization, student and subject management, attendance, marks and dashboards, and Jenkins remain subsequent implementation work.

## Taiga automation

From the workspace root, validate the local backlog and preview the existing project with an agreed Sprint 1 date. The token prompt uses hidden input.

```powershell
.\.venv\Scripts\python.exe -m scripts.setup_taiga validate
$SprintStart = Read-Host 'Enter the agreed Sprint 1 start date (YYYY-MM-DD)'
.\.venv\Scripts\python.exe -m scripts.setup_taiga dry-run --start-date $SprintStart --duration-days 14 --prompt-token
```

See the [Taiga API integration guide](docs/agile/taiga-api-integration.md) for authentication, explicit apply approval, permitted updates, verification, and troubleshooting.
