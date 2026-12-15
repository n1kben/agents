---
name: break-ui
description: Break a UI the way real use does, in the running app, and show what broke.
disable-model-invocation: true
---

Break this UI the way real use does.

First, read the code for what it assumes, and plan how real use breaks each assumption:

- **Data:** the worst real values for everything it shows: long, short, missing, zero, one, many, other languages, and dates across time zones.
- **States:** every state it can be in, like empty, loading, error and half filled in.
- **Interruptions:** what happens mid-action: double clicks, switching to another item, going back, reloading, leaving and coming back, and the data changing elsewhere.
- **Devices:** small and large screens, dark mode, zoom and large text, touch and keyboard.
- **Network:** slow, failing, dropped mid-request, and answering out of order.

Write the plan as a table of what you'll try. Try each row in the running app, the way a real user under real conditions would. When something breaks or surprises you, explore that category of break and add rows for what you find.

Hand back three tables:

- **Broke:** with a screenshot or recording, where the fix goes, and how and how often a real user hits it.
- **Held.**
- **Unverified:** what you couldn't try or make happen, and why.

Only what you proved in the running app goes in the first two. Fix nothing until the user asks, then fix each break at its root cause with [bug](../bug/SKILL.md). Never fix what's unverified.
