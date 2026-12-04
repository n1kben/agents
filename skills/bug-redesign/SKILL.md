---
name: bug-redesign
description: After a bug fix, redesign the code with me so this class of bug can't happen, with before and after proof.
disable-model-invocation: true
---

A bug is a signal the design is missing something. Run this after bug, in the same session, with the fix as a guide.

1. Name what the design was missing.
2. Think from scratch, not from the current code: knowing this, what would we build?
3. If the situation should never happen, first look for what to remove.
4. Make this class of bug impossible. Prefer structure, then types, then a lint that says what to do instead, then a test. Docs last.
5. Challenge it: is the bug impossible now, or just moved? Is there something simpler?
6. Talk it through with me before you build, one question at a time. Cutting a feature is fine if you can argue for it.
7. Build it and show before and after proof from the real app.
