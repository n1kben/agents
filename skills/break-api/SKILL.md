---
name: break-api
description: Break an API the way real use does, against the running server, and show what broke.
disable-model-invocation: true
---

Break this API the way real use does.

First, read the code for what it assumes, and plan how real use breaks each assumption:

- **Data:** the worst real values for every input: missing, null, zero, huge, wrong type, unknown fields, other languages, money, and dates across time zones.
- **Access:** other users, other tenants, lower roles, expired tokens, and fields the caller shouldn't set or see.
- **Concurrency:** the same request many times at once, and two users changing the same thing.
- **Interruptions:** retries after a timeout, dying mid-write, and webhooks or messages arriving twice or out of order.
- **Volume:** huge payloads, many rows, and data changing between pages.
- **Dependencies:** the database and third parties being slow, failing or down.
- **Old clients:** the clients already out there, and values they don't know.

Write the plan as a table of what you'll try. Try each row against the running server, the way real clients under real conditions would. When something breaks or surprises you, explore that category of break and add rows for what you find. Set up what a row needs, like a second user, instead of skipping it.

Check what got stored and what others see, not just the response. Use test accounts and data, never production or real third parties.

Hand back three tables:

- **Broke:** with the requests and responses that prove it, where the fix goes, and how and how often a real client hits it.
- **Held.**
- **Unverified:** what you couldn't try or make happen, and why.

Only what you proved against the running server goes in the first two. Fix nothing until the user asks, then fix each break at its root cause with [bug](../bug/SKILL.md). Never fix what's unverified.
