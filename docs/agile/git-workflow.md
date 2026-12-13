# Git and delivery workflow

## Branches

| Branch | Use | Example |
| --- | --- | --- |
| `main` | Integrated baseline and reviewed increments | `main` |
| `feature/US-xx-description` | A planned user story | `feature/US-03-authentication` |
| `bugfix/US-xx-description` | A defect linked to an affected story | `bugfix/US-01-flask-login-loader` |

Examples describe the future workflow. The previously fixed loader is historical and has no claimed branch, PR, or Taiga reference.

## Work on a story

1. Open the story in Taiga, confirm acceptance criteria, and copy its URL. Start from the current `main` after the initial commit exists and after an approved GitHub remote is configured if the team is collaborating.
2. Create the story branch. Make small commits with the story ID, such as `US-03: implement secure login`.
3. Run the relevant tests and the full available suite. Review your diff and open a pull request into `main`. Use the story ID in the PR title and add its Taiga URL, acceptance evidence, and any related issue URL in the body.
4. Once Jenkins is configured, run it against the PR or branch revision and check the commit SHA in the build. Add the build URL and JUnit result to the PR and Taiga story. A push changes the tested revision and requires the results for the updated revision.
5. Review the PR, merge after the acceptance criteria and shared Definition of Done are met, and record the PR URL and resulting `main` commit SHA in Taiga. Update story and task statuses.

```powershell
git switch main
git pull --ff-only origin main
git switch -c feature/US-03-authentication
# Stage the actual reviewed changes before committing.
git commit -m "US-03: implement secure login"
git push -u origin feature/US-03-authentication
```

## References to record

| Location | References |
| --- | --- |
| Taiga story | Stable ID, native Taiga reference, PR URL, merged commit SHA, Jenkins build URL, JUnit result |
| Taiga Issue | Affected story and defect evidence, fix PR or commit when available, verification result |
| GitHub PR | Story ID and Taiga URL, issue URL if related, test summary, and Jenkins result URL |
| Jenkins build | Repository, tested revision, build result, and published test report |

These links work manually. Later, a configured Taiga integration can attach commits when the message includes the Taiga-native reference, such as `TG-123` for Taiga item #123. `US-03` is the repository's backlog identifier. [Taiga commit references](https://docs.taiga.io/attach-commits-to-elements-via-commit-message.html)

## Local baseline

The repository is initialized on `main` and the initial commit remains pending. From the project root in a terminal that can write to `.git`, review the staged paths before committing:

```powershell
git add -- .env.example .gitignore README.md app config.py docs requirements.txt run.py tests
git diff --cached --check
git diff --cached --stat
git commit -m "chore: initialize Flask project and testing foundation"
git status --short --branch
```
