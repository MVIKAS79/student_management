# Product backlog

The story headings are copy-ready Taiga subjects. Copy the user-story sentence, description, and acceptance criteria into each Taiga story description. Enter the points separately and create one child task per technical task. Keep the `US-xx` identifiers when Taiga assigns its own references. The [CSV](product-backlog.csv) contains the same fields for reference and manual entry.

Priority expresses delivery importance. **Must** items are needed for the target submission. **Should** items remain in the forecast and can be discussed if capacity changes. Use backlog order to reflect priority, readiness, and prerequisites. Points are relative estimates on the Fibonacci scale `1, 2, 3, 5, 8, 13`. The team can re-estimate at refinement. The 25-story baseline totals 93 points, including the 3-point foundation already implemented and verified in Phase 1. See the [sprint allocation](sprint-planning.md) and [Definition of Done](definition-of-done.md).

## US-01 Project foundation

As a Developer, I want a runnable Flask foundation, so that I can add features and test changes on a stable baseline.

Provide the application factory, public Blueprint, Bootstrap/Jinja layouts, development SQLite, in-memory test SQLite, environment settings, and Flask-Login initialization.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 3 | Sprint 1 | Complete (application) | None |

### Acceptance criteria

- Flask starts from a fresh documented local setup after dependencies are installed.
- GET `/` returns 200 and renders the Student Management System title.
- GET `/health` returns 200 with `status: ok` and the documented message.
- The five baseline pytest checks pass and a JUnit report is generated.

### Technical tasks

- Create modular packages and the app factory.
- Configure Flask extensions, environment profiles, and the temporary anonymous user loader.
- Add smoke tests and document startup and testing.

## US-02 Integrate MySQL and migrations

As a Developer, I want a repeatable MySQL setup, so that the application can persist data and evolve its schema.

Use Flask-SQLAlchemy, PyMySQL and Flask-Migrate with credentials provided by the environment. Keep isolated fast tests on SQLite and add a MySQL verification path.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 5 | Sprint 1 | Planned | US-01 |

### Acceptance criteria

- The application can connect to a clean MySQL database using the documented environment setup.
- `flask db upgrade` completes on a clean schema and can be rerun without introducing duplicate objects.
- Unit tests still use in-memory SQLite and never connect to the configured MySQL database.

### Technical tasks

- Configure the MySQL connection and migration directory.
- Document local database setup and verify connection and migration commands.
- Add a MySQL smoke check using disposable data.

## US-03 Authenticate users

As an Admin, I want secure login and logout for user accounts, so that only verified users can start an authenticated session.

Replace the temporary loader with a database-backed Flask-Login loader. Provide a documented way to provision initial Admin and Faculty accounts and seed test users. Registration of Student accounts belongs to US-05.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 5 | Sprint 1 | Planned | US-02 |

### Acceptance criteria

- A valid active account logs in and can log out.
- An invalid password and an inactive account are both rejected without revealing which credential was invalid.
- Passwords are stored as hashes and an old or unknown session user ID is treated as anonymous.
- Login and logout use POST with CSRF protection.

### Technical tasks

- Create and migrate the user model and account provisioning command.
- Implement login, logout, password hashing, and user loading.
- Add tests for valid, invalid, inactive, and stale-session cases.

## US-04 Enforce role-based authorization

As an Admin, I want server-side access rules for Admin, Faculty, and Student, so that academic data is available only to authorized users.

Define a permission matrix and reusable guards. Apply resource-specific ownership and faculty assignment checks as the relevant modules are delivered.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 5 | Sprint 1 | Planned | US-03 |

### Acceptance criteria

- An anonymous request to a protected page requires login.
- A signed-in Faculty or Student account is denied access to an Admin-only action, including a direct POST.
- Role enforcement is evaluated on the server even when navigation links are hidden.
- Authorization tests cover the allowed role and at least one forbidden role for each initial restricted route.

### Technical tasks

- Define and document the route and record access matrix.
- Add reusable role checks and apply them to initial restricted routes.
- Exercise direct URL and form submissions for each role.

## US-05 Register a student

As an Admin, I want to register a student and create a linked account, so that the student has an academic record and can sign in.

