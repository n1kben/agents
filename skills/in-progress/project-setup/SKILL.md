---
name: project-setup
description: Set up a project, or bring its setup up to date: README, references, checks and handback. Safe to rerun.
disable-model-invocation: true
---

Write down only what an agent can't learn from the code. Short beats complete.

Go one step at a time:

1. [README](readme.md)
2. [References](references.md)
3. [Checks](checks.md)
4. [Handback](handback.md)

For each step, read what exists and answer what the repo can. Ask the user about the rest, one question at a time, each with your pick. Don't guess about users, stakes or constraints. Write the result before the next step.

On a rerun, keep what the user wrote and fix only what's missing or stale. End each step as clean, changed or blocked. End the README with `<!-- project-setup: <date> <commit> -->`.
