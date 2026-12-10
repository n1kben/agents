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

Write the plan as a table of what you'll try. Try each row in the running app, the way a real user under real conditions would, and add rows as you find more.

Fill in each row's result: broke, with a screenshot or recording and where the fix goes; held; or untested, with why. Hand back the table, and fix nothing until I ask.