The Admin enters a student number, full name, unique email, and initial credential. Save the profile and Student account together.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 5 | Sprint 1 | Planned | US-04 |

### Acceptance criteria

- An Admin can submit valid details and create exactly one Student account linked to one profile.
- Invalid or duplicate student numbers and emails show field errors and leave the database unchanged.
- A failed account or profile write rolls back both records.
- Faculty and Students cannot register accounts through this form.

### Technical tasks

- Create and migrate the student profile with uniqueness and account constraints.
- Implement the Flask-WTF registration form and transactional save.
- Test successful, duplicate, invalid, and unauthorized submissions.

## US-06 Establish GitHub delivery workflow

As a Developer, I want an initial commit and a GitHub review workflow, so that changes can be reviewed and traced to stories.

Finish the local baseline commit when repository access permits, then publish the team-approved remote and document branch, commit, and pull request conventions.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 2 | Sprint 1 | Planned (local repository already initialized) | US-01 |

### Acceptance criteria

- `main` contains the initial baseline commit and the approved remote is recorded.
- A sample feature pull request links to its backlog story and the change is reviewable.
- The tracked tree excludes environment secrets, virtual environments, local databases, and generated reports.

### Technical tasks

- Create the initial commit from a Git-writable terminal.
- Create and connect the approved GitHub repository when authorized.
- Demonstrate a story-linked branch and pull request.

## US-07 Run baseline tests in Jenkins

As a Developer, I want a basic Jenkins pipeline early in Sprint 1, so that regressions are visible on future changes.

Set up a versioned Jenkinsfile to check out code, install dependencies, run pytest with isolated SQLite, and publish JUnit results.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 3 | Sprint 1 | Planned | US-06 |

### Acceptance criteria

- Jenkins runs against an identifiable Git commit and publishes the baseline JUnit report.
- An intentionally failing test in a disposable branch produces a non-passing build and visible test results.
- Build credentials are sourced from Jenkins and are absent from version control.

### Technical tasks

- Configure a Python-capable Jenkins agent and repository checkout.
- Add install, pytest, and JUnit publication stages or steps.
- Verify passing and failing runs and link their results.

## US-08 Set up the Taiga Scrum project

As a Scrum Master, I want a configured Scrum project with backlog and sprint boards, so that the team can track planned work and defects.

Manually configure the assignment project using the prepared guide. Record real Taiga references while retaining stable story IDs.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 2 | Sprint 1 | Planned (setup guide and backlog prepared) | None |

### Acceptance criteria

- The project has Scrum and Issues enabled, the 25 stories can be found by their `US-xx` prefixes, and their visible point total is 93 before refinements.
- Five sprints exist with team-agreed dates and the selected work is assigned at planning.
- The Taiga project description or Wiki links the Scrum accountabilities, ceremony templates, and Definition of Done.
- A retrospective entry links the verified Flask-Login defect evidence without reporting it as originally tracked in Taiga.

### Technical tasks

- Create the project and configure membership and estimation.
- Enter the backlog, record native references, and create sprint shells.
- Link the shared Scrum documentation and fill in the role placeholders once confirmed.
- Enter and link the historical Flask-Login issue.

## US-09 List and search students

As an Admin, I want a searchable student directory, so that I can find the right student quickly.

Provide a paginated directory with a case-insensitive name search and student number lookup.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 3 | Sprint 2 | Planned | US-05 |

### Acceptance criteria

- The directory shows saved student numbers and names with stable pagination.
- A case-insensitive name query and exact student number query return matching records.
- A query with no matches shows an empty state and unauthorized users are denied access.

### Technical tasks

- Implement parameterized search, ordering, and pagination.
- Create the directory and search form.
- Test matching, empty results, pagination, and denied access.

## US-10 View student profiles

As a Student, I want to see my saved profile, so that I can confirm the details the college has recorded.

Provide a read-only own-profile view and an Admin detail view. Student URLs and queries must enforce ownership.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 3 | Sprint 2 | Planned | US-05 |

### Acceptance criteria

- A signed-in Student can view their own name, student number, and email.
- Changing a profile ID cannot expose another student's record.
- An Admin can open an existing profile and receives 404 for an unknown ID.
- Profile pages never expose credential fields.

