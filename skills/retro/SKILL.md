---
name: retro
description: Look back on sessions and report what would make the next one go smoother.
disable-model-invocation: true
---

Look back on this session, or the ones the user points you at, and tell the user what would make the next one go smoother. Report only: don't change anything.

- Corrections: where did the user have to step in? Quote them.
- Waste: where did the agent work harder than needed, or keep the user waiting?
- Language: where did words get in the way? Propose names.
- Missed skills: which skill should have kicked in and didn't?
- Hindsight: knowing what we know now, what would we have built differently in the code?

For each finding, show where it happened, whether it's a repeat or a rule already covered it, and whether a check could catch it instead of a rule. No fixes besides names. Nothing to report is fine.

## Glossary

Approved names go in the project's `GLOSSARY.md`, referenced from `AGENTS.md`. Then suggest renaming the code to match, as a separate task.
