---
name: project-setup
description: Set up a project, or fill in what an existing one is missing: its goals, references, checks and pull request template.
disable-model-invocation: true
---

The codebase will be the best doc, so only write down what code will never tell you. Assume agents write and maintain the code.

Run it as a wizard through the steps below, in order. Read the code, README, CI and deploy configuration first, and skip what they answer. Then grill the user about the gaps: one question at a time, each with your recommended answer, and wait for theirs before moving on. Don't guess about users, stakes or constraints. Write each step's result before starting the next.

## README

Ask about what the project aims to be, not what it is today:

- Audience: who it's for, and roughly how many: a family of 3, around 50, or 10k+. Past that, nobody can say for sure
- Stakes: what a bug costs, how users find out and how fast a fix reaches them
- Lifespan: how long it has to last
- Non-goals: what it's deliberately not trying to be
- Trade-offs: ranked, for example reliability over speed
- Platform: whose conventions to follow, and to use native components as the platform intends
- Promises outside the repo: SLAs, contracts, public APIs, file formats, and who builds on them
- Hard to undo: production data, money, messages sent to people, published packages
- Environments: which ones agents may touch, and what merging to the main branch does
- Regulation and legal duties

Write the answers into the README, one line each, following this template. If a README already exists, add the missing sections and keep the rest. Leave a section out if it has nothing in it.

```md
# <Name>

<One sentence: what it is and who it's for.>

## Goals

- <Audience: who it's for, roughly how many>
- <Stakes: what a bug costs>
- <Lifespan: how long it has to last>
- <Trade-offs, ranked: e.g. reliability over speed>
- <Platform: whose conventions to follow>

## Non-goals

- <What it's deliberately not trying to be>

## Promises

- <Who depends on it, and what they can count on: APIs, file formats, SLAs>
- <What's hard to undo>
- <Regulation and legal duties>

## References

- <Prior art worth learning from, and why>

## Getting started

<How to run it, in one or two commands. Which environments agents may touch.>
```

## References

Find the best prior art for what the project does: the projects, papers, docs and talks that solve it best and are current. Search wide, past the first hits, and start from any the user already knows. List each with one line on what to learn from it.

## Checks

Set up the checks the stakes call for: lint, format, type checks, tests and CI. Fix the ones that exist but don't work or aren't run. Add what agents need to launch, drive and inspect the app themselves. Copy the encode-lessons bundled lint rules that fit. Give each check one documented command and run it in CI. Skip tooling that wouldn't catch a real problem.

## Pull request template

If the project uses pull requests, add `.github/pull_request_template.md` so every change is handed back the same way. Stay within the sizes in the comments, and drop a section only when it would be empty.

```md
## Why

<!-- 1–2 sentences, plus links -->

## What

<!-- up to 5 lines. Add "Leaves out:" and "Disables:" when they apply -->

## Demo

<!-- one clip or screenshot per user-facing behavior -->

## Tested

<!-- 3–5 cases that matter most, and what wasn't tried -->

## Merge risk
```
