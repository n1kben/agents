# Correctness

Ask: can this hold a value the domain doesn't allow, or miss a case?

## Make wrong states impossible

Why: fewer possible states make simpler code, and a bad value that can't be built can't travel.

- **Shotgun parsing**
  - Breaks: unchecked input travels deep and fails far from its cause; the same check is done twice, differently.
  - Probe: after this point, can a value still be invalid?
  - Bad → good: `if (isEmail(raw)) send(raw)` → `send(parseEmail(raw))`, where `send` only takes `Email`.
- **Illegal states**
  - Breaks: `isLoading && isError` both true; `status: "paid"` with `paidAt: null`.
  - Probe: which combinations of these fields can't happen in the domain but can in the type?
  - Bad → good: `{ isLoading, error?, data? }` → `Loading | Failed(error) | Done(data)`.
  - Unless: it's stored data, where old rows can't follow new rules (see Breaking schema changes in [evolvability.md](evolvability.md)); or the code is small and local.
- **Null references**
  - Breaks: `null` reaches code that assumed a value; `Maybe` says something is missing but not why.
  - Probe: when this is absent, does the caller learn why?
  - Bad → good: `first(list): T | null` → `first(list): Result<T, ListWasEmpty>`, or take a `NonEmpty<T>`.
- **Boolean blindness**
  - Breaks: `use` still accepts `x` that was never checked; two flags combine into a state that can't happen.
  - Probe: does this boolean throw away evidence the caller needs?
  - Bad → good: `isValid(x): boolean` → `parse(x): Valid | Error`; `done: boolean` → `done_at: timestamp`.
- **Primitive obsession**
  - Breaks: `getOrder(userId)` compiles; milliseconds passed as seconds; `"active"` vs `"ACTIVE "`.
  - Probe: could two arguments of the same primitive type be swapped without a compile error?
  - Bad → good: `getOrder(id: string)` → `getOrder(id: OrderId)`; `status: string` → `status: Status`.
- **Entity-attribute-value**
  - Breaks: the client has to know which keys exist and which are required.
  - Probe: does using this mean knowing the possible keys?
  - Bad → good: `proofs: [{ kind, url }]` → `signedContract: Photo | null`.
  - Unless: it's storage, where a generic table with a `kind` column lets new cases in without a migration.
- **Unsafe defaults**
  - Breaks: a missing field silently becomes `0`, `""` or `false`.
  - Probe: what happens if this field is never set?
  - Bad → good: `price ?? 0` → `price` required, or absence handled explicitly.

## Handle every case

Why: a case nobody wrote is a case nobody tested.

- **Non-exhaustive matching**
  - Breaks: a new enum variant is silently ignored.
  - Probe: if a variant is added, will the compiler point here?
  - Bad → good: `switch (s) { …; default: }` → exhaustive `match` with no default on domain enums.
- **Off-by-one and edge cases**
  - Breaks: off-by-one; empty list; exactly at the limit.
  - Probe: what happens with zero, one, many, and exactly the maximum?
  - Bad → good: `for (i = 0; i <= n; i++)` → `items.map(…)`; closed ranges → half-open `[start, end)`.
- **Combinatorial explosion**
  - Breaks: five feature flags make 32 code paths, most never run.
  - Probe: which combinations of flags have never run together?
  - Bad → good: permanent flags → few flags, removed when rollout ends.
- **Features safe alone, unsafe together**
  - Breaks: two sound unsafe libraries are unsound together (Rayon plus setjmp/longjmp).
  - Probe: was this guarantee checked alone, or next to everything already there?
  - Bad → good: unsafe code that does what safe code can't → unsafe code that only does what safe code could (observational equivalence).
- **Rarely executed paths**
  - Breaks: error handlers, fallbacks and recovery paths rot because they almost never run.
  - Probe: when did this branch last run in production?
  - Bad → good: `if (cacheMiss) recompute()` → always recompute when cheap (Carmack); recovery that runs on every start (crash-only).

## Handle failures, crash on bugs

Why: problems show up where they happen, not later somewhere else.

- **Unhandled failure**
  - Breaks: an exception nobody knew could be thrown escapes.
  - Probe: which failures can this call produce, and does the signature say so?
  - Bad → good: `fetchUser(id): User` that throws → `fetchUser(id): Result<User, NotFound | Timeout>`.
  - Unless: it should never happen. Then crash right away instead of returning an error.

## Make interfaces hard to misuse

Why: misuse becomes a compile error instead of a bug report.

- **Temporal coupling**
  - Breaks: `conn.query()` before `conn.connect()`.
  - Probe: does anything say "you must call X first"?
  - Bad → good: `conn.connect(); conn.query()` → `Connection.open(url).query()`; `ship(order)` → `ship(order: PaidOrder)`.
