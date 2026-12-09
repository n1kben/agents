---
name: bug
description: Fix a bug at its root cause, reproduced in the real app, with before and after proof.
disable-model-invocation: true
---

Fix the bug at its root cause. A bug is a signal, not just something to patch. Report what you did and found at each step.

1. Triage: is it really a bug? Is it a duplicate, already fixed, or in progress?
2. Reproduce it twice the way I hit it, in the real app, without faking the state. If only part reproduces, fix that and ask me about the rest. If nothing does, stop and tell me what you tried.
3. Find the root cause: where did it first go wrong? Check official docs and prior art. Don't anchor on your first guess: form competing hypotheses and confirm one with runtime evidence before you fix it. When a fix fails, question what you assumed before you try another.
4. Fix the cause, not the symptom. Ask why it broke before you decide how to handle it. Null checks, try/catch, retries, fallbacks and defaults usually mask a bug instead of fixing it.
5. Fix the bug class, not the instance: where else does this pattern show up?
6. Close the test gap: did anything test this area? If not, add tests for what users do there, not just for this bug, including a regression test that fails without the fix.
7. Close the observability gap: was the cause hard to find? Make the next bug like this point straight to its cause.
8. Challenge the fix: is it the root cause or a guess, a hack, or more than it needs to be? Act on what you find.
9. Check the blast radius: do nearby flows still work?
10. Prove it with before and after from the real app: a video when needed, otherwise an image, otherwise text.

Finally, ask yourself what we missed, and offer to run bug-redesign. Recommend it if this is a recurring bug or the bug class showed up in several places.
