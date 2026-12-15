---
name: bug
description: Use when fixing a bug.
---

Fix the bug at its root cause. A bug is a signal, not just something to patch. Report what you did and found at each step.

1. Triage: is it really a bug, or intended behavior? Is it a duplicate, already fixed, or in progress?
2. Reproduce it twice the way the user hit it, in the real app, without faking the state. If only part reproduces, fix that and ask the user about the rest. If nothing does, stop and tell the user what you tried.
3. Find the root cause: where did it first go wrong? Is it a known issue, or was it fixed before and came back? If so, learn why that fix didn't hold. Don't anchor on your first guess: form competing hypotheses and confirm one with runtime evidence before you fix it. When a fix fails, question what you assumed before you try another.
4. Fix the cause, not the symptom. Ask why it broke before you decide how to handle it, and how others fixed it. Avoid the fix smells below.
5. Fix the bug class, not the instance: where else does this pattern show up?
6. Close the test gap: did anything test this area? If not, add tests for what users do there, not just for this bug, including a regression test that fails without the fix.
7. Close the observability gap: was the cause hard to find? Make the next bug like this point straight to its cause.
8. Adversarially verify and challenge the fix: is it the root cause or a guess, a hack, a fix smell, or more than it needs to be? Act on what the review finds.
9. Check the blast radius: do nearby flows still work?
10. Prove it with before and after from the real app: a video when needed, otherwise an image, otherwise text.

Finally, ask yourself what we missed, and offer to [redesign](redesign.md). Recommend it if this is a recurring bug or the bug class showed up in several places.

## Stuck on the root cause

Match the symptom against the Breaks in [bug-classes](../bug-classes/SKILL.md) and test the matches as hypotheses.

## Credible sources

Read the official docs first, and come back to these at each step:

- Official docs
- Prior art
- Issue trackers
- Forums
- Release notes
- Talks

## Fix smells

These usually mask a bug instead of fixing it:

- Tolerating bad data where it's read instead of fixing where it's written.
- Retries, delays or flags around a race instead of fixing the order.
- Special-casing what broke.
- Silencing errors.
- Recovering instead of preventing.
