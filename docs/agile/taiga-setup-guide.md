# Set up the Student Management System in Taiga

This guide uses the Taiga Scrum web interface. The preparation is complete in the repository. Project creation, account setup, story entry, and sprint activity are manual steps still to do.

## 1. Create an account and Scrum project

1. Open the [Taiga home page](https://taiga.io/) and choose **Get Taiga** to register, or **Log in** for an existing account. On a college-hosted instance, use its URL and accept an invitation if registration is restricted. Complete email verification if prompted.
2. Open **Projects** or **Manage Projects**, choose **Create Project**, and select **Scrum**.
3. Set the name to **Student Management System**. Paste the description below, choose private visibility if available and appropriate for your team, and create the project.

> College Agile Software Technology and DevOps assignment. Build a Flask and MySQL application for student records, enrollment, attendance, marks, and dashboards for Admin, Faculty, and Student users. Track delivery in five Scrum sprints with pytest, GitHub reviews, and Jenkins CI.

4. In **Settings**, confirm **Scrum** and **Issues** are enabled. Invite actual teammates through **Members** and grant only the permissions they need. Scrum accountabilities and in-application roles are defined in the [project overview](project-overview.md). Use the placeholders there until people are confirmed.
5. If the Scrum settings offer optional project estimates, enter **5 expected sprints** and **93 expected points** as the baseline forecast. Verify who can enter points under **Settings → Permissions**. [Taiga Scrum setup](https://community.taiga.io/t/quick-intro-to-scrum-module/124)
6. Add links to the project overview, ceremony templates, and Definition of Done in the project description or Wiki once those links are accessible to the team.

## 2. Enter the 25 stories and estimates

1. Open **Scrum → Backlog** and choose **+ User Story**. Repeat for each entry in the [product backlog](product-backlog.md). The [CSV](product-backlog.csv) is a manual-entry reference.
2. Use the exact heading as the subject, such as `US-03 Authenticate users`. Paste the user-story sentence, description, acceptance criteria, priority, dependencies, and proposed sprint into the story description. The backlog supplies each value.
3. Open the story's **Points** control and enter its listed estimate once. If the instance estimates per enabled role, assign the entire estimate to one agreed estimation role and check that the visible story total matches the backlog. If a required value is missing, check **Settings → Attributes → Points** or ask the project administrator to add it. The estimates use `1, 2, 3, 5, 8, 13`.
4. Set priority by dragging items into the agreed backlog order. Use the **Must** and **Should** tags if that helps the team filter. A dedicated story priority field is optional. Taiga Issues have their own priority and severity controls.
5. Keep the stable `US-xx` prefix and record the native Taiga story reference or URL. Record the dependencies as links once the referenced stories exist. Review the status of US-01 against the Phase 1 evidence and close it only after the applicable checklist is satisfied. Describe the existing work accurately without fabricating earlier Taiga dates or sprint velocity.

### Copy-ready entry fields

| Taiga field | Value to copy |
| --- | --- |
| Subject | Story heading including `US-xx` |
| Description | User story sentence, description, acceptance criteria, dependencies, proposed sprint, and implementation status |
| Points | Story's point estimate, checked as the total across roles |
| Priority | Backlog position, with optional `Must` or `Should` tag |
| Technical tasks | One child task per technical task bullet |

## 3. Create sprints and assign work

1. In the **Sprints** panel of the backlog, choose **Add new sprint**. Use each name in the [sprint plan](sprint-planning.md) and enter the proposed two-week dates only after the team confirms its calendar.
2. At Sprint Planning, confirm scope and capacity, then drag the selected user stories into the target sprint, or use the available move action. Verify that the assigned story IDs and total points match the team's forecast.
3. Open **Sprint Taskboard**, expand a story, and use its add-task control to create child tasks. Add the technical task text and select an assignee when the team agrees who will own it.
4. Move tasks through the configured columns as work progresses. Change each story's own status on its detail page when acceptance and review are complete. Confirm the done statuses are configured as **Closed**. Some Taiga reporting counts a story with all its tasks closed as complete, so keep verification or review tasks open until that work is finished. [Taiga Scrum taskboards and reporting](https://community.taiga.io/t/quick-intro-to-scrum-module/124)

## 4. Report bugs and inspect progress

1. Open **Issues**, choose **New Issue**, select **Bug** when available, and enter the title, reproduction steps, expected and actual behavior, and evidence. Select priority and severity based on impact and whether the defect blocks the sprint or release.
2. For the verified Flask-Login fix, paste the [historical issue](taiga-issues.md) and link it to US-01. Use a closed or resolved issue status after recording the verified fix. Use normal triage for new bugs and link each fix to its issue and story. [Taiga Issues guide](https://community.taiga.io/t/your-crash-course-into-issues-module/125)
3. Open the sprint taskboard and expand its chart using the chart icon. Check remaining work, closures, and any scope changes with the team. The Scrum backlog also provides a project-level chart. Point estimates and proper closure are needed for meaningful trends. [Taiga reporting guide](https://community.taiga.io/t/taiga-reporting-capabilities-for-managing-teams-projects/123)

## 5. Complete a sprint

1. Run the Sprint Review and link the actual demo results, test reports, PRs, and Jenkins results when available. Use the [Definition of Done](definition-of-done.md) before closing stories.
2. Reorder unfinished work with the Product Owner. Move it back to the backlog or into another sprint only when selected. Use Taiga's sprint carry-over control when appropriate and verify which items it moves.
3. Confirm the completed sprint appears with the closed sprints once its stories are closed or moved. Record the actual outcome and hold the Retrospective. [Taiga sprint completion and carry-over](https://community.taiga.io/t/quick-intro-to-scrum-module/124)

## Built-in and optional configuration

| Built-in Taiga features | Project choices or optional customizations |
| --- | --- |
| Scrum backlog, story ordering, point estimates, sprints, task boards, and burndown charts | Expected sprints and points, estimation roles, and priority tags or a custom story field |
| Separate story, task, and Issue statuses with Closed flags | Optional custom labels such as **Ready for Review** or **Verified** |
| Issues with type, priority, and severity | Extra issue types, custom fields, and integrations if the team needs them |

Start with the Scrum template defaults and make changes only when the team agrees on their meaning. [Taiga project customization](https://community.taiga.io/t/customisation-for-your-projects/127)
