---
name: bug
description: Fix a bug at its root cause, reproduced in the real app, with before and after proof.
disable-model-invocation: true
---

Fix the bug at its root cause. Report what you did and found at each step.

1. Check that it's really a bug.
2. Reproduce it twice the way I hit it, in the real app, without faking the state. This isn't optional. If only part reproduces, fix that and ask me about the rest. If nothing does, stop and tell me what you tried.
3. Find the root cause. Check official docs and prior art. When a fix fails, question what you assumed before you try another.
4. Fix the cause, not the symptom. Ask why it broke before you decide how to handle it. If your fix just skips the broken case, keep digging.
5. Fix the same cause everywhere else it shows up.
6. If nothing tested this area, the bug is a signal of a gap: we should have tests here. Add tests for what users do there, not just for this bug. At least one should fail without the fix.
7. Challenge the fix: is it the root cause or a guess, a hack, or more than it needs to be? Act on what you find.
8. Check that nearby flows still work.
9. Show before and after proof from the real app: a video when needed, otherwise an image, otherwise text.

Finally, offer to run bug-redesign.
