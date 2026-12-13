# DevOps bug log

## Phase 1 homepage fails during Flask-Login template rendering

**Status** — Resolved and verified on 2026-12-13.

**Observed behavior** — `test_homepage_returns_ok` and `test_homepage_contains_application_title` failed with `Missing user_loader or request_loader`. The application initialization and both health endpoint tests passed. A baseline run in the project workspace reproduced those results.

**Root cause** — The application factory calls `login_manager.init_app(app)`, which registers Flask-Login's template context processor. Rendering the homepage evaluates that processor to supply `current_user`. The login manager raised an exception because it had no configured user loader or request loader. The health route returns JSON directly and does not render a template.

**Resolution** — Registered a temporary `@login_manager.user_loader` in `app/extensions.py`. It returns `None` so Flask-Login treats visitors as anonymous. A TODO identifies the database-backed `User` lookup as part of the authentication phase.

**Verification** — The five existing pytest tests passed with zero failures and zero warnings, and pytest generated `reports/junit.xml`. A live Flask CLI run returned HTTP 200 for the homepage and `/health`. The homepage contained the expected application title and `/health` returned the expected JSON.

## Windows pytest cache warning

An earlier run reported Windows error 5 while creating the pytest cache directory. During stabilization, the existing `.pytest_cache/v/cache` directory allowed a temporary file to be created and cleaned up. The standard pytest run completed without the warning or any permission changes. The [README test instructions](../../README.md#run-the-tests) include a per-run cache workaround if the warning returns.
