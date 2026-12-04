---
name: unfold
description: Find the right shape for a hard part of a system from first principles: its meaning, concepts and laws, with everything else left plain. Use when "unfold" is mentioned, or when improve-codebase finds a hotspot that is scattered or tangled.
disable-model-invocation: true
---

Find the shape a hard part of a system wants, starting from what it means, not how it's built today. Unfold only what is hard to get right, scoped to what must stay consistent together. It earns its own abstraction even with one caller. Leave the rest plain, duplicated rather than bent to fit.

Work out:

- Meaning: what it stands for, apart from any code.
- Concepts: the few the problem needs, none buildable from the others, each with a small set of operations that compose. Everything else is built from those.
- Laws: what holds for every input, following from the meaning and from what users must see. Check each with a property test where you can, and on the real thing where only it can show it.
- Types: no invalid state can be represented, and values that must not mix get distinct types.
- Core and shell: a pure core decides, a thin shell does the effects. Describe the operations themselves as data only when they must run more than one way.

It's right when today's behavior falls out of it, the evidence that made it hard is gone, and it's simpler than what it replaces: fewer states, and fewer places that change them. Write it up with the evidence for each part.
