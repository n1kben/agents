# Debugging

## Read code to find bugs

- Find bugs by reading code slowly. Build a precise model of the program in mind, then look for the diff between that model and the code. Careful reading finds real bugs even in old, battle-tested code, and re-reading a module written last year finds subtle ones.
  Example: just trying to understand IntelliJ's 500-line `ImmutableText.java` rope, he found a bug in it.
- Read predictively. Work out the problem the code solves, imagine a solution, then read the diff between it and the code. A non-empty diff is either a bug in the code or a gap in understanding; both are worth chasing.
  Example: expecting a retry loop to cap attempts and finding none means either a missing limit or a reason not yet seen.
- Don't read files top to bottom. Read along control flow: start at `main` and follow an imaginary program counter with goto-definition. Then read along state: pick the key fields and find every place that creates or changes them.
  Example: with no repro, he took a recently added `connection.peer = header_peer`, searched for every `connection.peer`, and the gap in his model showed up at once.
- Give a thing the same name everywhere, so a text search finds every use. Avoid `self`/`this` and ad-hoc aliases for the key objects.
  ```ts
  const c = this.conn; c.peer = p     // search for "connection.peer" misses it
  connection.peer = headerPeer        // found
  ```
- Collect the patterns that breed bugs in the codebase and treat them as smells. A tricky function on its own is usually fine; a tricky interaction between functions is where bugs hide.
  Example: in Zig, an allocator and a `try` in the same scope need care, because an early return can leak what was just allocated.
- When an algorithm or invariant doesn't click, ask of each condition: what breaks if it is removed? Until there's an answer, it isn't understood.
  Example: in Paxos, "what breaks if `Vote` doesn't advance `maxBal`?"

Sources: [Look Out For Bugs](https://matklad.github.io/2025/09/04/look-for-bugs.html), [Always Be Blaming](https://matklad.github.io/2026/05/18/always-be-blaming.html), [Notes on Paxos](https://matklad.github.io/2020/11/01/notes-on-paxos.html)

## Reproduce

- When a test fails in complex code, delete code first, then debug the minimal failing case. Adding code to make the test pass goes nowhere.
  Example: comment out half the branches in the failing function; if it still fails, the bug is in the half that's left.
- To reproduce a timing or rare-path bug, take over the layer below and force the slow or failing path.
  Example: to show priority inversion in Rust's `getrandom`, he replaced libc's `poll` with his own slow version, which made the first thread get preempted inside the spinlock every time. In TS, pass in a fake `fs` whose `read` waits 5 seconds.

Sources: [Role Of Algorithms](https://matklad.github.io/2023/08/13/role-of-algorithms.html), [Spinlocks Considered Harmful](https://matklad.github.io/2020/01/02/spinlocks-considered-harmful.html)

## Look inside the running program

- Use the debugger as a REPL: run to the line under the cursor, then evaluate new expressions in that frame. Don't step. Saying where to be beats saying how to get there, and it turns debugging into experiments at interesting points.
  Example: in IntelliJ, "Run to Cursor" on the suspicious line, then "Quick Evaluate" a fresh `items.filter(i => i.id === id)` there.
- Make every data structure printable for debugging, in a compact one-line form and a pretty multi-line form. Being able to dump any value is a big productivity boost for printf debugging.
  Example: Rust derives `Debug` for free: `{:?}` prints on one line, `{:#?}` prints indented.

Sources: [A Debugger is a REPL is a Debugger](https://matklad.github.io/2025/03/25/debugger-is-repl-is-debugger.html), [Why is Rust the Most Loved Programming Language?](https://matklad.github.io/2020/02/14/why-rust-is-loved.html)

## Fix the class of bug

- When a bug is found, look one level deeper before fixing it. It often points at a bigger problem; close off the whole class, with missing infrastructure, a CI check, or by deleting the knob that caused the confusion.
  Example, all from one day: a poor out-of-disk error message led to adding infrastructure for all fatal errors. A typo PR that also reformatted Go code showed `gofmt` wasn't in CI, so he added it. A wrong log message came from two near-identical config parameters; first he made them equal, then removed the parameter entirely.
- When the obvious fix is a local workaround and it feels like there should be a more elegant solution, keep looking for a structure that makes the whole class of bug unlikely.
  Example: a `defer assert(postcondition)` failed from unintended reentrancy. Rather than "just `.next_tick` it", he looked for a structure that makes that whole class of reentrancy unlikely.

Sources: [Try to Fix It One Level Deeper](https://matklad.github.io/2024/09/06/fix-one-level-deeper.html)
