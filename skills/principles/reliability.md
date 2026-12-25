# Reliability

Ask: what does this throw away, and what happens if it runs twice, at the same time as something else, or dies halfway?

## Keep every fact

Why: code can be rewritten, but data can't be recovered once it's gone, and later someone asks for what nobody stored.

- **Unrecorded facts**
  - Breaks: an account is deleted and nothing says when or by whom; a reading is stored without the device that took it.
  - Probe: what is known at write time (when, who, why) that isn't stored?
  - Bad → good: `DELETE FROM accounts WHERE id = ?` → `UPDATE accounts SET deleted_at = now(), deleted_by = ?`.
  - Unless: it can be derived later.
- **Stored conclusions**
  - Breaks: a flight stored as "delayed"; the rule for "delayed" changes and old rows can't be recomputed.
  - Probe: is this what happened, or a conclusion drawn from it under today's rules?
  - Bad → good: `status: "delayed"` → `scheduled_at`, `departed_at`; `done: boolean` → `done_at: timestamp`.
  - Unless: you store the conclusion too, as a cache that can be rebuilt.
- **Destructive updates**
  - Breaks: a recipe edited in place, so last month's meal plan lists ingredients nobody cooked; an old order shows the customer's new address.
  - Probe: if this changes later, can you still answer "what was it at the time?"
  - Bad → good: `order.customer_id` used for the delivery address → `order.delivery_address` snapshotted at checkout.
  - Unless: it's live data, where a reference is what you want.
- **Conflated values**
  - Breaks: a rating of 0 means both "terrible" and "not rated yet"; two patients merged because they share a name and birthday.
  - Probe: can one value or record mean two different things?
  - Bad → good: `rating: 0` for unrated → `rating: null`; `id: "2024-SE-0042"` → a natural key plus separate `year` and `country` columns.
- **Duplicate entities**
  - Breaks: two rows for the same customer, each with half the orders.
  - Probe: what stops two records representing the same real thing?
  - Bad → good: no constraint → `UNIQUE (org_id, email)`.
- **Orphaned references**
  - Breaks: orphaned rows, dangling references.
  - Probe: what happens to children when the parent is deleted?
  - Bad → good: no rule → `REFERENCES orders(id) ON DELETE CASCADE`, or one place in app code that owns the cascade.
  - Unless: foreign keys would block sharding or soft-deletes (GitHub and Zendesk skip them; Goedecke). Then tolerate orphans in app code.

## Make writes atomic and durable

Why: half-done state is the hardest kind to find and repair.

- **Partial writes**
  - Breaks: a crash between step 2 and step 3 leaves half-done state.
  - Probe: if the process dies between any two lines here, what state is left?
  - Bad → good: `debit(a); credit(b)` → both in one transaction; `writeFile(path)` → write to temp, then rename.
- **Dual writes**
  - Breaks: the DB write succeeds and the queue publish fails, or vice versa.
  - Probe: are two systems written without a shared transaction?
  - Bad → good: `db.save(order); queue.publish(event)` → insert the event into an outbox table in the same transaction, and relay it.
- **Lost acknowledged writes**
  - Breaks: acknowledged data lost on crash; backups that never restore.
  - Probe: when was a restore last tested?
  - Bad → good: respond, then write → write durably, then respond; untested backups → scheduled restore tests.

## One writer at a time

Why: the last save wins, and the first change disappears without a trace.

- **Lost update**
  - Breaks: two tabs edit the same settings and one silently undoes the other.
  - Probe: what happens when two clients update this at the same time?
  - Bad → good: `UPDATE settings SET … WHERE id = ?` → `… WHERE id = ? AND version = ?`, or `If-Match: <etag>`.
- **Check-then-act (TOCTOU)**
  - Breaks: `if (!exists) create()` races with another request and creates a duplicate.
  - Probe: can the world change between the check and the action?
  - Bad → good: `if (!find(email)) insert(email)` → `INSERT … ON CONFLICT DO NOTHING` with a unique constraint.
