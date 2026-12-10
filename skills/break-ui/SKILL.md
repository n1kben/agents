---
name: break-ui
description: Break a UI the way real use does, in the running app, and show what broke.
disable-model-invocation: true
---

Break this UI the way real use does.

First, read the code and plan how real use could break it:

- **Data:** the worst real values for everything it shows.
- **States:** every state it can be in.
- **Interruptions:** what users do mid-action.
- **Conditions:** the sizes, themes and networks it really meets.

Write the plan as a table of what you'll try. Try each row in the running app, the way a real user under real conditions would, and add rows as you find more.

Fill in each row's result: broke, with a screenshot or recording and where the fix goes; held; or untested, with why. Hand back the table, and fix nothing until I ask.
