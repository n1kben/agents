# Scripting

- Run commands with an argument list, never a string built for the shell. Interpolated strings break on spaces and quotes, and they are an injection hole.
- Keep CI config thin: it only calls the project's own scripts, so every check runs the same locally and a CI failure can be reproduced before pushing. Adding a test shouldn't touch the CI file.

Sources: [; echo Shell Injection](https://matklad.github.io/2021/07/30/shell-injection.html), [make.ts](https://matklad.github.io/2026/01/27/make-ts.html), [CI in a Box](https://matklad.github.io/2026/02/06/ci-in-a-box.html), [CI Dream](https://matklad.github.io/2023/12/24/ci-dream.html)
