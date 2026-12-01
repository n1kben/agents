# README

Ask about what the project aims to be, not what it is today:

- Stage: exploring, growing or established, and how long it has to last
- Audience: who uses it, roughly how many, on which devices, in which markets and languages
- Stakes: a year from now an agent's change caused a disaster. What happened?
- Trade-offs: a strict ranking with no ties, and what gives first when they conflict
- Non-goals: what someone could reasonably expect it to do, but it won't, including whether old versions must keep working
- Reference: a product or old system to match, and whether parity is the bar or improving on it is allowed
- Platform: whose conventions the UI follows. Recommend native components used as the platform intends
- Decisions: the few big ones an agent would otherwise undo or redo, including what was rejected and which old code not to copy. One line each, linking the commit, PR or ADR where it was made
- Scary areas: where a change needs extra care, and the bar there
- Promises: who depends on it and on what, including behavior nobody promised but people rely on
- Hard to undo: data, money, messages and releases that can't be taken back, and who approves them
- Shipping: pull requests or straight to main, how it deploys, and whether that's manual
- Environments: which exist, which agents may touch, and where real-user errors and analytics come from. Also turn every "never" into a permission or hook
- Sensitive data: personal, payment or health data, where it flows, and the rules it falls under

Write the answers into the README, one line each, following this template. Leave out a line or section with nothing in it.

```md
# <Name>

<One sentence: what it is and who it's for.>

## Goals

- <Stage and lifespan>
- <Audience>
- <Stakes>
- <Trade-offs, ranked>
- <Reference to match>
- <Platform conventions>

## Non-goals

- <What it won't do>

## Promises

- <Who depends on what>
- <What's hard to undo, and who approves it>
- <Sensitive data and its rules>

## Working on it

- <Shipping and deploys>
- <Environments agents may touch>
- <Scary areas>
- <Decisions, with links>

## References

- <Source: what to learn from it, and when to look>

## Getting started

<How to run it, in one or two commands.>
```
