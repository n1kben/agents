---
name: write-skill
description: Write skills that are short, plain and actually change what the agent does.
disable-model-invocation: true
---

A good skill changes what the agent does. Models are smart, so less is more: only write what the agent would get wrong without it.

- One job: do one thing, and link to other skills instead of copying them.
- The goal, not the steps: say what you want and let the agent figure out how.
- The why: when a rule needs a reason, say why it matters to the user, not how it works.
- Plain words: write it the way the user talks. Good domain words are fine. Jargon, caps and role-play aren't.
- General: don't overfit it to the case that started it, one project or one tool.
- Concrete: add an example only when the words alone are unclear. Vague is as bad as long.
- Short description: if the model invokes it, say when to use it. If the user does, say what it's good for.

Read it back, cut what the agent would do anyway, and keep it simple, stupid.
