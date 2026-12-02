# Concurrency

## Lifetimes

- Tie every task to a scope that waits for it. Then tasks form a tree: it's clear what runs at the same time, and errors have somewhere to go.
  ```ts
  await Promise.all([indexFiles(signal), watchFs(signal)]) // not: indexFiles(); watchFs(); return
  ```
- When one task in a scope fails, raise its error right away and cancel the others; don't wait for the rest to finish first. A job once hid a dead thread's error for hours this way.
  ```ts
  const ac = new AbortController()
  const tasks = jobs.map((job) => job(ac.signal))
  try { await Promise.all(tasks) }
  catch (e) { ac.abort(); await Promise.allSettled(tasks); throw e }
  ```
- Never expose an API that starts background work without a way to wait for it. Otherwise a test can only sleep and hope the work is done.
  ```ts
  function refreshInBackground(): Promise<void> { return refresh() } // not: { void refresh() }; the test awaits it
  ```
- Run tasks on one shared pool and wait for the pool at the end. Physical threads stay apart from logical tasks, and there's one place to check nothing leaked.
  ```ts
  pool.spawn(job); ...; await pool.join() // asserts no task is still pending
  ```
- Stop a worker by closing its input, not by sending a special stop message. Then normal stop and a crashed parent take the same path.
  ```ts
  for await (const msg of inbox) handle(msg) // worker ends when inbox closes
  inbox.close()                              // not: inbox.send({ type: "stop" })
  ```
- Close a worker's input before waiting for it. In the other order the worker waits for input and the owner waits for the worker, and shutdown hangs.
  ```ts
  inbox.close(); await worker  // not: await worker; inbox.close()
  ```
- A child process should exit when its parent dies, for example by exiting when stdin closes. A `finally` in the parent doesn't run if the parent is killed. Needs control of the child, and stdin from `/dev/null` closes at once.
  ```ts
  process.stdin.on("end", () => process.exit(0)) // in the child; parent spawns with stdin: "pipe"
  ```
- If nothing ever gets canceled, it's parallelism, not concurrency: split the work into independent parts, which is simpler.
  ```ts
  await Promise.all(rows.map(renderRow))  // parallel: no part ever stops another
  await Promise.race([search(), timeout()]) // concurrent: the loser must be canceled
  ```
- Say in the interface whether work may run concurrently or must. "May" can run inline and never fails to start; "must" needs a thread and can fail.
  ```ts
  io.async(f)       // may run concurrently, infallible
  io.concurrent(f)  // must run concurrently, can fail if no thread is free
  ```
- For data-parallel work, prefer broadcasting one job to every worker and waiting for all of them, with the job pulling items from a shared queue. It's simpler than a pool that sends each job to one thread.
  ```ts
  inParallel(() => { let row; while ((row = rows.next())) render(row) })
  ```

