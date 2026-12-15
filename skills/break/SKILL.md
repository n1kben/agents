---
name: break
description: Break a UI or API the way real use does, in the running app, and show what broke.
disable-model-invocation: true
---

Break this the way real use does.

First, read the code for what it assumes, and plan how real use breaks each assumption. Plan from the categories in [ui.md](ui.md) for a UI and [api.md](api.md) for an API, and from the Breaks and Probe of each class in [bug-classes](../bug-classes/SKILL.md).

Write the plan as a table of what you'll try. Try each row for real, the way real users and clients under real conditions would. When something breaks or surprises you, explore its category and try to find more. If a row needs something you don't have, set it up instead of skipping the row.

After each try, check for damage, not just what it showed. Something broke when real use ends up worse off, even if it looks fine:

- **Wrong data:** stale, mixed up, or overwritten by something older.
- **Lost data:** work or records that are gone.
- **Duplicated, or done to the wrong thing:** something that happened twice, or to another record.
- **Seen by the wrong person:** someone sees what they shouldn't.
- **Failure nobody notices:** it went wrong and nothing tells anyone.

Use test accounts and data, and only dev or sandbox third parties, never production.

Hand back:

- **Broke:** a section for each, with when, how and how often real use hits it, and its proof inline.
- **Held:** a table.
- **Unverified:** a table of what you couldn't try or make happen, and why. Each row here is a disappointment.

Only what you proved for real goes in the first two. Fix nothing until the user asks, then fix each break at its root cause with [bug](../bug/SKILL.md). Never fix what's unverified.
