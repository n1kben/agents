---
name: principles
description: Engineering principles and the bug classes they prevent, grouped by quality attribute. Use when designing, writing, reviewing or debugging code, APIs, data models or UIs.
disable-model-invocation: true
---

Code is cheap to rewrite. What's still expensive is a mistake you can't undo, or one nobody notices. So move fast where a change can be taken back, and slow down for data, side effects, security, failures nobody would see, and anything others depend on.

Each file is one quality attribute, opening with the question to ask. Each principle says why, then lists the bug classes it prevents:

- **Breaks:** what the failure looks like. Use it to find bugs, or to match a symptom you already have.
- **Probe:** a question to ask of the code.
- **Bad → good:** the design change that removes the whole class, not just one instance.
- **Unless:** when the rule doesn't apply.

Read the files the work touches:

- [correctness.md](correctness.md): wrong states, missed cases, misused interfaces, values and units.
- [reliability.md](reliability.md): lost data, concurrency, side effects, failures, resources and limits.
- [security.md](security.md): untrusted input, authorization and leaks.
- [performance.md](performance.md): work per request, render and loop.
- [evolvability.md](evolvability.md): scope, coupling, interface shape and compatibility.
- [operability.md](operability.md): noticing failures, config and deploys.
- [testability.md](testability.md): determinism and test seams.
- [usability.md](usability.md): screen states, accessibility, locales and error contracts.

Sources are in [sources.md](sources.md).
