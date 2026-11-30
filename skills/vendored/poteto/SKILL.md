---
name: poteto
description: Review a diff the way poteto would. Covers AI slop in code, comments that should die, and module design red flags. Runs only when explicitly invoked.
disable-model-invocation: true
---

# Poteto review

Review the scope the user gives, or else the current diff against the base branch, default `main`, including the working tree. Run each lens below and report its findings. If the user names one lens, run only that one.

| Lens | Read | Finds |
|------|------|-------|
| Slop | [deslop.md](deslop.md) | Unneeded comments, abnormal defensive checks, `any` casts, deep nesting, patterns foreign to the file |
| Comments | [comment-sicko.md](comment-sicko.md) | Comments and lint suppressions that should die, and the symbols to reshape so the comment isn't needed |
| Design | [design-red-flags.md](design-red-flags.md) | Shallow modules, information leakage, and other shapes to revise or reject |

Run the Comments lens in a fresh subagent with `comment-sicko.md` as its prompt, so it judges the code without your context. Check its report before acting on it: reject flags that misread the code or reach outside the scope.

For TypeScript type rules, use `poteto-ts`.
