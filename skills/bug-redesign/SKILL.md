---
name: bug-redesign
description: After a bug fix, redesign the code so this class of bug can't exist, with before and after proof.
disable-model-invocation: true
---

A bug is a signal the design is wrong. The goal is to design this class of bug away, not just this one bug.

1. Name what's wrong with the design.
2. Research: official docs, prior art, how the codebase solves similar problems elsewhere, and the history of this code.
3. Think from scratch, not from the current code: knowing this, what would we build?
4. Redesign so this class of bug can't exist, following the principles in [coding-style](../coding-style/SKILL.md). The best fix often deletes code. Otherwise lean on structure, then types, then a lint, before tests or docs.
5. Build it.
6. Review it with one subagent per principle, each judging only its own. Check each finding against the code yourself, one at a time, and fix the real ones.
7. Show before and after proof from the real app.