- **Race conditions**
  - Breaks: two requests, workers or user actions mutate the same state; deleting an item while its edit is saving.
  - Probe: how many writers can touch this state, and which actions can overlap?
  - Bad → good: any worker updates any entity → one writer per entity (Martin Thompson), or pending operations modeled in state and serialized.
- **Message ordering**
  - Breaks: `OrderShipped` processed before `OrderPaid`.
  - Probe: does correctness depend on arrival order?
  - Bad → good: apply events as they arrive → partition by entity key, check a per-entity sequence number.
  - Unless: handlers are designed so order doesn't matter.
- **Stale responses**
  - Breaks: a slow response for page 1 arrives after page 2 and overwrites it; fast typing shows results for an old query.
  - Probe: if responses arrive in a different order than requests, what does the user see?
  - Bad → good: `fetch(q).then(setResults)` → `useQuery(["search", q])`, or abort the previous request.
- **Optimistic update divergence**
  - Breaks: the client's optimistic state never reconciles with the server's.
  - Probe: what happens when the server response differs from the guess, or the request fails?
  - Bad → good: patch local state and forget → patch, then replace with the server response, or roll back on failure.
- **Stale reads**
  - Breaks: a client writes, then reads from a replica that hasn't seen the write.
  - Probe: can a client read its own write immediately?
  - Bad → good: reads always go to a replica → reads after a write go to the primary, or use session consistency.
- **Clock skew**
  - Breaks: comparing timestamps from different machines to decide order.
  - Probe: are wall-clock times from different hosts compared?
  - Bad → good: `if (a.createdAt > b.createdAt)` across hosts → a sequence number, or `now()` from the DB only.
- **Deadlock and hangs**
  - Breaks: locks taken in different orders; an outbound call waits forever.
  - Probe: does every outbound call have a deadline? Are locks always taken in the same order?
  - Bad → good: `await fetch(url)` → `await fetch(url, { signal: AbortSignal.timeout(2000) })`; locks in any order → one fixed order.
- **Starvation and priority inversion**
  - Breaks: a flood of low-priority jobs keeps urgent ones waiting.
  - Probe: can low-priority work block high-priority work?
  - Bad → good: one shared pool → separate pools per priority, short critical sections.

## Make side effects safe to repeat

Why: retries, double clicks and restarted jobs all repeat calls, and a call outside your system can't be rolled back.

- **Duplicate side effects**
  - Breaks: a retry after a timeout charges a card twice; a double click creates two orders; an import that crashed at row 500 resends the first 500 emails.
  - Probe: what happens if this request, message or job runs twice?
  - Bad → good: `charge(card, amount)` → `charge(card, amount, idempotencyKey)` with the result stored; `toggle()` → `setStatus(paid)`; restart from row 0 → resume from the last done row.
- **Wrong target**
  - Breaks: staging calls the production webhook; a test emails a real customer.
  - Probe: where does the target come from, and what's the default?
  - Bad → good: `const URL = "https://api.prod…"` → `config.webhookUrl`, defaulting to a sandbox.
- **Blast radius**
  - Breaks: a webhook meant for one listing marks every listing sold; a session cleanup deletes users.
  - Probe: how many rows or targets will this touch?
  - Bad → good: `UPDATE listings SET sold = true WHERE …` run blind → `SELECT count(*)` first, then a dry run.

## Contain failures

Why: the system is only as reliable as its weakest call, so one failure mustn't spread.

- **Fragile dependencies**
  - Breaks: one dependency blip fails the whole request.
  - Probe: what happens when this dependency is slow or down?
  - Bad → good: one try, fail the page → retry with backoff and jitter on idempotent calls, within a budget, and degrade gracefully.
- **Retry amplification**
  - Breaks: three layers each retry three times: 27 calls.
  - Probe: how many layers retry this call?
  - Bad → good: retries in client, gateway and service → retries at one layer only.
