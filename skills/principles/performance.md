# Performance

Ask: what does this cost per request, render and loop, and what happens at 1000× the data?

## Estimate, then measure

Why: guesses about what's slow are usually wrong, and a rough number shows whether a design can work before you build it.

- **Optimizing by guess**
  - Breaks: hours spent speeding up code that wasn't the bottleneck; a design that misses its target even when done perfectly.
  - Probe: what's the napkin number (rows × bytes, calls × latency), and what did the profiler show?
  - Bad → good: rewriting a loop because it looks slow → profile first; "1M rows × 1KB = 1GB, ~1s to read from SSD" before choosing a full scan per request.
- **Noisy benchmarks**
  - Breaks: a 3% win that's only noise, or a real regression hidden by it.
  - Probe: how many runs, and is the gap bigger than the spread?
  - Bad → good: one `console.time` → many runs compared (`hyperfine`), or instruction counts.

## Push ifs up, fors down

Why: the cost of one call times n is the most common slowdown.

- **Accidentally quadratic**
  - Breaks: `find` inside `map` gets slow as the list grows.
  - Probe: is there a search inside a loop?
  - Bad → good: `orders.map(o => users.find(u => u.id === o.userId))` → `const byId = new Map(users.map(u => [u.id, u]))`, then `byId.get(o.userId)`.
- **N+1 queries**
  - Breaks: one query, call or fetch per item in a loop.
  - Probe: is there a call, query or fetch inside a loop?
  - Bad → good: `for (id of ids) await db.get(id)` → `db.getMany(ids)` (`WHERE id IN`, DataLoader).
- **Crossing between languages**
  - Breaks: a hotspot rewritten in a faster language gets slower, because round trips and copies at the boundary eat the gain (VS Code's C++ text buffer).
  - Probe: how often does one operation cross the boundary, and what is copied each time?
  - Bad → good: one native call per line → fix the data structure first, then one native call per batch.

## Shape calls around use cases

Why: latency adds up across calls, and the slowest one sets the pace.

- **Chatty APIs**
  - Breaks: a client needs ten calls to render one screen.
  - Probe: how many calls does one screen or use case need?
  - Bad → good: `GET /order`, `/order/items`, `/order/customer` → `GET /my-drives/:id` with what the screen shows.
- **Request waterfalls**
  - Breaks: child fetches start only after parent fetches finish.
  - Probe: which requests wait on others they don't need?
  - Bad → good: `await a(); await b()` → `await Promise.all([a(), b()])` at the route level, or prefetch.
- **Duplicate fetching**
  - Breaks: three components each fetch the same resource.
  - Probe: how many times is this resource fetched per screen?
  - Bad → good: `useEffect(() => fetch("/me"))` in three places → `useQuery(["me"], fetchMe)`, deduplicated by key.
- **Tail latency**
  - Breaks: one slow call in a fan-out makes the whole request slow.
  - Probe: what's the p99 of the slowest call this request waits on?
  - Bad → good: fan out to 20 services with no deadline → a deadline, hedged requests, or less fan-out.

## Do only the work that changed

Why: work that scales with everything gets slower as the product grows.

- **Missing indexes**
  - Breaks: a frequent query scans the whole table.
  - Probe: does every frequent query filter and sort on indexed columns?
  - Bad → good: `WHERE event_id = ? ORDER BY created_at` with no index → `CREATE INDEX ON proofs (event_id, created_at)`, checked with the query plan.
- **Lock contention**
  - Breaks: requests queue behind one hot row or a long transaction.
  - Probe: what's held while this transaction runs, and for how long?
  - Bad → good: an external call inside the transaction → do the call first, keep the transaction short; one hot counter → sharded counters or a single writer.
- **Wasted renders**
  - Breaks: typing in one field re-renders the whole page.
  - Probe: what re-renders when this state changes?
  - Bad → good: form state at the page root → state in the field that uses it.
- **Unstable references**
  - Breaks: new objects or functions every render break memoization and retrigger effects.
  - Probe: is a new object, array or function passed to a memoized child or effect each render?
  - Bad → good: `<Row style={{ margin: 4 }} />` → a constant defined outside the component, or `useMemo`.
  - Unless: nothing downstream is memoized. Then it costs nothing.
- **Large lists**
  - Breaks: rendering 10,000 rows freezes the page.
  - Probe: how many items can this list hold?
  - Bad → good: `items.map(renderRow)` → a virtualized list, or pagination.
- **Bundle bloat**
  - Breaks: one import makes every page load slower.
  - Probe: what does this import add to the bundle?
  - Bad → good: `import _ from "lodash"` → `import debounce from "lodash/debounce"`; a heavy page in the main bundle → a lazy-loaded route.
