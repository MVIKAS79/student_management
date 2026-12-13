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
tests/              Flask fixtures and application tests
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
.\.venv\Scripts\python.exe -m pytest --junitxml=reports/junit.xml
```

The fixtures instantiate the application with in-memory SQLite and use Flask's test client. The five tests cover startup and extension initialization, the homepage status and title, and the health endpoint status and JSON. The command writes a JUnit-compatible report under `reports/`.

If Windows denies write access to `.pytest_cache`, run pytest with its cache provider disabled for that run.

```powershell
.\.venv\Scripts\python.exe -m pytest -v -p no:cacheprovider --junitxml=reports/junit.xml
```

For coverage, add `--cov=app --cov-report=term-missing` to the pytest command.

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

Phase 1 includes the Flask factory, the public blueprint, the responsive homepage with planned module cards, the process health check, environment profiles, and the test suite. Authentication, role enforcement, academic workflows, MySQL integration, the GitHub remote, Taiga, and Jenkins are planned for later phases.

After the dependencies were installed, both homepage tests reproduced a Flask-Login error during template rendering. A temporary user loader now returns `None` so visitors use the anonymous user context. The authentication phase will replace it with a database lookup. See the [DevOps bug log](docs/devops/bug-log.md) for the root cause and verification details.

The Phase 2 regression check passed all five existing tests and refreshed `reports/junit.xml`. During Phase 1 stabilization, a live Flask CLI check returned HTTP 200 for `/` and `/health`, with the expected application title and health JSON.

The Phase 2 repository check confirmed that local Git is initialized on `main` and the initial commit remains pending after the earlier workspace index-write denial. The repository has no configured remote. Taiga setup and Jenkins configuration remain manual work for the proposed Sprint 1.
