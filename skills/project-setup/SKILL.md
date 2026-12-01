---
name: project-setup
description: Set up a project, or bring an existing setup up to date: its README context, references, checks and pull request template. Safe to rerun.
disable-model-invocation: true
---

Set the project up so agents can maintain it well. Write down only what the code will never tell an agent, or what it wouldn't think to look for. Keep it short; long overviews cost agents more and help less.

Run it as a wizard, one step at a time, in order:

1. README: [readme.md](readme.md)
2. References: [references.md](references.md)
3. Checks: [checks.md](checks.md)
4. Pull request template: [pr-template.md](pr-template.md)

For each step, read what exists first and answer what the repo can. Then grill the user about the gaps: one question at a time, each with your recommended answer, using the harness's question tool when it has one. Don't guess about users, stakes or constraints. Write the step's result before starting the next.

On a rerun, keep what the user wrote and fix only what's missing or stale. End each step as clean, changed or blocked, and say which. Record when the setup was last checked as a comment at the end of the README: `<!-- project-setup: <date> <commit> -->`.