- **Partially constructed objects**
  - Breaks: an object exists but `init()` was never called.
  - Probe: can this be observed before it's valid?
  - Bad → good: `new Thing(); thing.init()` → `Thing.create(): Result<Thing, E>`.
- **Flag arguments**
  - Breaks: the call site doesn't say what it does, and branches pile up inside.
  - Probe: does a boolean or enum parameter pick between behaviours?
  - Bad → good: `render(true)` → `renderForPrint()`; `POST /items?draft=true` → `POST /drafts`.
- **Buried branching**
  - Breaks: the caller can't see what kind of thing it has, so it branches on it in many places.
  - Probe: is the variant visible at the top level?
  - Bad → good: `delivery.tradeIns[0].pickup` → `{ deliveries: [...], pickups: [...] }`.
- **Command-query mixing**
  - Breaks: reading a value changes state.
  - Probe: does this both return something and mutate?
  - Bad → good: `pop()` used to look → `peek()` and `remove()`.

## Keep one source of truth

Why: copies drift, and every change happens in one known place.

- **Derived state drift**
  - Breaks: stored `total` disagrees with `items`; `filteredItems` goes stale when `items` changes.
  - Probe: is anything stored that could be computed?
  - Bad → good: `setFiltered(items.filter(f))` in state → `const filtered = items.filter(f)` during render.
  - Unless: it's clearly a cache or a snapshot.
- **Effects used to sync state**
  - Breaks: renders twice and can loop.
  - Probe: does an effect only set state from other state?
  - Bad → good: `useEffect(() => setB(f(a)), [a])` → `const b = f(a)`.
- **Server state copied into client state**
  - Breaks: a global store's copy of server data drifts.
  - Probe: is server data duplicated into a client store?
  - Bad → good: `store.users = await fetchUsers()` → `useQuery(["users"], fetchUsers)`.
- **Two owners**
  - Breaks: two siblings each hold a copy of shared state and disagree.
  - Probe: do two components hold state that should be the same?
  - Bad → good: state in both siblings → state in the parent, values passed down.
- **UI vs URL state**
  - Breaks: refresh or a shared link loses filters, tabs or pagination.
  - Probe: does the URL reproduce what's on screen?
  - Bad → good: `useState(tab)` → `?tab=` in the URL.
- **Aliasing**
  - Breaks: someone else holding a reference mutates your object.
  - Probe: who else can change this?
  - Bad → good: `return this.items` → `return [...this.items]`, or immutable values.
- **Scattered state changes**
  - Breaks: nobody knows who changed what.
  - Probe: how many places can change this state?
  - Bad → good: `state.x = …` in ten functions → one `update(state, msg)` (Elm, reducers).
- **Reentrancy**
  - Breaks: a callback modifies state while it's half-updated.
  - Probe: can anything call back in during an update?
  - Bad → good: `this.a = …; onChange(); this.b = …` → finish the update, then queue the event.

## Get identity right

Why: lookups, dedup and rendering all rely on it.

- **Reference vs value equality**
  - Breaks: two equal objects compare as different; dedup fails.
  - Probe: is equality here by reference or by content, and is that intended?
  - Bad → good: `a === b` on value objects → `a.equals(b)`, or structural equality.
- **Mutable hash keys**
  - Breaks: a key mutated after insertion can't be found.
  - Probe: can a key change after it's used?
  - Bad → good: a mutable object as key → an immutable ID.
- **Unstable keys**
  - Breaks: input state and animations scramble on reorder or delete.
  - Probe: does this key survive insert, delete and reorder?
  - Bad → good: `key={index}` → `key={item.id}`.

## Represent values exactly

Why: rounding, overflow and time zones fail silently, far from where they started.

- **Lost precision and overflow**
  - Breaks: `0.1 + 0.2`; int64 IDs lose precision above 2^53 in JavaScript.
  - Probe: does every hop (DB, JSON, JS) represent the largest value exactly?
  - Bad → good: `price: 9.99` → `priceOre: 999`; `id: 9007199254740993` → `id: "9007199254740993"`.
- **Rounding loss**
  - Breaks: splitting 100 kr three ways loses 1 öre.
  - Probe: do the parts always sum to the whole?
  - Bad → good: `total / 3` three times → `allocate(total, 3)` that hands out the remainder.
- **Calendar and time zone bugs**
  - Breaks: DST gaps; "add one month" on Jan 31; a UTC date shown as the previous day west of UTC.
  - Probe: is this an instant or a calendar date, and in whose zone?
  - Bad → good: `birthday: Date` → `birthday: LocalDate`; local times internally → UTC instants, formatted in the user's zone at the edge.
- **Encoding bugs**
  - Breaks: emoji split in half; normalization mismatches.
  - Probe: what happens with emoji, combining characters or non-UTF-8 input?
  - Bad → good: `s.slice(0, 10)` → slice by grapheme; compare raw strings → normalize at the edge.