### Technical tasks

- Build Admin and Student profile routes and templates.
- Apply ownership checks and select public profile fields.
- Test own, cross-student, Admin, and missing-record access.

## US-11 Update student profile details

As an Admin, I want to correct a student's profile, so that the directory and profile reflect accurate data.

Allow authorized edits to name and email while keeping the student number stable. If email is the login identifier, update the linked account in the same transaction.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 3 | Sprint 2 | Planned | US-09, US-10 |

### Acceptance criteria

- An Admin can change a name and a unique email and see the new values in the directory and profile.
- An invalid or already-used email is rejected and leaves both the profile and credential record unchanged.
- Student numbers remain unchanged and direct edits by Faculty or Students are rejected.

### Technical tasks

- Create the edit form and validate email uniqueness.
- Update linked records atomically.
- Test persistence, collisions, and role enforcement.

## US-12 Delete eligible student records

As an Admin, I want to remove an erroneous student record safely, so that incorrect registrations can be removed while academic history stays intact.

Allow confirmed deletion only when there is no enrollment or academic history. Disable the linked account in the same transaction.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 3 | Sprint 2 | Planned | US-10, US-14 |

### Acceptance criteria

- An Admin can confirm deletion of an eligible record and it no longer appears in the directory.
- The deleted student's linked login is disabled and a repeat delete returns a missing-record response.
- A student with academic history or enrollment is retained and the form explains why deletion is blocked.
- Deletion requires a CSRF-protected POST and rejects other roles.

### Technical tasks

- Implement confirmation and deletion in a transaction.
- Add referential deletion protections when linking enrollment and history.
- Test successful deletion, related-data restrictions, and unauthorized requests.

## US-13 Manage subjects

As an Admin, I want to maintain subjects and assign Faculty members, so that the catalogue stays accurate and academic access can be scoped.

Create, list, edit, and safely delete subjects using a unique code, name, and one assigned active Faculty account. Preserve referenced subjects.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 5 | Sprint 2 | Planned | US-04 |

### Acceptance criteria

- An Admin can create and update a subject and assign an active Faculty account.
- A duplicate subject code and a non-Faculty assignment are rejected.
- An unused subject can be deleted after confirmation, and an unknown subject returns a missing-record response.
- A non-Admin cannot mutate the catalogue.

### Technical tasks

- Add and migrate the subject model and Faculty reference.
- Implement catalogue forms, validation, and deletion rules.
- Test unique codes, Faculty selection, authorization, and deletion of unused subjects.

## US-14 Enroll students in subjects

As an Admin, I want to connect each student to their subjects, so that attendance and marks are recorded for the correct learners.

Add a student?subject enrollment and provide subject roster and enrolled-subject views. Enrollment is the basis for attendance, marks, and history protection.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 5 | Sprint 2 | Planned | US-05, US-13 |

### Acceptance criteria

- An Admin can enroll an existing student in an existing subject and see the result in its roster.
- The same student and subject cannot be enrolled twice.
- A nonexistent student or subject is rejected without creating an enrollment.
- Assigned Faculty see the subject roster and other Faculty cannot access it.
- After enrollment, attempted subject deletion is rejected and all enrollment rows remain.

### Technical tasks

- Create the enrollment migration and unique pair constraint.
- Add enrollment and scoped roster views.
- Test duplicates, invalid references, and assigned Faculty access.
- Run cross-story deletion tests for enrolled students and subjects.

## US-15 Record and correct attendance

As a Faculty member, I want to record present or absent for each enrolled student by date, so that daily attendance is accurate.

Allow assigned Faculty to mark attendance and correct a prior mark for their own subjects. Store one record per enrollment per date.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 5 | Sprint 3 | Planned | US-14 |

### Acceptance criteria

- Assigned Faculty can mark an enrolled student Present or Absent for a valid date.
- Submitting a correction for the same student, subject, and date updates one record.
- Invalid status, disallowed future dates, and students outside the roster are rejected.
- Unassigned Faculty and Students cannot write attendance.

### Technical tasks

