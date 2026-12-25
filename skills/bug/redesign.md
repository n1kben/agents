# Redesign

A bug is a signal the design is wrong. The goal is to design the bug class away, not just this instance.

1. Name the design flaw: what lets this bug class exist? [principles](../principles/SKILL.md) may already name it, and its Bad → good shows a way out.
2. Research: official docs, prior art, how the codebase solves similar problems elsewhere, and the history of this code.
3. Think greenfield, not from the current code: knowing this, what would we build?
4. Redesign so this class of bug can't exist, following [principles](../principles/SKILL.md). In order of preference: remove it, make illegal states unrepresentable, or fail fast, like with a lint, assert or DB constraint.
5. Build it.
6. Review it with one subagent per quality attribute it touches, each judging only its own. Check each finding against the code yourself, one at a time, and fix the real ones.
7. Prove it with before and after from the real app.
