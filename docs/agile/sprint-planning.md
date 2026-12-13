# Five-sprint release plan

Each sprint is proposed as a two-week timebox. The team sets calendar dates, assigns owners, and revises the forecast at Sprint Planning. Phase 1 evidence can be reused for US-01. The 30-point Sprint 1 baseline includes those 3 points, leaving 27 points of proposed new work. Backlog order below respects prerequisites and puts early Jenkins setup alongside database work.

| Sprint | Assigned stories in proposed execution order | Stories | Points |
| --- | --- | ---: | ---: |
| 1 | US-01, US-06, US-07, US-08, US-02, US-03, US-04, US-05 | 8 | 30 |
| 2 | US-09, US-10, US-11, US-13, US-14, US-12 | 6 | 22 |
| 3 | US-15, US-16, US-17 | 3 | 11 |
| 4 | US-18, US-19, US-20, US-21 | 4 | 16 |
| 5 | US-22, US-23, US-24, US-25 | 4 | 14 |
| **Total** | | **25** | **93** |

See the [product backlog](product-backlog.md) for story-level estimates, prerequisites, and acceptance criteria. Apply the [Definition of Done](definition-of-done.md) in every sprint. Run the full available pytest suite, add tests for new behavior, and commit work against story IDs each sprint. Once Jenkins runs, attach test and build evidence to the story or pull request.

## Sprint 1 — Foundation, MySQL, authentication, and student registration

**Goal** — Deliver a working sign-in and Admin registration path on MySQL with an early CI safety net.

- **Stories and points** — US-01 (3), US-06 (2), US-07 (3), US-08 (2), US-02 (5), US-03 (5), US-04 (5), US-05 (5). Total 30.
- **Technical tasks** — Reuse the verified Flask baseline. Complete the baseline Git commit, configure the authorized GitHub repository, and add the basic Jenkins pipeline as soon as checkout is available. Set up the Taiga Scrum project. Configure MySQL, run migrations, replace the temporary user loader, implement server-side role checks, and add Admin registration. Add pytest coverage for authentication, authorization, and registration. Commit each change with its story reference.
- **Expected deliverables** — Migratable MySQL schema, authorized account flows, a linked Student account and profile, an ordered Taiga backlog, and basic Jenkins test evidence.
- **Acceptance criteria** — A clean MySQL database upgrades successfully, an Admin can log in and register a valid student, a duplicate or unauthorized submission is rejected, and the baseline Jenkins build publishes JUnit output.
- **Sprint review plan** — Show clean database setup, sign in as Admin, register a synthetic student, demonstrate denied registration for another role, and open the corresponding Taiga story, PR, and Jenkins result.
- **Definition of Done** — Apply the shared checklist. Include migration replay, an authorization test, and the first Jenkins build with its test report.

## Sprint 2 — Student records, subjects, and enrollment

**Goal** — Give Admins a usable academic directory and link students to Faculty-scoped subject rosters.

- **Stories and points** — US-09 (3), US-10 (3), US-11 (3), US-13 (5), US-14 (5), US-12 (3). Total 22.
- **Technical tasks** — Build directory search and pagination, protected profiles and edits, subject catalogue and Faculty assignment, enrollment, and deletion guards. Add pytest checks for duplicate enrollment, protected profile access, and deletion of referenced records. Commit the related migrations and view changes by story.
- **Expected deliverables** — Searchable directory, profile views and edits, subject catalogue, enrollment rosters, and protected deletion.
- **Acceptance criteria** — An Admin can find and edit a student, manage an unused subject, and enroll a student once per subject. Students can view their own profiles. Enrolled students and subjects are protected from deletion.
- **Sprint review plan** — Search and edit a synthetic student, assign a Faculty member to a subject, enroll the student, attempt a duplicate, and show why deleting the enrolled record is blocked.
- **Definition of Done** — Apply the shared checklist. Include ownership and deletion regression tests, a reviewed Git change, and a passing Jenkins build.

## Sprint 3 — Attendance management and reports

**Goal** — Let assigned Faculty record attendance and let authorized users verify totals and percentages.

- **Stories and points** — US-15 (5), US-16 (3), US-17 (3). Total 11.
- **Technical tasks** — Add attendance storage, roster/date controls, correction handling, percentage calculations, role scoping, and date-range reports. Add pytest checks for duplicate-date corrections, empty ranges, boundary dates, and unauthorized report access. Commit schema, logic, and interface changes by story.
- **Expected deliverables** — Attendance entry and correction, shared percentage calculation, and Faculty and Student reports.
- **Acceptance criteria** — Two Present and one Absent record show 66.67%, a correction updates that result without adding a row, and unauthorized users cannot see or change another party's attendance.
- **Sprint review plan** — Record three synthetic attendance entries, correct one, compare the resulting percentage, and demonstrate the Student report and an unauthorized request.
- **Definition of Done** — Apply the shared checklist. Include audited calculation examples, scope tests, Git references, and passing Jenkins results.

## Sprint 4 — Academic performance and dashboard

**Goal** — Let Faculty record marks and give each application role a dashboard based on the data it can access.

- **Stories and points** — US-18 (5), US-19 (3), US-20 (3), US-21 (5). Total 16.
- **Technical tasks** — Add validated marks entry and editing, grading logic, scoped Student results, and dashboard queries and templates. Add pytest checks for grade cutoffs, zero versus pending, and role data isolation. Commit marks, grades, performance views, and dashboard changes by story.
- **Expected deliverables** — Marks entry, derived grades, Student performance view, and dashboards for Admin, Faculty, and Student.
- **Acceptance criteria** — Assigned Faculty can save and edit valid marks, cutoff examples match the agreed scale, and each dashboard displays only its role's data.
- **Sprint review plan** — Enter and edit marks around grade boundaries, show how a Student sees the result, and compare the Admin and Faculty dashboard views with synthetic records.
- **Definition of Done** — Apply the shared checklist. Include grade-boundary and role-boundary tests, reviewed story commits, and passing Jenkins results.

## Sprint 5 — Integration, regression, and submission

**Goal** — Verify the complete application against the assignment and collect reproducible submission evidence.

- **Stories and points** — US-22 (5), US-23 (3), US-24 (3), US-25 (3). Total 14.
- **Technical tasks** — Execute the integrated pytest and MySQL checks, improve Jenkins artifacts and traceability, triage and reproduce release defects, fix accepted defects through bugfix branches, and update the handover. Commit fixes, tests, and final documentation by story.
- **Expected deliverables** — Verified release candidate, JUnit and CI evidence, documented defect outcomes, and final reviewer setup and demo instructions.
- **Acceptance criteria** — Required workflows pass regression, Jenkins results identify the tested Git revision, and release-blocking issues are resolved or documented as a reason to defer. The submission links to actual evidence and describes limitations.
- **Sprint review plan** — Demonstrate the complete flow from registration through the Student dashboard, inspect Jenkins results and issue evidence, and record stakeholder feedback and the release decision.
- **Definition of Done** — Apply the shared checklist. Include reproducible setup, regression artifacts, resolved or explicitly deferred issues, and an accurate Taiga handover.
