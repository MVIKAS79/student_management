# Copy-ready historical Taiga issue

Create this entry manually in **Issues → New Issue** after project setup. It documents a defect resolved in Phase 1. Taiga was not used to track the original defect, and no native issue number or reporting date has been assigned.

| Field | Value |
| --- | --- |
| Title | Homepage rendering fails when Flask-Login has no user loader |
| Type | Bug |
| Suggested priority and severity | High priority and major severity at the time of failure, because the homepage could not render |
| Current status | Resolved and verified in Phase 1. Set the matching closed status after entering the issue in Taiga. |
| Related story | US-01 Project foundation |

## Description

After the required dependencies were installed, the application factory initialized and the health endpoint responded, but Flask-Login raised `Missing user_loader or request_loader` during Jinja template rendering on the homepage.

## Steps to reproduce on the historical baseline

1. Use the Phase 1 source before the temporary loader was registered in `app/extensions.py`. Use a separate copy if reproduction evidence is needed.
2. Install the dependencies into `.venv` and start Flask from the repository root with the first command below.
3. Open `http://127.0.0.1:5000/` in an anonymous browser session. To reproduce through tests, run the two homepage checks below.

```powershell
.\.venv\Scripts\python.exe -m flask --app run run --host 127.0.0.1 --port 5000
.\.venv\Scripts\python.exe -m pytest -v tests/test_app.py -k homepage
```

Run the pytest command in a separate terminal if the Flask server is running.

## Expected behavior

The anonymous homepage responds with HTTP 200 and renders the title **Student Management System**.

## Actual behavior

The request failed during rendering. Both homepage tests failed with `Missing user_loader or request_loader`. Application initialization and the two health endpoint tests passed.

## Root cause and resolution

Calling `LoginManager.init_app()` installed a template context processor that resolves `current_user`. There was no loader available. The fix registered a temporary `@login_manager.user_loader` that returns `None` and leaves visitors anonymous. The database-backed loader is planned for US-03.

## Test verification

After the fix, all five pytest tests passed with zero failures and zero warnings. A live Flask CLI run returned HTTP 200 for the homepage and `/health`, and the homepage title and health JSON matched expectations. A JUnit report was generated. See the [original local defect record](../devops/bug-log.md). Keep the report in local generated output and add sanitized verification evidence to Taiga when entering the issue.