- Migrate the attendance model with a unique enrollment/date constraint.
- Build the date and roster form and validate writes.
- Test creation, correction, inputs, and subject ownership.

## US-16 Calculate attendance percentage

As a Faculty member, I want to compute attendance by student and subject, so that I can identify attendance gaps accurately.

Calculate 100 ? Present ? (Present + Absent) across recorded entries for the selected scope. Display rounded percentages and an explicit no-data state.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 3 | Sprint 3 | Planned | US-15 |

### Acceptance criteria

- Two Present and one Absent display 66.67%.
- Unrecorded dates are excluded and zero recorded entries show `No attendance recorded`.
- Changing an Absent entry to Present updates the result without increasing the denominator.

### Technical tasks

- Implement a shared attendance summary query or service.
- Apply rounding for display and handle empty sets.
- Test boundary cases, empty records, and corrected attendance.

## US-17 View attendance reports

As a Student, I want to see my attendance by subject and period, so that I can track participation.

Provide an own-attendance view for Students and an assigned-subject report for Faculty. A date range filters the recorded counts in each report.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Should | 3 | Sprint 3 | Planned | US-16 |

### Acceptance criteria

- A Student can view their own recorded counts and percentage by subject.
- Faculty can view reports for assigned subjects and cannot open reports for another Faculty member's subjects.
- Start and end dates include records on both boundary days, reversed dates are rejected, and empty ranges show no data.
- A direct URL targeting another student's report is denied.

### Technical tasks

- Build role-scoped report screens and date range filtering.
- Reuse the shared percentage calculation.
- Test boundary dates, empty results, and direct URL denial.

## US-18 Enter and edit subject marks

As a Faculty member, I want to save a final mark for an enrolled student, so that performance reflects the latest verified mark.

Store one final numeric mark from 0 to 100 per enrollment. Permit assigned Faculty to edit marks and keep unentered marks distinct from zero.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 5 | Sprint 4 | Planned | US-14 |

### Acceptance criteria

- Assigned Faculty can enter 0 and 100 and can update an existing mark.
- Values outside 0?100 or invalid numeric input are rejected.
- A blank mark is shown as unentered and saving an edit does not create a duplicate row.
- Unauthorized accounts and Faculty without the subject assignment cannot write marks.

### Technical tasks

- Create the mark model with a unique enrollment constraint.
- Add marks forms, numeric validation, and ownership enforcement.
- Test bounds, duplicate prevention, missing values, and authorization.

## US-19 Calculate letter grades

As a Faculty member, I want to apply one grade scale consistently, so that students receive predictable grades across subjects.

Use a centralized, proposed course scale. A is at least 90, B at least 80, C at least 70, D at least 60, and F below 60. Compare the stored mark before display rounding.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 3 | Sprint 4 | Planned | US-18 |

### Acceptance criteria

- Marks 90, 80, 70, 60, and 59.99 yield A, B, C, D, and F respectively.
- An unentered mark shows `Pending` and a recorded zero yields F.
- Editing a stored mark updates the resulting grade without a manual grading step.

### Technical tasks

- Confirm the scale with the Product Owner at refinement.
- Implement a shared grading function and display values.
- Add tests for exact cutoffs, fractional marks, zero, and missing marks.

## US-20 View my academic performance

As a Student, I want to see my marks and grades by enrolled subject, so that I can monitor my academic progress.

Present subject name, recorded mark, and derived grade for the signed-in student. Show a pending value where no mark has been saved.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 3 | Sprint 4 | Planned | US-19 |

### Acceptance criteria

- A Student sees only their own enrolled subjects and any recorded mark and grade.
- An unentered mark shows `Pending` and a recorded zero shows 0 and F.
- A direct request for another student's marks is denied.

### Technical tasks

- Query academic results through the signed-in student's enrollment.
- Build the results screen with pending and empty states.
- Test own access, marks display, and cross-student access.

## US-21 Show a role-aware dashboard

As a Student, I want a dashboard with the summaries my role can access, so that I can find academic information quickly.

Deliver one dashboard with role-specific summaries. Admin sees student and subject counts, Faculty sees assigned subjects and recording summaries, and Students see their own attendance and marks summary.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Should | 5 | Sprint 4 | Planned | US-09, US-17, US-20 |

