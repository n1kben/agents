# Handback

Decide how agents hand back finished work. Start from this template and ask what to change.

Put the sections to cover in chat in the README. With pull requests, also save the template as `.github/pull_request_template.md`.

````md
## Why

<!-- 1–2 sentences, plus links -->

## What

<!-- up to 5 lines, plus what it leaves out or disables -->

## Size

<!-- in a ```diff block, so added shows green and removed red: total files, then a + and a - line per kind: code, tests, docs, config/CI, generated (lockfiles, snapshots). Leave out kinds and lines with nothing, e.g.:
```diff
  25 files
+ code    254
- code    325
+ tests    95
- tests     1
+ docs     10
```
-->

## Files

<!-- each changed non-test file, with how many other non-test files import it, so shared files stand out, e.g.:
- `src/checkout/PrototypeBanner.tsx` 0
- `src/checkout/useCart.ts` 2
- `src/lib/format.ts` 41
-->

## Demo

<!-- one clip or screenshot per user-facing change. Practice the flow once and fix what goes wrong, then record it in one clean take -->

## Tested

<!-- 3–5 cases that matter, and what wasn't tried -->

## Merge risk

<!-- Low, Medium or High, and why. Only what raises it: what breaks, what's unverified, whether we'd notice, how hard to undo. Split one-way doors into their own PR -->
````
