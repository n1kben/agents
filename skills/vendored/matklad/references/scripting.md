# Scripting

- Run commands with an argument list, never a string built for the shell. Interpolated strings break on spaces and quotes, and they are an injection hole.

Sources: [; echo Shell Injection](https://matklad.github.io/2021/07/30/shell-injection.html), [make.ts](https://matklad.github.io/2026/01/27/make-ts.html)
