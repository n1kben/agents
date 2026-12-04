---
name: encode-lessons
description: Make sure a mistake can't happen twice, and install the bundled lint rules. Use when the user corrects you, a review comment lands, a check fails, you repeat a mistake, when handing off, when asked to sweep a project, or when a project lacks the bundled rules.
disable-model-invocation: true
---

Assume every contributor is an agent that copies the nearest example and takes the shortest path that compiles. A written rule doesn't stop it; structure does.

Find the mistake in this moment or this session. When sweeping a project, mine its commits, reverts and review comments, and group the mistakes into classes; a class counts once it has happened twice. At handoff, also look for context the user gave that you could have looked up, checks you skipped and skills that should have fired. Keep a lesson only if it will still hold in six months and changes what an agent does.

Fix each at the strongest home that works:

1. Change the design or types so the mistake can't be written.
2. A lint or CI check whose error names the fix.
3. A test.
4. A script or skill, for work done by hand again and again.
5. A sharper description, for a skill that should have fired.
6. A written rule, only when it needs judgment: in the project's README or AGENTS.md, or in the user's own skills or global instructions when it's about how they work.

Prove a check fails on the real mistake and passes on the fix. If existing code already breaks it, fail only on new violations.

Delete any written rule a check replaces, and old code an agent would copy.

Make changes in the project yourself and show them. Ask before editing the user's own skills or global instructions, since they affect every session. If a lesson applies beyond this project, propose adding it to the bundled rules.

## Bundled rules

`assets/` holds lint rules. Copy the ones the project needs into `tools/`, wire them into its linter and CI, and run them. Once copied, they belong to the project.
