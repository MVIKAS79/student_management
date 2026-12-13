# Taiga Scrum backlog automation

The CLI synchronizes the documented assignment backlog with the existing [Student Management System project](https://tree.taiga.io/project/mvikas79-student-management-system/backlog). It has been validated locally and exercised with mocked API responses. The live project has not been synchronized by this implementation.

## Architecture and API

- `scripts/taiga_backlog.py` compares the CSV with the Markdown backlog and sprint plan. The expected baseline is 25 stories, 93 points, five sprints and 77 child tasks. The historical defect is sourced from the Taiga issue draft and checked against the local bug log.
- `scripts/taiga_client.py` uses the standard library for HTTPS, Bearer authorization, guarded pagination, timeouts, and sanitized API errors. It uses project-scoped lists and detail reads, plus creation and versioned story updates.
- `scripts/setup_taiga.py` looks up the project by slug, checks available modules and permissions, resolves project settings, previews changes, and reconciles the approved plan.

The REST resources used are `auth`, `users/me`, `projects/by_slug`, `memberships`, `roles`, `points`, `userstory-statuses`, `task-statuses`, `issue-statuses`, `issue-types`, `priorities`, `severities`, `userstories`, `milestones`, `tasks`, and `issues`. Story updates include the remote version for Taiga's optimistic concurrency check. [Official Taiga REST API reference](https://docs.taiga.io/api.html)

## Authentication and configuration

Use the existing Windows virtual environment from the repository root. The CLI reads environment variables and the project-root `.env` when making an API call. Environment variables already set in the session take precedence.

| Variable | Value or purpose |
| --- | --- |
| `TAIGA_API_URL` | Defaults to `https://api.taiga.io/api/v1`. Use a trusted HTTPS origin. |
| `TAIGA_PROJECT_SLUG` | Defaults to `mvikas79-student-management-system`. |
| `TAIGA_USERNAME` | Set to your Taiga login name for normal password authentication. |
| `TAIGA_AUTH_TOKEN` | Optional Taiga-issued bearer token from an approved authentication flow. |
| `TAIGA_PASSWORD` | Optional password injected by a trusted process. Leave blank for the hidden prompt. |

Use `--prompt-token` to enter a Taiga bearer token without echo. If you have a native Taiga login, set `$env:TAIGA_USERNAME = 'mvikas79'` and omit `--prompt-token` to receive a hidden password prompt when no token or password is available. For GitHub-linked accounts, use a Taiga bearer token obtained through an approved flow. Where the Taiga instance supports GitHub OAuth, `--prompt-github-code` accepts the authorization code issued to the instance's configured OAuth client and exchanges it via Taiga's documented GitHub login endpoint. A GitHub access token is not a Taiga bearer token or an OAuth authorization code. [Taiga authentication endpoints](https://docs.taiga.io/api.html#auth)

The script does not persist credentials, show response bodies or headers, or follow redirects. Keep credentials out of command arguments, shell history, logs, and tracked files. Prefer the hidden prompts. The client does not generate raw API response dumps.

## PowerShell commands

### Validate locally

```powershell
.\.venv\Scripts\python.exe -m scripts.setup_taiga validate
```

Validation is the default mode and requires no Taiga credentials. It rejects mismatched story fields, invalid dependencies or sprint allocations, and incorrect totals before accessing the API.

### Preview with agreed sprint dates

```powershell
$SprintStart = Read-Host 'Enter the agreed Sprint 1 start date (YYYY-MM-DD)'
.\.venv\Scripts\python.exe -m scripts.setup_taiga dry-run --start-date $SprintStart --duration-days 14 --prompt-token
```

Dry-run prints planned dates and each create, update, or keep decision. The end date is inclusive and the next sprint starts the following day. The default duration is 14 calendar days. Enter the real agreed first date. The tool recognizes the specified sprint titles and the earlier sprint-plan headings. It flags differing dates, overlapping milestones, and ambiguous sprint names for review.

Taiga may expose multiple computable estimation roles. If prompted, append `--estimation-role <role ID or name>` to both dry-run and apply. The full estimate is assigned to one computable role. Other roles retain or receive neutral estimates on creation as required by the project defaults. The script uses point option IDs from Taiga and stops if their values cannot represent the source estimates. Story priority is encoded as `priority:must` or `priority:should`.

### Apply after reviewing the plan

```powershell
.\.venv\Scripts\python.exe -m scripts.setup_taiga apply --start-date $SprintStart --duration-days 14 --prompt-token --approve
```

Use one operator or apply process at a time. The script rereads the project at the start and writes only after explicit approval. It requires write permissions for the planned operations. Missing stories and tasks start in an available open status, including US-01, whose description preserves the verified Phase 1 implementation status for team review. The issue is created with an actual closed status, Bug type, High priority, and Major severity if available, or Taiga's Important severity. Its description links to the actual US-01 reference and describes a historical defect without backdating it.

To reconcile a specific existing story, preview and apply with `--update-existing US-03`, repeated only for reviewed stories. This authorizes the script to synchronize that story's title, description, estimate, priority tags, and sprint assignment where they differ. Existing workflow statuses, unrelated tags, and assignees are preserved by default. To explicitly set an assignee add `--assign US-03=<Taiga user ID>` to both runs. Use the actual user ID from the project membership, not the membership record ID. For an existing story also include its `--update-existing` flag.

### Verify

```powershell
.\.venv\Scripts\python.exe -m scripts.setup_taiga verify --start-date $SprintStart --duration-days 14 --prompt-token
```

Verification compares the actual managed stories, point totals, sprint dates and allocation, task parentage and sprint, and historical issue. It writes `reports/taiga-verification.md` and returns a nonzero exit code for missing records or mismatches. The CLI writes `docs/agile/taiga-story-mapping.md` only after an approved apply and a successful verification fetch. The mapping contains actual story IDs, references and URLs, milestone IDs and URLs, and task references.

## Reconciliation and troubleshooting

- **Duplicate matches** — Story prefixes and stable tags identify stories. A technical task matches by its parent and normalized subject or stable task tag. Sprint names and slugs identify milestones. The historical issue matches by its title or marker tag. Ambiguous matches stop the plan. Review them in Taiga.
- **Existing data differs** — The dry-run identifies affected fields. Review and authorize story changes individually, or reconcile dates, task changes, issue edits, and pre-existing card ordering in the Taiga UI. New sprint cards follow the documented order where the destination permits it. Existing card orders are preserved and discrepancies are reported.
- **HTTP 401 or 403** — Refresh the approved credential or ask a project administrator to confirm membership and permissions. Check that Scrum and Issues are enabled.
- **HTTP 429, connection loss, or version conflict** — Wait or resolve the conflict, then run another dry-run. Writes are sent once. Taiga may have accepted a request before a connection failed, so a new plan checks existing records before creating anything else.
- **Unexpected authentication or field behavior** — Validate the settings and ranges in a live dry-run before approval. The automated tests simulate API responses and cannot confirm the hosted project's configuration.

## Manually inspect the result

Open **Scrum → Backlog** and include the sprint taskboards when counting managed stories. Check the per-sprint allocations against the local report, open a story to verify its points and acceptance criteria, and expand it to see its child tasks. In **Issues**, find the closed historical Flask-Login issue and follow its link to US-01. Use the mapping to link later pull requests to actual Taiga references. [Taiga Scrum guide](https://community.taiga.io/t/quick-intro-to-scrum-module/124)
