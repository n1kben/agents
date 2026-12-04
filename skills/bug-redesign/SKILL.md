---
name: bug-redesign
description: Fix a bug by redesigning the code so it can't happen, with before and after proof from the real app.
disable-model-invocation: true
---

Bugs show where the design is wrong. Redesign the code so this bug can't exist.

1. Check that it's really a bug.
2. Reproduce it the way I hit it, in the real app. A test alone doesn't count. If you can't, stop and tell me what you tried.
3. Find the root cause. Check official docs and prior art.
4. Find other places with the same cause.
5. Redesign so the bug can't happen anywhere it could. Don't add a test.
6. Have a fresh subagent challenge the result: is this really the root cause, or a hack? Is there a simpler design? If it finds a real problem, redo it once.
7. Show proof from the real app, before and after: a video when needed, otherwise an image, otherwise text.