### Acceptance criteria

- A fixture with known records shows expected totals on the Admin dashboard.
- The Faculty dashboard includes only assigned subjects and their recording summaries.
- The Student dashboard includes only the signed-in student's counts and links to their attendance and marks.
- The dashboard remains navigable at narrow widths and hides other roles' data at the query boundary.

### Technical tasks

- Implement scoped summary queries for the three roles.
- Build Bootstrap/Jinja cards and links to available views.
- Test displayed counts, role isolation, and narrow layouts.

## US-22 Run end-to-end regression tests

As a Developer, I want repeatable tests for the integrated academic flows, so that release defects are caught before the final demo.

Expand automated testing across the full flow and add a separate MySQL integration check for migrations and constraints.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 5 | Sprint 5 | Planned | US-07, US-11, US-12, US-21 |

### Acceptance criteria

- A regression suite covers registration, enrollment, attendance and percentage, marks and grades, and the dashboard.
- The suite asserts denied access across roles and preservation of academic history on deletion attempts.
- A clean MySQL test schema passes migration and persistence smoke checks.
- A normal test run produces a machine-readable JUnit XML report.

### Technical tasks

- Build shared test fixtures with synthetic users and academic records.
- Add full-flow and negative authorization regressions.
- Run the isolated suite and disposable MySQL smoke check.

## US-23 Harden Jenkins CI and preserve evidence

As a Developer, I want reliable Jenkins runs and traceable test reports, so that the assignment can show which revision was validated.

Extend the Sprint 1 pipeline with reproducible environment setup and publication of test and coverage artifacts. Add the separate MySQL verification stage if its approved test service is available.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Should | 3 | Sprint 5 | Planned | US-07, US-22 |

### Acceptance criteria

- A Jenkins build links to the tested Git revision and publishes JUnit and coverage evidence.
- The primary pytest job is isolated from developer databases.
- If the MySQL stage is enabled, it uses a disposable schema and protected credentials. If it is unavailable, the run records that fact and links to the separate US-22 MySQL verification.

### Technical tasks

- Make setup and test stages reproducible and isolate test data.
- Publish JUnit and coverage reports and record traceable build links.
- Configure or document the MySQL stage outcome.

## US-24 Triage and fix release defects

As a Developer, I want reproducible defects triaged and corrected, so that release decisions are based on severity and verified fixes.

Use Taiga Issues for bugs found during integration. The Flask-Login defect is existing evidence of the process and has its own historical issue entry.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 3 | Sprint 5 | Planned (known historical homepage defect resolved) | US-08, US-22 |

### Acceptance criteria

- Each reproduced release defect records steps, expected and actual behavior, severity, and evidence.
- Each fix includes a linked commit or pull request and a passing regression check.
- The release review shows no open blocking defect, or explicitly records why release is deferred.
- If testing reveals no new defects, the review records that outcome and references the historical case.

### Technical tasks

- Triage actual findings from integration and regression.
- Create a scoped bugfix branch for each accepted fix and rerun relevant tests.
- Link issue, pull request, and verification evidence in Taiga.

## US-25 Prepare final documentation and evidence

As a Product Owner, I want a reproducible submission and demo guide, so that the college reviewer can verify the outcome.

Complete setup, role examples, data policies, acceptance evidence, known limitations, and assignment traceability using actual artifacts.

| Priority | Points | Proposed sprint | Current implementation status | Dependencies |
| --- | ---: | --- | --- | --- |
| Must | 3 | Sprint 5 | Planned | US-23, US-24 |

### Acceptance criteria

- A reviewer can follow the documented setup to start the application and run tests.
- The final handover includes real Taiga, GitHub, pytest, and Jenkins evidence, with unavailable items clearly identified.
- The demo walkthrough includes Admin, Faculty, and Student scenarios and a sanitized sample dataset.
- No report or screenshot exposes credentials or real student records.

### Technical tasks

- Update installation, migration, testing, and demo instructions.
- Collect actual sprint, PR, test, CI, and bug evidence.
- Review the submission for reproducibility, accuracy, and sensitive data.
