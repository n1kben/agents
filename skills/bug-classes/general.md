# Bug classes: general

Bug classes that apply to any code, UI or API. Use together with [ui.md](ui.md) or [api.md](api.md).

Each entry gives:

- **Breaks:** how it fails, with a concrete example
- **Probe:** a question to ask of the code under review
- **Fix:** the structural fix that removes the class, not just one instance

---

## 1. Invalid state (domain modeling)

- **Input validation**
  - Breaks: unchecked input travels deep and fails far from its cause; the same check is done twice, differently.
  - Probe: after this point, can a value still be invalid? Is anything re-checked downstream?
  - Fix: parse, don't validate. `parseEmail(raw): Result<Email, …>`, then `send(email: Email)`.
- **Illegal states**
  - Breaks: `isLoading && isError` both true; `status: "paid"` with `paidAt: null`.
  - Probe: which combinations of these fields are impossible in the domain but allowed by the type?
  - Fix: make illegal states unrepresentable in types, where loosening later breaks no one. Not in stored data: old rows can't follow new rules (see Schema evolution in [api.md](api.md)). `type State = Loading | Failed(error) | Done(data)`.
- **Nullability and absence**
  - Breaks: `null` reaches code that assumed a value; `Maybe` says something is missing but not why.
  - Probe: what happens when this is absent or empty? Does the caller learn why?
  - Fix: `Result` with a reason (Roc: `List.first : List a -> Result a [ListWasEmpty]`); `NonEmpty<T>` where empty is impossible.
- **Boolean blindness**
  - Breaks: `if (isValid(x)) use(x)`; `use` still accepts unvalidated `x`.
  - Probe: does this boolean throw away the evidence the caller needs?
  - Fix: return the proof: `parse(x): Valid | Error`.
- **Type confusion** (IDs, units, primitive obsession)
  - Breaks: `getOrder(userId)`; milliseconds passed as seconds; `"active"` vs `"ACTIVE "`.
  - Probe: could two arguments of the same primitive type be swapped without a compile error?
  - Fix: value objects and branded types (`OrderId`, `Money`, `Duration`); enums instead of strings.
- **Precision and overflow**
  - Breaks: `0.1 + 0.2`; float money; int64 IDs in JSON lose precision above 2^53 in JavaScript; integer overflow.
  - Probe: what is the largest value, and does every hop (DB, JSON, JS) represent it exactly?
  - Fix: integer minor units or decimals for money; IDs as strings over JSON; checked arithmetic.