- **Cascading failure**
  - Breaks: a slow service exhausts callers' threads, which then fail their callers.
  - Probe: can a failure here spread upstream?
  - Bad → good: unlimited calls to a sick service → circuit breaker, bulkheads, load shedding.
- **Poison messages**
  - Breaks: one malformed message blocks a queue forever.
  - Probe: what happens to a message that always fails?
  - Bad → good: retry forever → retry N times, then move it to a dead-letter queue.
- **Single point of failure**
  - Breaks: one host or region goes down and everything stops.
  - Probe: what is there only one of?
  - Bad → good: one instance → redundant instances.
- **Dropped work on shutdown**
  - Breaks: in-flight requests and jobs dropped on deploy.
  - Probe: what happens to work in progress when this process stops?
  - Bad → good: exit on `SIGTERM` → stop accepting, drain, then exit; recovery that's safe to run on every start (crash-only).

## Give every resource and task an owner

Why: nothing keeps running after its owner is gone.

- **Orphaned tasks**
  - Breaks: fire-and-forget work outlives its caller, fails silently, or leaks.
  - Probe: who awaits this task, and what cancels it?
  - Bad → good: `doWork()` without `await` → a scope that awaits or cancels it (Trio nurseries, Kotlin coroutine scopes, `AbortController`).
- **Resource leaks**
  - Breaks: unclosed handles, unremoved listeners, intervals running after unmount, `setState` after the component is gone.
  - Probe: is the release tied to the acquisition by structure?
  - Bad → good: `open(f); …; close(f)` → `using f = open(…)` or `defer close(f)`; `useEffect(() => { setInterval(tick) })` → return `() => clearInterval(id)`.
- **Effect dependency bugs**
  - Breaks: a stale closure reads old props; the effect never re-runs, or re-runs every render.
  - Probe: does this effect read anything not in its dependency list? Are dependencies stable?
  - Bad → good: `useEffect(() => load(id), [])` → `useEffect(() => load(id), [id])`, with the lint rule on.
- **Process leaks and PID reuse**
  - Breaks: ignored exit codes; zombies; deadlock on full pipes; grandchildren that survive a kill; a reused PID, so `kill(pid)` hits a stranger.
  - Probe: who reaps this child, drains its pipes, and kills its descendants?
  - Bad → good: `spawn(cmd)` and `kill(pid)` → a process library that does all three (duct), pidfd, or a supervisor that owns the tree.
- **Lost input**
  - Breaks: navigating away or a re-render discards what the user typed.
  - Probe: what happens to unsaved input on navigation, refresh or remount?
  - Bad → good: form state inside a remounting component → state above it, a draft saved, and a warning on unsaved changes.

## Put a limit on everything

Why: you know the worst case, and you can see when you get close to it.

- **Unbounded growth**
  - Breaks: unbounded caches, queues, retries, connection pools or payloads exhaust memory.
  - Probe: what is the upper bound on request size, result size, queue length and concurrency?
  - Bad → good: `new Map()` as a cache → an LRU with a max size; unbounded queue → bounded with backpressure.
- **Unbounded results**
  - Breaks: an endpoint returns every row.
  - Probe: what if this collection has a million items?
  - Bad → good: `GET /orders` → `GET /orders?limit=50&cursor=…`, with a max page size.
- **Unstable pagination**
  - Breaks: offset pagination skips or repeats items when data changes between pages.
  - Probe: what happens if a row is inserted while a client pages through?
  - Bad → good: `OFFSET 100` → `WHERE (created_at, id) > (?, ?)` on a stable, unique sort key.
- **Stale cache**
  - Breaks: a cache serves data after the source changed.
  - Probe: what invalidates this entry, and what happens if invalidation is missed?
  - Bad → good: key `user:42` → `user:42:v7`, or a short TTL.
  - Unless: deriving it is cheap. Then skip the cache.
- **Cache stampede**
  - Breaks: a cache expiry sends thousands of identical requests to the database.
  - Probe: what happens when this entry expires under load?
  - Bad → good: every miss hits the DB → single-flight request coalescing, with jittered expiry.
