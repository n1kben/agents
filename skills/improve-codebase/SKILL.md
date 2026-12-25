---
name: improve-codebase
description: Find where a codebase keeps hurting, from its bugs and where agents struggled, and suggest redesigns to pick from.
disable-model-invocation: true
---

Find where this codebase and its tooling keep hurting, and suggest redesigns that make the pain go away. Don't change any code: I'll pick what to take on.

Read the project's history wide, with many readers in parallel: git history, agent sessions, PR reviews and issues. Look for two kinds of pain:

- Bugs: group them into classes by what let them happen, like a missed trigger or two copies of one fact. Bugs that came back, or fixes that name the commit that broke things, weigh most.
- Agent pain: where agents got corrected, retried, worked around something, or couldn't verify their work, like flaky or slow tests or no way to see the app. Go by what happened, not what the agent said about it.

Busy isn't broken: skip bots, version bumps, formatting and generated files, and leave stable mess alone.

For each pain, suggest the change that removes the whole class, not just the cases we've seen, following [principles](../principles/SKILL.md). Back it with the bugs or sessions it would have prevented, and check it against the code.

Hand back a short menu, worst pain first.