Sources: [Join Your Threads](https://matklad.github.io/2019/08/23/join-your-threads.html), [Exceptions vs Structured Concurrency](https://matklad.github.io/2018/07/24/exceptions-in-structured-concurrency.html), [How to Test](https://matklad.github.io/2021/05/31/how-to-test.html), [Stopping a Rust Worker](https://matklad.github.io/2018/03/03/stopping-a-rust-worker.html), [UNIX Structured Concurrency](https://matklad.github.io/2023/10/11/unix-structured-concurrency.html), [Zig's Io.Threaded is Neat](https://matklad.github.io/2026/08/06/neat-io-threaded.html), [Hard Mode Rust](https://matklad.github.io/2022/10/06/hard-mode-rust.html)

## Cancellation

- Tell apart three things. Synchronous cancellation is done when the call returns. Asynchronous cancellation asks, then waits for the other side to confirm. Graceful shutdown stops accepting work and drains what's in flight. Async cancellation shapes the whole code, so ask early whether it's needed or sync will do.
  ```ts
  task.cancel()                                  // sync: finished here
  task.requestCancel(); await task.done          // async: may still run until awaited
  server.stopAccepting(); await server.drained   // graceful shutdown
  ```
- Don't free or reuse anything the other side may still touch until it confirms it stopped.
  ```ts
  // buffer handed to a worker thread for encryption; the request gets canceled
  worker.requestCancel(); await worker.done; pool.release(buffer) // not: release right away
  ```
- Cancellation isn't an error. Don't log or alert on it.
  ```ts
  catch (e) { if (signal.aborted) return; log.error(e) }
  ```
- Make it safe to be killed at any moment without losing data, then let quitting be a plain kill. The crash path then gets tested on every quit.
  ```ts
  // writes are durable before they're acknowledged, so:
  onQuit(() => process.kill(process.pid, "SIGKILL"))
  ```

Sources: [Cancelation Terminology](https://matklad.github.io/2026/08/31/cancelation-terminology.html), [The Watermelon Operator](https://matklad.github.io/2024/09/24/watermelon-operator.html), [Zig's Io.Threaded is Neat](https://matklad.github.io/2026/08/06/neat-io-threaded.html)

## Shared state

- One thread doesn't mean no races. A read, then an `await`, then a write is a race, and new `await`s get added all the time. Mark sections that must stay atomic.
  ```ts
  const balance = await db.get(id)
  await audit(id)                      // another task may change the balance here
  await db.set(id, balance - amount)   // writes from a stale read
  ```
- Start each callback or continuation by asserting the state it assumes, since the state may have moved while the IO ran.
  ```ts
  function onBlockRead(block: Block) {
    assert(block.stage === "reading")
    block.stage = "readDone"
  }
  ```
- Pick the shape knowingly. One task per activity makes activities easy to add. One event loop that owns the state makes invariants easy to check, prioritize and log, and lets the loop hold the only lock.
  ```ts
  async function act1() { while (s.c1 > 0) { await sleep(1); s.c1--; checkBothZero() } }  // per task
  for await (const ev of events) { apply(s, ev); checkBothZero() }                      // one loop
  ```
- Don't publish an item before it's fully built, or another reader sees half of it. Hold the item's lock until it's filled in, not just until its index is assigned.
  ```ts
  values[i] = build(v); index.set(key, i)   // not: index.set(key, i) first, then fill values[i]
  ```
- When state is edited while background work reads it, let the edit win: cancel the work on the old state instead of blocking the edit. Edits carry newer, more useful data.
  ```ts
  onEdit(e) { inflight.abort(); apply(e); inflight = new AbortController() } // completion on old text is dropped
  ```
- Default to strong consistency, where every acknowledged edit is visible to later reads, and relax it only per feature.
  ```ts
  // goto-definition may answer from slightly stale state; rename waits for all edits
  ```
- In an event loop, take every ready event at once, then order, drop superseded ones and merge duplicates before handling them. Under load batches grow, so work grows slower than load. Handle writes before reads, merge adjacent edits, and apply backpressure per input kind.
  ```ts
  const batch = [await events.next(), ...events.drainReady()]
  for (const ev of coalesce(batch)) await handle(ev) // writes before reads, one edit per file
  ```
- Use a real mutex, not a hand-rolled spin wait, even for a short critical section. A preempted holder makes everyone spin. Spinning is fine only where preemption can't happen, or with no more threads than cores, pinned.
  ```
  // his benchmark under contention: spinlock worst case 123ms, OS-backed mutex 11ms
  ```
- For one-time lazy init, prefer having the caller run init and pass the state in, over a spin-wait on a flag.
  ```ts
  const state = init(); serve(state) // not: getState() spinning until another thread finishes init
  ```
- Spread contention. Split a hot shared map into shards chosen by hash bits, and let each thread grab a block of IDs from a shared counter instead of one at a time.
  ```ts
  const shard = shards[hash & 0xf]               // 16 locks and maps, not 1
  if (next % 1024 === 0) next = counter.add(1024) // one atomic op per 1024 IDs
  ```
- Refer to shared items by stable indexes into append-only storage that never moves. Readers need no lock, and holding an index proves the item was published.
  ```ts
  const i = table.intern(v)  // segments are never reallocated
  table.get(i)               // safe without a lock
  ```

Sources: [On Async Mutexes](https://matklad.github.io/2025/11/04/on-async-mutexes.html), [Concurrent Expression Problem](https://matklad.github.io/2021/04/26/concurrent-expression-problem.html), [Data Oriented Parallel Value Interner](https://matklad.github.io/2023/04/23/data-oriented-parallel-value-interner.html), [Zig Language Server And Cancellation](https://matklad.github.io/2023/05/06/zig-language-server-and-cancellation.html), [Scalar Select Anti-Pattern](https://matklad.github.io/2025/05/14/scalar-select-aniti-pattern.html), [Spinlocks Considered Harmful](https://matklad.github.io/2020/01/02/spinlocks-considered-harmful.html), [Mutexes Are Faster Than Spinlocks](https://matklad.github.io/2020/01/04/mutexes-are-faster-than-spinlocks.html)
