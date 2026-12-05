---
name: coding-style
description: Coding principles that leave less to think about.
disable-model-invocation: true
---

The goal is code with less to think about: simpler to understand, easier to debug, and easier to test.

## Simpler

- **Push effects up.** Keep the logic pure and do the IO at the top. Why: pure code is easy to reason about, the branching lives there so unit tests cover it, and the effects only need testing once.
- **Make wrong states impossible.** Use types so bad values can't be built, parse outside data where it comes in, and give values that mean different things their own types. Put rules in a union or map instead of if-chains spread around, but don't force it when the code is simple and local. Warning sign: an if/else chain that keeps growing. Why: fewer possible states make simpler code.
- **Change state through messages.** Model state as a state machine that only changes through named messages. Why: every possible change is known.
- **Store each fact once.** Derive the rest. If you need a copy, make it clearly a cache or a snapshot. Why: keeping copies in sync is hard.
- **One owner for state and tasks.** Pass down plain values and callbacks, never the mutable state itself, and only the owner changes it. Every async task belongs to an owner that awaits or cancels it. Why: every change happens in one place, and nothing keeps running after its owner is gone.
- **Branch early, loop late.** Move branching up and loops down. A branch is anything that picks a path: an if, a switch, a ternary, a nil fallback, an early return, or a flag argument. Why: one decision instead of scattered ones, and the code below branches less, so it's simpler and easier to test.

## Easier to debug

- **Handle failures, crash on bugs.** Expected failures, like a dropped network or bad input, are in the return type, so the caller must handle them. What should never happen crashes right away. Never hide an error. Why: problems show up where they happen, not later somewhere else.
- **Assert what must be true.** Check inputs, outputs and invariants, and keep the checks on in production. Why: a broken assumption crashes where it breaks.
- **Put a limit on everything.** Loops, queues, retries, input size and concurrency all get a max. Why: you know the worst case, and you can see when you get close to it.

## Easier to test

- **Pass in nondeterminism.** Anything that can differ between runs, like time, ids, randomness or the environment, comes in as an argument. Why: the code is easier to test, and simulation testing becomes possible.
- **Test behavior at the highest seam.** Go through the public API and wait for the work, never a timer. Why: the internals can change without breaking tests, and timers make tests flaky.
