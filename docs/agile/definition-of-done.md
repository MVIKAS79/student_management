# Definition of Done

Apply this checklist to each story before counting it as done. Sprint-specific checks supplement this shared standard.

- [ ] Every applicable acceptance criterion is verified against the integrated result, with evidence linked to the story.
- [ ] Inputs are validated on the server. Documented invalid, duplicate, and missing-data cases produce useful messages and preserve consistent data.
- [ ] Authentication, role permissions, record-level access, and CSRF protection are verified where relevant. Configuration and evidence contain no secrets or real student records.
- [ ] New or changed behavior has automated pytest coverage, including important negative paths. The full suite passes and a JUnit report is available.
- [ ] A teammate has reviewed the changes where a reviewer is available. If working solo, record a self-review and what was checked.
- [ ] The work is committed in Git with its story ID. When GitHub is available, link the merged PR and commit to the story.
- [ ] Once Jenkins is configured, the relevant CI build succeeds and its results identify the tested revision. Before CI exists, link the local pytest and JUnit evidence and record CI as pending.
- [ ] Setup, usage, migration, and test documentation reflect the change where applicable.
- [ ] Once Taiga exists, update linked task and issue statuses, attach or link evidence, and move the story to a status configured as Closed after this checklist is satisfied.

If any applicable item remains unmet, keep the story open and show the outstanding work at Sprint Review. Discuss unfinished items during refinement or planning before selecting them again. [Scrum Guide](https://scrumguides.org/scrum-guide.html#commitment-definition-of-done)
