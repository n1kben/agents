---
name: bug-classes
description: A catalog of bug classes in UIs, APIs and any code. Each says how it breaks, what to ask of the code, and the fix that removes the whole class.
disable-model-invocation: true
---

Read [general.md](general.md), plus [ui.md](ui.md) for a UI or [api.md](api.md) for an API. Each class has:

- **Breaks:** what the failure looks like. Use it to find bugs, or to match a symptom you already have.
- **Probe:** a question to ask of the code.
- **Fix:** the design change that removes the class, not just one instance.
