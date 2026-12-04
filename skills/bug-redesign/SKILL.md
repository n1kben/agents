---
name: bug-redesign
description: After a bug fix, redesign the code so this class of bug can't exist, with before and after proof.
disable-model-invocation: true
---

A bug is a signal the design is wrong. The goal is to design this class of bug away, not just this one bug.

1. Name what's wrong with the design.
2. Research: official docs, prior art, how the codebase solves similar problems elsewhere, and the history of this code.
3. Think from scratch, not from the current code: knowing this, what would we build?
4. Redesign so this class of bug can't exist, following the principles below. The best fix often deletes code. Otherwise lean on structure, then types, then a lint, before tests or docs.
5. Build it.
6. Review it with one subagent per principle, each judging only its own. Check each finding against the code yourself, one at a time, and fix the real ones.
7. Show before and after proof from the real app.

## Principles

- **Push effects up.** Keep the logic pure and do the IO at the top. Why: pure code is easy to reason about, the branching lives there so unit tests cover it, and the effects only need testing once.
- **Make wrong states impossible.** Use types so bad values can't be built, parse outside data where it comes in, and give values that mean different things their own types. Put rules in a union or map instead of if-chains spread around, but don't force it when the code is simple and local. Warning sign: an if/else chain that keeps growing. Why: fewer possible states make simpler code.
- **Change state through messages.** Model state as a state machine that only changes through named messages. Warning sign: a second flag that must stay in sync with the first. Why: every possible change is known.
- **Store each fact once.** Derive the rest. If you need a copy, make it clearly a cache or a snapshot. Why: keeping copies in sync is hard.
- **One owner for state and tasks.** Pass down plain values and callbacks, never the mutable state itself, and only the owner changes it. Every async task belongs to an owner that awaits or cancels it. Why: every change happens in one place, and nothing keeps running after its owner is gone.
- **Branch early, loop late.** Decide as early as you can, and loop as late as you can. A branch is anything that picks a path: an if, a switch, a ternary, a nil fallback, an early return, or a flag argument. Why: one decision instead of scattered ones, and the code below branches less, so it's simpler and easier to test.
- **Pass in nondeterminism.** Anything that can differ between runs, like time, ids, randomness or the environment, comes in as an argument. Why: the code is easier to test, and simulation testing becomes possible.
- **Handle failures, crash on bugs.** What the world can break, like the network or bad input, comes back as an error the caller has to handle. What should never happen crashes right away. Never hide an error. Why: problems show up where they happen, not later somewhere else.
- **Test behavior at the highest seam.** Go through the public API and wait for the work, never a timer. Why: the internals can change without breaking tests, and timers make tests flaky.