- **Rounding and allocation**
  - Breaks: splitting 100 kr three ways loses 1 öre.
  - Probe: do the parts always sum to the whole?
  - Fix: an allocation function that distributes the remainder (Fowler's Money pattern).
- **Date and time**
  - Breaks: DST gaps, leap years, "add one month" on Jan 31, comparing local times across zones.
  - Probe: is this an instant or a calendar date? Whose time zone?
  - Fix: separate types for instants and local dates (the java.time model); UTC instants internally, local time only at the edges.
- **Text and encoding**
  - Breaks: string length vs characters, emoji split in half, Unicode normalization mismatches.
  - Probe: what happens with emoji, combining characters, or non-UTF-8 input?
  - Fix: normalize at the edge; operate on grapheme clusters where users see characters.
- **Unsafe defaults**
  - Breaks: a missing field silently becomes `0`, `""` or `false` and the program continues wrongly.
  - Probe: what happens if this field is never set?
  - Fix: required fields over silent defaults; secure-by-default settings.

## 2. API misuse (protocol violations)

- **Temporal coupling**
  - Breaks: `conn.query()` before `conn.connect()`; `save()` before `validate()`.
  - Probe: does anything say "you must call X first"?
  - Fix: typestate. `Connection.open(url)` returns a connected object; `ship(order: PaidOrder)`.
- **Partially constructed objects**
  - Breaks: an object exists but `init()` was never called.
  - Probe: can this object be observed before it is valid?
  - Fix: valid-by-construction constructors or factories returning `Result`.
- **Flag arguments**
  - Breaks: `render(true)`; the call site doesn't say what it does, and branches pile up inside.
  - Probe: does a boolean (or enum) parameter select between different behaviours?
  - Fix: split into explicit functions (`renderForPrint()`); branch at the caller.
- **Command-query mixing**
  - Breaks: reading a value changes state (`pop()` used just to look).
  - Probe: does this function both return something and mutate?
  - Fix: Command-Query Separation (`peek()` + `remove()`).

## 3. Incomplete case analysis

- **Non-exhaustive matching**
  - Breaks: a new enum variant is silently ignored.
  - Probe: if a new variant is added, will the compiler point to this code?
  - Fix: sum types plus exhaustive `match`; no `_ =>` / `default:` on domain enums.
- **Boundary conditions**
  - Breaks: off-by-one; empty list; exactly at the limit.
  - Probe: what happens with zero, one, many, and exactly the maximum?
  - Fix: half-open ranges `[start, end)`; `map`/`filter` instead of indices; zero-one-infinity rule.
- **Combinatorial explosion**
  - Breaks: five feature flags make 32 code paths, most never tested.
  - Probe: which combinations of flags or options have never run together?
  - Fix: fewer, short-lived flags; remove flags when rollout completes.
- **Features safe alone, unsafe together**
  - Breaks: two sound unsafe libraries are unsound together (Rayon plus setjmp/longjmp); Ada features that are each type-safe combine into a hole.
  - Probe: was this guarantee checked alone, or next to everything else that's already there?
  - Fix: unsafe code may only do what safe code could, in principle, also do (observational equivalence).
- **Rarely executed paths**
  - Breaks: error handlers, fallbacks, cache-miss and recovery paths rot because they almost never run.
  - Probe: how often does this branch run in production? When did it last run?
  - Fix: make the rare path the common path: do the work unconditionally (Carmack); crash-only design (recovery runs on every start).
- **Unhandled failure**
  - Breaks: an exception nobody knew could be thrown escapes.
  - Probe: which failures can this call produce, and does the signature say so?
  - Fix: errors as values (`Result<T, E>`), railway-oriented programming.

## 4. Identity and equality

- **Reference vs value equality**
  - Breaks: two equal objects compare as different; dedup fails.
  - Probe: is equality here by reference or by content, and is that intended?
  - Fix: value semantics, structural equality for value objects.
- **Mutable hash keys**
  - Breaks: an object mutated after insertion into a map can't be found.
  - Probe: can a key change after it is used?
  - Fix: immutable keys only.

## 5. State and consistency

- **Derived state drift**
  - Breaks: stored `total` disagrees with `items`.
  - Probe: is anything stored that could be computed from something else?
  - Fix: derive, don't store; one source of truth.
- **Aliasing (shared mutable state)**
  - Breaks: someone else holding a reference mutates your object.
  - Probe: who else holds a reference to this, and can they change it?
  - Fix: immutability; values not places (Hickey); single owner; Encapsulate Collection (return copies or read-only views).
- **Scattered state changes**
  - Breaks: many functions mutate the same state; nobody knows who changed what.
  - Probe: how many places can change this state?
  - Fix: state changes live in one place (Elm `update`, reducers, event sourcing); everything else returns values or commands.

## 6. Time, order and determinism

- **Nondeterminism**
  - Breaks: flaky tests; works on my machine.
  - Probe: does this read the clock, randomness or environment directly?
  - Fix: hidden inputs become parameters (injected clock, RNG, env); deterministic simulation testing.
- **Ran twice**
  - Breaks: a retry, double click or replayed message repeats a side effect.
  - Probe: what happens if this runs twice?
  - Fix: idempotency (`setStatus(paid)` not `toggle()`; idempotency keys).
- **Reentrancy**
  - Breaks: a callback modifies state while it is half-updated.
  - Probe: can anything call back into this object during an update?
  - Fix: queue events; don't call out while state is mid-change.
- **Orphaned tasks**
  - Breaks: fire-and-forget work outlives its caller, fails silently, or leaks.
  - Probe: who awaits this task, and what cancels it?
  - Fix: structured concurrency (Trio nurseries, Kotlin coroutine scopes, `AbortController` scopes).

## 7. Resources

- **Leaks and use-after-close**
  - Breaks: unclosed handles, unremoved listeners, using a closed connection.
  - Probe: where is this released, and is the release tied to the acquisition by structure?
  - Fix: RAII, `using`/`defer`, `withResource(fn)`, APIs that return their own cleanup.
- **Unbounded growth**
  - Breaks: unbounded caches, queues, retries or loops eventually exhaust memory.
  - Probe: what is the upper bound on this?
  - Fix: put a limit on everything (TigerStyle).
- **Process leaks and PID reuse**
  - Breaks: ignored exit codes; zombies; deadlock on full pipes; grandchildren that survive a kill; a reused PID, so `kill(pid)` hits a stranger.
  - Probe: who reaps this child, drains its pipes, and kills its descendants?
  - Fix: a process library that does all three (duct); pidfd over raw PIDs; a supervisor that owns the whole tree.

## 8. Observability

- **Silent failure**
  - Breaks: empty `catch`; errors logged and ignored.
  - Probe: if this fails, who finds out, and when?
  - Fix: fail fast (Jim Shore); errors as values; no swallowed exceptions.
- **Error masking**
  - Breaks: `?? 0`, `|| []` hide a missing value as a plausible one.
  - Probe: does this default hide a bug?
  - Fix: explicit absence with a reason.
- **Invariant violation**
  - Breaks: corrupt state continues quietly and is discovered far away.
  - Probe: which invariants must hold here, and are they asserted?
  - Fix: assertions on invariants, in production too (TigerStyle).

## 9. Security (general)

- **Sensitive data exposure**
  - Breaks: secrets and PII in logs or error messages.
  - Probe: what does `toString`/serialization of this object print?
  - Fix: `Secret<T>` that redacts by default; data minimization.
- **Injection** (data treated as code)
  - Probe: can a plain string reach a query, HTML sink, shell or `eval`?
  - Fix: safe-by-construction types; plain strings can't reach dangerous sinks.
- **Supply chain**
  - Fix: lockfiles, pinned dependencies, SBOM.

## 10. Performance

- **Algorithmic complexity**
  - Breaks: `find` inside `map` is accidentally quadratic.
  - Probe: is there a search inside a loop?
  - Fix: build an index (map/set) first.
- **I/O inside loops**
  - Probe: is there a call, query or fetch inside a loop?
  - Fix: batch; push ifs up, fors down (matklad).
- **Crossing between languages**
  - Breaks: a hotspot rewritten in a faster language gets slower, because round trips and copies at the boundary eat the gain (VS Code's C++ text buffer).
  - Probe: how often does one operation cross the boundary, and what is copied each time?
  - Fix: fix the data structure first; if you must cross, batch per call.

## 11. Evolution

- **Hyrum's Law**
  - Breaks: someone depends on your sort order, timing or error text.
  - Fix: keep the observable surface small.
- **Dependency upgrades**
  - Fix: semver, lockfiles, upgrade small and often.

## 12. Maintainability

- **Coupling**
  - Probe: if this changes, what else must change?
  - Fix: reduce connascence (position → names, meaning → enums, keep strong connascence local); deep modules (Ousterhout).
- **Midlayers and frameworks**
  - Breaks: a midlayer forces every caller through the same steps, and the first odd caller can't fit; a host whose plugins reach into its internals can no longer change.
  - Probe: does your code call theirs, or theirs call yours?
  - Fix: helper libraries callers opt into, not a midlayer; give plugins a small declared surface.
- **Shotgun surgery / divergent change**
  - Breaks: adding one payment method touches eight files; or one file changes for eight reasons.
  - Fix: gather each concept in one place.
- **Feature envy and data clumps**
  - Breaks: a method mostly uses another object's fields; `start, end, timezone` always travel together.
  - Fix: move the method; introduce a type (`DateRange`).
- **Unclear intent**
  - Fix: flag arguments → explicit functions; comment → function named after the comment.
- **Wrong abstraction**
  - Breaks: one function with flags serving many callers.
  - Fix: duplication over the wrong abstraction (Metz); rule of three.
- **Temporal decomposition**
  - Breaks: code split by order of steps, so each piece shares the same knowledge.
  - Fix: split along knowledge: Split Phase only when each phase owns a secret.
- **Decisions, state and effects in leaves**
  - Fix: move them up (functional core, imperative shell; impureim sandwich); values flow down; push mechanism down.
- **Over-wide inputs**
  - Breaks: `sendInvoice(ctx)` when only `email` and `name` are used.
  - Fix: take what you need.

## 13. Testability

- **Hidden dependencies**
  - Fix: inject clock, IO and randomness; let the consumer define a small interface, so a fake needs two methods, not forty.
- **Flaky tests**
  - Fix: determinism; no shared state between tests.
- **Tests that wipe the DB**
  - Breaks: truncating between tests is slow, hides bugs that need existing data, and blocks running tests in parallel.
  - Probe: does any test assert on totals (`count == 1`) or need an empty table?
  - Fix: each test creates its own data with unique IDs and checks only that.

---

## Sources

- Martin Fowler: *Refactoring* (2nd ed.) and the bliki (Flag Argument, Split Phase, Parallel Change, Command-Query Separation)
- John Ousterhout: *A Philosophy of Software Design*
- Alexis King: "Parse, don't validate"
- Yaron Minsky: "Make illegal states unrepresentable"
- Robert Harper: "Boolean blindness"
- matklad: "Push ifs up and fors down"
- Gary Bernhardt: "Functional Core, Imperative Shell"
- Mark Seemann: "Impureim sandwich"
- Rich Hickey: "The Value of Values"
- Scott Wlaschin: Railway Oriented Programming
- Kris Jenkins: "What Is Functional Programming?"
- Miško Hevery: "Singletons are Pathological Liars"
- John Carmack: "On Inlined Code", "Functional Programming in C++"
- George Candea and Armando Fox: "Crash-Only Software"
- Sandi Metz: "The Wrong Abstraction"
- Meilir Page-Jones and Jim Weirich: connascence
- Jim Shore: "Fail Fast"
- TigerBeetle: TigerStyle
- Edsger Dijkstra: "Why numbering should start at zero"
- Sean Goedecke: "Your code should be more flexible than your domain model" (https://www.seangoedecke.com/invalid-states/)
- Florian Weimer: "A Hole in Ada Type Safety" (https://www.enyo.de/fw/notes/ada-type-safety.html)
- Niko Matsakis: "Observational equivalence and unsafe code" (https://smallcultfollowing.com/babysteps/blog/2016/10/02/observational-equivalence-and-unsafe-code/)
- Jack O'Connor: duct gotchas (https://github.com/oconnor663/duct.py/blob/0764961a8c799873a9375d4100ae9ddbee624594/gotchas.md)
- Spencer Baugh: "The Unix process API is unreliable and unsafe" (https://catern.com/process.html)
- VS Code: "Text Buffer Reimplementation" (https://code.visualstudio.com/blogs/2018/03/23/text-buffer-reimplementation)
- Evan Martin: "Interfaces belong with users" (https://neugierig.org/software/blog/2019/11/interface-pattern.html)
- Neil Brown: "Linux kernel design patterns: the midlayer mistake" (https://lwn.net/Articles/336262/)
- Ted Kaminski: "The one ring problem: abstraction and power" (https://www.tedinski.com/2018/01/30/the-one-ring-problem-abstraction-and-power.html)
- Cal Paterson: "Against database teardown" (https://calpaterson.com/against-database-teardown.html)
