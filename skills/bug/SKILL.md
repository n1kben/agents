---
name: bug
description: Fix a bug at its root cause, reproduced in the real app, with before and after proof.
disable-model-invocation: true
---

Fix the bug at its root cause.

1. Check that it's really a bug.
2. Reproduce it the way I hit it, in the real app. A test alone doesn't count. If you can't, stop and tell me what you tried.
3. Find the root cause. Check official docs and prior art.
4. Fix it. Don't add a test.
5. Have a fresh subagent challenge the fix: is this really the root cause, or a hack? Is there a simpler way to solve it? If it finds a real problem, redo the fix once.
6. Show proof from the real app, before and after: a video when needed, otherwise an image, otherwise text.

Bugs show where the design is wrong. Finally, suggest a redesign that makes this bug impossible, and list other places with the same cause.
