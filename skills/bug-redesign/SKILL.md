---
name: bug-redesign
description: After a bug fix, redesign the code so this class of bug can't exist, with before and after proof.
disable-model-invocation: true
---

A bug is a signal the design is wrong. The goal is to design the bug class away, not just this instance.

1. Name the design flaw: what lets this bug class exist?
2. Research: official docs, prior art, how the codebase solves similar problems elsewhere, and the history of this code.
3. Think greenfield, not from the current code: knowing this, what would we build?
4. Redesign so this class of bug can't exist, following the principles in [coding-style](../coding-style/SKILL.md). In order of preference: remove it, make illegal states unrepresentable, or fail fast, like with a lint, assert or DB constraint.
5. Build it.
6. Review it with one subagent per principle, each judging only its own. Check each finding against the code yourself, one at a time, and fix the real ones.
7. Prove it with before and after from the real app.
