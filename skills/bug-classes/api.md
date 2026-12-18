# Bug classes: API

Bug classes specific to APIs, backends and services. Use together with [general.md](general.md), which covers classes that apply everywhere.

Each entry gives **Breaks** (how it fails), **Probe** (a question to ask of the code) and **Fix** (the structural fix that removes the class).

---

## 1. Request boundary

- **Trust boundary violations**
  - Breaks: request data used before it is parsed into domain types.
  - Probe: where does untrusted data enter, and is it parsed there?
  - Fix: parse at the edge into domain types; handlers receive only parsed values.
- **Mass assignment**
  - Breaks: a client sets `role: "admin"` because the handler copies the whole body into the model.
  - Probe: can the client set fields it shouldn't?
  - Fix: explicit input types per endpoint; never bind request bodies straight to models.
- **Over-exposure in responses**
  - Breaks: the response serializes the whole entity, including internal or sensitive fields.
  - Probe: what fields does this response contain, and which were meant to?
  - Fix: explicit response types; never serialize persistence models directly.
- **Inconsistent error contract**
  - Breaks: some endpoints return 200 with `{error}`, others 500 with HTML.
  - Probe: can a client handle every error from this endpoint the same way?
  - Fix: one error shape (e.g. RFC 9457 Problem Details); correct status codes.

## 2. Authorization and security

