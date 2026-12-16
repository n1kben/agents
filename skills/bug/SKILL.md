---
name: bug
description: Use when fixing a bug.
---

Fix the bug at its root cause. A bug is a signal, not just something to patch.

Follow these steps in order, and report what you did and found at each one:

1. Triage
2. Reproduce
3. Find the root cause
4. Fix
5. Close the test gap
6. Challenge the fix
7. Prove it
8. Suggest a redesign, if needed

At each step, check credible sources: official docs first, then prior art, issue trackers, forums, release notes and talks.

## 1. Triage

Is it intended behavior, a duplicate, already fixed or in progress? If so, stop and tell the user.

## 2. Reproduce

Reproduce it twice the way the user hit it, in the real app, without faking the state.

- If only part reproduces, fix that and ask the user about the rest.
- If nothing does, stop and tell the user what you tried.

## 3. Find the root cause

Where did it first go wrong, and why?

- If it was fixed before and came back, learn why that fix didn't hold.
- Form competing hypotheses. If you run out, match the symptom against the Breaks in [bug-classes](../bug-classes/SKILL.md) for more.
- Confirm with runtime evidence before you fix it.

## 4. Fix

If a fix fails, question what you assumed before you try another. Avoid fix smells, which usually mask a bug instead of fixing it:

- Tolerating bad data where it's read instead of fixing where it's written.
- Retries, delays or flags around a race instead of fixing the order.
- Special-casing what broke.
- Silencing errors.
- Recovering instead of preventing.

## 5. Close the test gap

Did anything test this area? If not, add tests for what users do there, not just for this bug, including a regression test that fails without the fix.

## 6. Challenge the fix

Adversarially verify it, and act on what you find:

- Is it the root cause, or a guess?
- Is it a fix smell, or more than it needs to be?
- Do nearby flows still work?

## 7. Prove it

Show before and after from the real app: a video when needed, otherwise an image, otherwise text.

## 8. Suggest a redesign

Suggest a [redesign](redesign.md) if any of these is true, and tell the user which:

- The bug came back, or an earlier fix didn't hold.
- The same mistake shows up in other places. Search the codebase for it, and tell the user where instead of fixing it there.
- This area keeps getting bugs, even different ones.
- The only fix you found is a fix smell.
- The fix had to change several places that must stay in sync.
- The area is hard to test.
- Nothing stops the next person from making the same mistake.
