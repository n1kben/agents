# Concurrency

## Lifetimes

- Tie every task to a scope that waits for it. When one fails, raise its error right away and cancel the others; don't wait for the rest first.
- Never expose an API that starts background work without a way to wait for it. Tests can't observe it, and the usual patch is sleeps.
- Stop a worker by closing its input, not by sending a special stop message. Then normal stop and a crashed parent take the same path.
- A child process should exit when its parent dies, for example by exiting when stdin closes. A `finally` in the parent doesn't run if the parent is killed.
- If nothing ever gets canceled, it's parallelism, not concurrency: split the work into independent parts, which is simpler.

Sources: [Join Your Threads](https://matklad.github.io/2019/08/23/join-your-threads.html), [Exceptions in Structured Concurrency](https://matklad.github.io/2018/07/24/exceptions-in-structured-concurrency.html), [How to Test](https://matklad.github.io/2021/05/31/how-to-test.html), [Stopping a Rust Worker](https://matklad.github.io/2018/03/03/stopping-a-rust-worker.html), [UNIX Structured Concurrency](https://matklad.github.io/2023/10/11/unix-structured-concurrency.html), [Neat IO Threaded](https://matklad.github.io/2026/08/06/neat-io-threaded.html)

## Cancellation

- Tell apart three things. Synchronous cancellation is done when the call returns. Asynchronous cancellation asks, then waits for the other side to confirm. Graceful shutdown stops accepting work and drains what's in flight.
- Don't free or reuse anything the other side may still touch until it confirms it stopped.
- Cancellation isn't an error. Don't log or alert on it.
- Make it safe to be killed at any moment without losing data, then let quitting be a plain kill. The crash path then gets tested on every quit.

Sources: [Cancelation Terminology](https://matklad.github.io/2026/08/31/cancelation-terminology.html), [The Watermelon Operator](https://matklad.github.io/2024/09/24/watermelon-operator.html), [Neat IO Threaded](https://matklad.github.io/2026/08/06/neat-io-threaded.html)

## Shared state

- One thread doesn't mean no races. A read, then an `await`, then a write is a race. Mark sections that must stay atomic, and after each `await` check the state you assume.
- Don't publish an item before it's fully built, or another reader sees half of it.
- When state is edited while background work reads it, let the edit win: cancel the work on the old state instead of blocking the edit.
- Default to strong consistency, where every acknowledged edit is visible to later reads, and relax it only per feature.
- In an event loop, take every ready event at once, then order, drop superseded ones and merge duplicates before handling them.
- Use a real mutex, not a hand-rolled spin wait.

Sources: [On Async Mutexes](https://matklad.github.io/2025/11/04/on-async-mutexes.html), [Data-Oriented Parallel Value Interner](https://matklad.github.io/2023/04/23/data-oriented-parallel-value-interner.html), [Zig Language Server And Cancellation](https://matklad.github.io/2023/05/06/zig-language-server-and-cancellation.html), [Scalar Select Anti-Pattern](https://matklad.github.io/2025/05/14/scalar-select-aniti-pattern.html), [Spinlocks Considered Harmful](https://matklad.github.io/2020/01/02/spinlocks-considered-harmful.html)

## Testing

- Test concurrent code with a seeded scheduler that runs one step at a time, and compare the result with a simple sequential model. A failing seed replays and shrinks.
- For small structures, try every interleaving up to a bound, so passing means correct.

Sources: [Properly Testing Concurrent Data Structures](https://matklad.github.io/2024/07/05/properly-testing-concurrent-data-structures.html)
