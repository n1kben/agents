# Coding

- Put cleanup in `finally` or a scope guard, so it runs the same on success, error and cancel. Cleanup that only runs at the end of the happy path is skipped when something throws, and bugs on rare paths go unnoticed because nothing exercises them.

Sources: [Join Your Threads](https://matklad.github.io/2019/08/23/join-your-threads.html)