- **Broken access control** (OWASP #1)
  - Breaks: changing `/orders/123` to `/orders/124` returns someone else's order.
  - Probe: where is authorization checked, and can any path skip it?
  - Fix: authorize where the data is loaded (scope queries by the caller), not in each handler.
- **Injection**
  - Breaks: SQL, NoSQL, command or template injection.
  - Probe: can a request string reach a query, shell or template unparameterized?
  - Fix: parameterized queries; query builders; safe-by-construction types.
- **SSRF**
  - Breaks: a user-supplied URL makes the server call internal services.
  - Probe: does the server fetch any URL a client provides?
  - Fix: outbound allowlists; block internal address ranges.
- **Unsafe deserialization**
  - Fix: safe formats (JSON with schemas), never native object deserialization of untrusted input.
- **CSRF**
  - Fix: framework CSRF protection, SameSite cookies.
- **Least privilege**
  - Probe: what can this service's credentials do beyond what it needs?
  - Fix: scoped tokens, per-service credentials, capabilities.
- **Secrets and PII in logs**
  - Fix: `Secret<T>` that redacts; structured logs with field allowlists; retention policies.
- **Rate limiting and abuse**
  - Breaks: one client exhausts capacity or brute-forces a login.
  - Probe: what stops a client calling this 10,000 times a second?
  - Fix: rate limits per client and per endpoint.

## 3. Data consistency

- **Atomicity (partial failure)**
  - Breaks: a crash between step 2 and step 3 leaves half-done state.
  - Probe: if the process dies between any two lines here, what state is left?
  - Fix: transactions; write-to-temp-then-rename for files; the outbox pattern.
- **Dual writes**
  - Breaks: the DB write succeeds and the queue publish fails, or vice versa.
  - Probe: are two systems written without a shared transaction?
  - Fix: outbox pattern; change data capture.
- **Lost update**
  - Breaks: two writers read, modify and write; one change silently disappears.
  - Probe: what happens when two clients update this at the same time?
  - Fix: optimistic concurrency control (version numbers, `ETag`/`If-Match`).
- **Check-then-act (TOCTOU)**
  - Breaks: `if (!exists) create()` races with another request and creates a duplicate.
  - Probe: can the world change between the check and the action?
  - Fix: unique constraints, atomic upserts, compare-and-swap.
- **Referential integrity**
  - Breaks: orphaned rows, dangling references.
  - Probe: what happens to children when the parent is deleted?
  - Fix: explicit ownership and cascade rules, enforced in one place: foreign keys, or app code that tolerates orphans when FKs would block sharding or soft-deletes (GitHub and Zendesk skip them; Goedecke).
- **Duplicate entities**
  - Probe: what stops two records representing the same real thing?
  - Fix: natural keys, unique constraints.
- **Eventual consistency anomalies**
  - Breaks: a client writes, then reads from a replica that hasn't seen the write.
  - Probe: can a client read its own write immediately?
  - Fix: read-your-writes (route to primary, session consistency).
- **Durability**
  - Breaks: acknowledged data lost on crash; backups that never restore.
  - Probe: when was a restore last tested?
  - Fix: durable writes before acknowledging; backups with tested restores.
- **Cache invalidation**
  - Breaks: a server cache serves data after the source changed.
  - Probe: what invalidates this cache entry, and what happens if invalidation is missed?
  - Fix: key by version or content; short TTLs; derive instead of cache where cheap.

## 4. Concurrency and delivery

- **Race conditions**
  - Breaks: two requests or workers mutate the same state.
  - Probe: how many writers can touch this state?
  - Fix: single writer per entity (Martin Thompson); actor model; DB-level locking where needed.
- **Delivery semantics**
  - Breaks: at-least-once delivery or a client retry charges twice.
  - Probe: what happens if this request or message is processed twice?
  - Fix: idempotency keys stored with the result; idempotent operations (`PUT`, set-not-toggle).
- **Message ordering**
  - Breaks: `OrderShipped` processed before `OrderPaid`.
  - Probe: does correctness depend on arrival order?
  - Fix: sequence numbers per entity; partition by entity key; design handlers so order doesn't matter.
- **Liveness: deadlock and hangs**
  - Breaks: locks taken in different orders; an outbound call waits forever.
  - Probe: does every outbound call have a deadline? Are locks always taken in the same order?
  - Fix: deadlines propagated across calls; lock ordering; single owner.
- **Cache stampede (thundering herd)**
  - Breaks: a cache expiry sends thousands of identical requests to the database.
  - Probe: what happens when this entry expires under load?
  - Fix: request coalescing (single-flight); jittered expiry.
- **Starvation and priority inversion**
  - Fix: fair scheduling, short critical sections, separate pools per priority.
- **Clock skew**
  - Breaks: comparing timestamps from different machines to decide order.
  - Probe: are wall-clock times from different hosts compared?
  - Fix: one authoritative clock (e.g. the DB); logical ordering (sequence numbers).

## 5. Reliability

- **Fault tolerance**
  - Breaks: one dependency blip fails the whole request.
  - Probe: what happens when this dependency is slow or down?
  - Fix: retries with backoff and jitter on idempotent calls; retry budgets; graceful degradation.
- **Retry amplification**
  - Breaks: three layers each retry three times: 27 calls.
  - Probe: how many layers retry this call?
  - Fix: retry at one layer only.
- **Cascading failure**
  - Breaks: a slow service exhausts callers' threads, which then fail their callers.
  - Probe: can a failure here spread upstream?
  - Fix: circuit breakers, bulkheads, load shedding.
- **Poison messages**
  - Breaks: one malformed message blocks a queue forever.
  - Probe: what happens to a message that always fails?
  - Fix: bounded retries per message; dead-letter queues.
- **Resource exhaustion**
  - Breaks: unbounded queues, connection pools, payload sizes or result sets.
  - Probe: what is the upper bound on request size, result size, queue length and concurrency?
  - Fix: limits on everything (TigerStyle); backpressure; max page sizes.
- **Single point of failure**
  - Fix: redundancy.
- **Shutdown**
  - Breaks: in-flight requests and jobs dropped on deploy.
  - Probe: what happens to work in progress when this process stops?
  - Fix: graceful drain; crash-only design so recovery is always safe.

## 6. Pagination and collections

- **Unstable pagination**
  - Breaks: offset pagination skips or repeats items when data changes between pages.
  - Probe: what happens if a row is inserted while a client pages through?
  - Fix: cursor (keyset) pagination on a stable, unique sort key.
- **Unbounded results**
  - Breaks: an endpoint returns every row.
  - Probe: what if this collection has a million items?
  - Fix: mandatory pagination with a max page size.

## 7. Performance

- **N+1 queries**
  - Breaks: one query per item in a loop.
  - Probe: is there a query or call inside a loop?
  - Fix: batch loading (DataLoader, `WHERE id IN`); push ifs up, fors down.
- **Missing indexes**
  - Probe: does every frequent query filter and sort on indexed columns?
  - Fix: indexes driven by actual query patterns; check query plans.
- **Chatty APIs**
  - Breaks: a client needs ten calls to render one screen.
  - Fix: endpoints shaped around use cases; batching.
- **Tail latency**
  - Fix: deadlines, hedged requests, avoiding fan-out where possible.
- **Lock contention**
  - Fix: sharding, single writer, shorter transactions.

## 8. Compatibility and evolution

- **Breaking API changes**
  - Breaks: renaming or removing a field breaks existing clients.
  - Probe: does this change work for clients that haven't updated?
  - Fix: additive changes only; versioning; deprecate before removing.
- **Schema evolution**
  - Breaks: old records in a new format; a renamed enum value stored in the DB.
  - Probe: can the new code read every old record, and the old code every new one?
  - Fix: expand/contract (Fowler's Parallel Change); versioned schemas; never reuse names. Keep storage and transport loose, and parse strictly where the data is used, not in middlemen (Goedecke, kentonv).
- **Version skew during deploy**
  - Breaks: old and new instances run side by side and disagree.
  - Probe: does this work with N-1 and N running at the same time?
  - Fix: tolerant readers; expand/contract; deploy readers before writers.
- **Contract drift between services**
  - Fix: schema-first APIs (OpenAPI, protobuf); generated types; consumer-driven contract tests.

## 9. Operability

- **Misconfiguration**
  - Breaks: a missing or wrong env variable fails at the first request, not at startup.
  - Probe: what happens if this config value is missing or malformed?
  - Fix: typed config parsed and validated at startup; fail fast.
- **Environment drift**
  - Fix: dev/prod parity; same images everywhere.
- **Irreversible deploys**
  - Fix: separate deploy from release (feature flags); rollbacks; parallel implementations (Carmack).
- **Migrations coupled to deploys**
  - Breaks: a migration that the old code can't run against.
  - Fix: expand/contract; migrations compatible with both N-1 and N.

## 10. Observability

- **Missing context**
  - Breaks: an error can't be traced to its request or user.
  - Probe: can you follow one request across every service it touched?
  - Fix: correlation IDs, distributed tracing, structured logging.
- **Alert fatigue**
  - Fix: SLO-based alerting on user-visible symptoms.

---

## Sources

- OWASP Top 10 and OWASP API Security Top 10
- Martin Thompson: Single Writer Principle
- Martin Fowler: "Parallel Change", "Tolerant Reader"
- Chris Richardson: Transactional Outbox pattern
- Michael Nygard: *Release It!* (circuit breakers, bulkheads)
- Google SRE book (deadlines, retry budgets, load shedding, SLO alerting)
- RFC 9457: Problem Details for HTTP APIs
- George Candea and Armando Fox: "Crash-Only Software"
- TigerBeetle: TigerStyle
- Sean Goedecke: "Your code should be more flexible than your domain model" (https://www.seangoedecke.com/invalid-states/)
- Kenton Varda (kentonv): HN comment on why protobuf dropped `required` (https://news.ycombinator.com/item?id=18190005)
