# Coding

## Control flow

- Push ifs up. A function shouldn't check a precondition its caller can check. Take the value, not the maybe-value, and keep the branching in one top function whose helpers run straight through. Control flow is where bugs live, and when it all fits on one screen, dead branches and repeated conditions show.
  ```ts
  function frobnicate(walrus: Walrus) { ... }                  // good
  function frobnicate(walrus: Walrus | undefined) {            // bad
    if (walrus === undefined) return;
    ...
  }
  ```
- Dissolve a one-use union that only carries a decision from producer to consumer. If both sides branch on the same condition, branch once in the caller.
  ```ts
  const e = cond ? { tag: "foo", x } : { tag: "bar", y }; g(e)  // before: the condition three times
  if (cond) foo(x); else bar(y);                                // after
  ```
- Push fors down. Make the batch the base case, with one item a special case of it, and hoist an `if` out of a loop. It saves the repeated check and lets the batch code reorder and amortize setup.
  ```ts
  frobnicateBatch(walruses)                                 // not: for (const w of walruses) frobnicate(w)
  if (cond) { for (const w of ws) w.frobnicate() }          // not: for (const w of ws) { if (cond) ... }
  else      { for (const w of ws) w.transmogrify() }
  ```
- When reusing a function would need a new parameter plus an `if` for the new caller, move the choice to the caller or copy the code. In particular, a public function shouldn't call another public function; both call a private helper instead. Shared code grows options its other callers never set, and the interface degrades after the sharing, not at it.
  ```ts
  export function foo() { helper("a") }
  export function bar() { helper("b") }
  function helper(mode: "a" | "b") { ... }
  // not: export function foo() { bar({ internalOnly: true }) }
  ```
- The exception is a shortcut that just chains public calls. It should call only public ones, which proves it's a real shortcut and not a hidden middle layer.
  ```ts
  export function loadConfig(path: string) { return parseConfig(readText(path)) } // all three public
  ```
- Before writing a tricky loop or recursion, write down its invariant, then make each line keep it. Patching `+1`/`-1` until the failing case passes gives code that is right by accident. Find the bugs by reading against the invariant, before running anything. Thinking in invariants made his binary search work the first time.
  ```ts
  // Invariant: xs[i] < x for i < lo, and x <= xs[i] for i >= hi.
  let lo = 0, hi = xs.length;
  while (lo < hi) {
    const mid = lo + Math.floor((hi - lo) / 2);
    if (xs[mid] < x) lo = mid + 1; else hi = mid;  // `if (x < xs[mid]) hi = mid; else lo = mid` breaks it on duplicates
  }
  ```
- Write comparisons with `<` and `<=` only, in number-line order.
  ```ts
  if (lo <= x && x <= hi)   // not: x >= lo && x <= hi
  if (x < lo || hi < x)     // not: x < lo || x > hi
  ```
- State a condition as the invariant that should hold, not as its negation.
  ```ts
  assert(index < xs.length)   // not: if (index >= xs.length) throw ...
  ```
- In a small search, scan to the end and assert the match is unique, instead of returning at the first hit. It catches duplicates for free.
  ```ts
  let found: Order | undefined;
  for (const o of orders) if (o.id === id) { assert(found === undefined); found = o; }
  ```
- Where several union cases share part of their handling, match them together and switch again inside, with the impossible case marked unreachable. Restructuring the type to group them makes every other use awkward.
  ```ts
  case "a": case "b": common(); if (u.tag === "a") a(); else b(); break;
  case "c": c(); break;
  ```
- Print a separator before every item but the first. No trailing-separator cleanup needed.
  ```ts
  xs.forEach((x, i) => { if (i > 0) out.push(", "); out.push(String(x)); });
  ```
- Write a retry loop as "loop while the action fails", with retries left as an extra exit. The action runs at least once, there's no sleep after the last try, and the real error comes out.
  ```ts
  for (let left = retries; ; left--) {
    try { return await action(); }
    catch (err) { if (!isTransient(err) || left === 0) throw err; }
    await sleep(backoff);
  }
  ```

Sources: [Push Ifs Up And Fors Down](https://matklad.github.io/2023/11/15/push-ifs-up-and-fors-down.html), [Avoid Public Functions Calling Other Public Functions](https://matklad.github.io/2026/10/29/pub-calls-pub.html), [What is an Invariant?](https://matklad.github.io/2023/10/06/what-is-an-invariant.html), [Fantastic Learning Resources](https://matklad.github.io/2023/08/06/fantastic-learning-resources.html), [Comparative Analysis](https://matklad.github.io/2023/09/13/comparative-analysis.html), [Static Allocation, Constant Work](https://matklad.github.io/2026/09/02/static-allocation-constant-work.html), [Partially Matching Zig Enums](https://matklad.github.io/2025/08/08/partially-matching-zig-enums.html), [Printing Lists](https://matklad.github.io/2026/08/14/printing-lists.html), [Retry Loop](https://matklad.github.io/2023/12/21/retry-loop.html), [Retry Loop Retry](https://matklad.github.io/2025/08/23/retry-loop-retry.html)

## Coupling and boundaries

- Before sharing code between two callers, ask: if one caller's needs change, must the other change too? If not, keep two copies. Keep related things together and independent things apart.
  ```ts
  // checkout and admin both format prices. If admin's format can change alone, each keeps its own formatPrice.
  ```
- Export only what another file imports. Whether a name is visible outside its file is the most important fact about it: an unexported name has all its uses in view, an exported one doesn't. Treat an export nothing imports as an error. The same holds one level up: inside a package all uses are known and easy to rewrite, while exports to unknown users are what's hard to change, so make the package's exports explicit and few.
  ```ts
  export function parseConfig(...) {}   // used by main.ts
  function readSection(...) {}          // used only here: no export
  // package.json: "exports": { ".": "./index.js" }
  ```
- Size modules and functions by the ratio of body to interface, not by line count. Split out a piece when it's self-contained, at any size. An hourglass (six parameters, five lines of body) is the smell.
  ```
  replica.ts: 10,000 self-contained lines, fine.   timestampRange.ts: 50 lines, also fine.
  ```
- Keep a function within one screen (about 60 to 70 lines) and lines within about 100 columns, so two versions or a caller and callee fit side by side. When a file won't fit in view, check whether it's several subsystems fighting.
  ```
  70-line function cap, 100-column line cap, no cap on file size
  ```
- Before adding a dependency, check it isn't just glue that repackages a transitive dependency. Cut through to the part that does the work.
  ```
  wrapper-lib -> core-lib: if wrapper-lib only renames core-lib's API, depend on core-lib.
  ```
- Put a few deliberate narrow boundaries in a system. Knowing the boundary should be enough to imagine what's below it.
  ```
  The IDE sees one frozen snapshot with all types computed; the incremental machinery below stays hidden.
  ```
- Enforce an internal boundary mechanically (a type, a package, a process, a lint) or expect it to erode. "Module A doesn't import B" goes unnoticed when broken, and feature requests keep poking holes in it.
  ```
  "the lexer never looks at the parser" held only as long as nothing enforced it; special cases crept in.
  ```
- Build parts that know each other only through tiny interfaces. That one property gives parallelism, incremental updates and error isolation together.
  ```
  Zig tokens never span lines, so each line lexes on its own: in parallel, incrementally, an error stays on its line.
  ```
- Find the thin waist, the few core entities every part shares, and route everything through it. Emacs's buffer of text serves files, shells and version control alike, so every editing command works on all of them.
- Design the hard boundaries, between your code and code you don't own, with care. Make every other seam cheap to change instead.
  ```
  public REST API customers call: version it, review every change
  module between two of your own packages: change both sides in one PR
  ```
- Don't distribute your objects. Build all services as one binary with subcommands, and deploy them apart only when needed. Shared code is then just a call. Start with a skeleton that runs the happy path end to end, plus one end-to-end test.
  ```
  app foo | app bar | app baz   // not three repos sharing a library
  ```
- Give "stuff that doesn't fit" an explicit home (`ext`, `stdext`, `shortcuts`) once the main design is solid, so non-orthogonal helpers don't muddy it.
  ```ts
  // ast/make.ts stays minimal; ast/make/ext.ts holds convenience builders.
  ```
- When unsure of an abstraction's shape, try it with two of the thing instead of one. Going from one machine to two showed that where code is edited and where it runs are separate things.
  ```
  remoteRun(cmd)  ->  remoteRun(machines: Id[], cmd)
  ```
- Resolve symbolic inputs once at the top and pass the result down. Repeated lookups in every command mean a step is missing. Put context arguments first, since a shared prefix lines up better than a shared suffix.
  ```ts
  const instances = await instanceMap();
  if (cli.tag === "destroy") return mainDestroy(instances, cli.boxes);
  ```
- Let quality match the area. Be strict in the core everything depends on. Let isolated peripheral features be "happy path works and is tested", as long as each has its own crash boundary and reads immutable input, so its bugs can't spill into the core.
  ```
  completion crashes -> that request fails, the snapshot it read is untouched, the editor keeps working
  ```

Sources: [Avoid Public Functions Calling Other Public Functions](https://matklad.github.io/2026/10/29/pub-calls-pub.html), [Size Matters](https://matklad.github.io/2025/11/28/size-matters.html), [Notes On Module System](https://matklad.github.io/2021/11/27/notes-on-module-system.html), [Binary Privacy](https://matklad.github.io/2022/05/29/binary-privacy.html), [Almost Rules](https://matklad.github.io/2022/07/10/almost-rules.html), [On Modularity of Lexical Analysis](https://matklad.github.io/2023/08/01/on-modularity-of-lexical-analysis.html), [An Engine for an Editor](https://matklad.github.io/2023/03/08/an-engine-for-an-editor.html), [Kafka versus Nabokov](https://matklad.github.io/2024/03/02/Kafka-vs-Nabokov.html), [Design Pattern: Kitchen Sink](https://matklad.github.io/2021/05/12/design-pattern-dumping-ground.html), [Vibecoding #2](https://matklad.github.io/2026/01/20/vibecoding-2.html), [Learning Software Architecture](https://matklad.github.io/2026/05/12/software-architecture.html)

## Abstraction

- Add an interface or generic only when some code is actually generic over it. If every call site uses one concrete type, write plain functions with specific names. "We can swap it later" is overrated; there's usually one sensible choice.
  ```ts
  range.conv()                        // before: a web of delegating conversion impls
  toProto.range(lineIndex, range)     // after: plain function, more specific name
  ```
- Prefer a direct sequence of calls over a template-method framework when there are few call sites with many customizations. Frameworks hide the flow and leave cliffs where the one custom thing can't be said.
  ```ts
  // one page with its own layout: render(header(), body(), footer()) beats overriding three hooks of a Page base class
  ```
- Don't build an embedded mini-language for something used rarely. Chain plain verbose calls, or, if it's used a lot, build a real external language with tooling.
  ```ts
  b.add("x"); b.add("y");   // not a tagged-template mini-syntax used twice
  ```
- Prefer code generation (text in, text out, files checked in) over macros and runtime metaprogramming. Tools can still rename, jump to and debug generated code. Keep generators hermetic: no IO, nothing from the host machine.
  ```
  gen-ast.ts reads ast.grammar, writes ast.generated.ts (committed); a test fails if it's stale
  ```
- Extend a tree-shaped format at the output layer with pure tree-to-tree functions, not by growing the input syntax or adding renderer plugins.
  ```ts
  render(addToc(parse(src)))   // not an `include` directive or an HTML-renderer hook
  ```
- Don't extract a literal used once into a constant when the literal reads clearer than the name. Extract it when a type or docs attach to it.
  ```ts
  headers.get("Content-Type")   // fine as is
  ```

Sources: [Code Smell: Concrete Abstraction](https://matklad.github.io/2020/08/15/concrete-abstraction.html), [Another Generic Dilemma](https://matklad.github.io/2021/02/24/another-generic-dilemma.html), [Notes on GATs](https://matklad.github.io/2022/06/29/notes-on-gats.html), [Data Oriented Blogging](https://matklad.github.io/2023/11/07/dta-oriented-blogging.html), [For the Love of Macros](https://matklad.github.io/2021/02/14/for-the-love-of-macros.html), [Things Zig comptime Won't Do](https://matklad.github.io/2025/04/19/things-zig-comptime-wont-do.html), [Elements Of a Great Markup Language](https://matklad.github.io/2022/10/28/elements-of-a-great-markup-language.html), [Typed Key Pattern](https://matklad.github.io/2018/05/24/typed-key-pattern.html)

## Inputs

- Keep logic free of IO. The caller reads and writes; the logic takes data and returns data. Pass time and randomness in as arguments. Then the logic tests fast, whole, and deterministically.
  ```ts
  function nextRetry(now: Instant, rng: Rng, history: Attempt[]): Instant   // not Date.now() and Math.random() inside
  ```
- Don't reach the environment through globals. Pass it from `main`, and turn it into a small options value near the edge, with a shortcut constructor for the common case.
  ```ts
  readHistory(fs, HistoryOptions.fromEnvironment(env))   // not process.env.HISTFILE inside readHistory
  ```

Sources: [How to Test](https://matklad.github.io/2021/05/31/how-to-test.html), [On Random Numbers](https://matklad.github.io/2023/01/04/on-random-numbers.html), [Programming Aphorisms](https://matklad.github.io/2026/02/11/programming-aphorisms.html)

## Data and state

- Store each fact once and derive the rest. Two copies of one fact drift apart. A copy frozen at a point in time is a separate fact, so name it as one.
  ```ts
  type Cart = { items: Item[] }          // total = sum(items), computed
  type Cart = { items: Item[]; total }   // bad: total drifts when items change
  ```
- Make a value valid on construction. Use one private constructor that only sets fields and checks invariants, plus named public factories that may fail. Never call methods on a half-built object.
  ```ts
  class Temp {
    private constructor(readonly kelvin: number) { assert(kelvin >= 0); }
    static fromCelsius(c: number) { return new Temp(c + 273.15); }
    static parse(s: string): Temp | Error { ... }
  }
  ```
- Prefer defaults that are immutable and always initialized over zero or null defaults.
  ```ts
  readonly name: string            // set in the factory, not `name: string | null = null` filled in later
  ```
- Put simple contracts ("not null", "positive") in types. For a complex invariant, assert a `validate()` in each method.
  ```ts
  insert(k: K, v: V) { ...; assert(this.validate()); }
  ```
- Make impossible states unrepresentable.
  ```ts
  type NonEmpty<T> = [T, ...T[]]   // not T[] plus a runtime length check
  ```
- Choose fields so the field list alone explains how the structure works.
  ```ts
  class Interner { map: Map<string, Id>; spans: [start, end][]; buf: string }  // the design is visible here
  ```
- Use `children: [T, T]` and an index instead of `left`/`right` fields when the code is symmetric. Then `i ^ 1` is the other side and rotations aren't written twice.
  ```ts
  type Node = { children: [Tree, Tree] }   // rotate(node, dir) uses children[dir] and children[dir ^ 1]
  ```
- Name 0-based internal indexes `*Index` and 1-based user-facing ones `*Number`, so off-by-one mix-ups show at the boundary.
  ```ts
  `${file.path}:${lineIndex + 1}`   // lineNumber = lineIndex + 1
  ```
- Pick one null-ish value per codebase. In TypeScript that's `undefined`, because the language forces it on you anyway.
  ```ts
  path?: string   // not path: string | null
  ```
- For a lifecycle, write one transition function per pair of states and assert the expected state at each.
  ```ts
  function fill(o: Order) { assert(o.state === "open"); o.state = "filled"; }
  ```
- Make a table that must match a union fail to compile when a case is added.
  ```ts
  const label = { open: "Open", filled: "Filled" } satisfies Record<Order["state"], string>;
  ```
- Design a system around a few compact invariants and write them down, like "user paths are never canonicalized", "no allocation after startup", "reads from disk can't fail". They describe every path at once, and guide each later change. Most of a system is glue; the invariants are the part worth learning first.

Sources: [Role Of Algorithms](https://matklad.github.io/2023/08/13/role-of-algorithms.html), [Perils of Constructors](https://matklad.github.io/2019/07/16/perils-of-constructors.html), [Code Smell: Concrete Abstraction](https://matklad.github.io/2020/08/15/concrete-abstraction.html), [From Pratt to Dijkstra](https://matklad.github.io/2020/04/15/from-pratt-to-dijkstra.html), [Fast and Simple Rust Interner](https://matklad.github.io/2020/03/22/fast-simple-rust-interner.html), [Diagnostics Factory](https://matklad.github.io/2026/02/16/diagnostics-factory.html), [Vibecoding #2](https://matklad.github.io/2026/01/20/vibecoding-2.html), [Static Allocation, Constant Work](https://matklad.github.io/2026/09/02/static-allocation-constant-work.html), [Self Modifying Code](https://matklad.github.io/2022/03/26/self-modifying-code.html), [What is an Invariant?](https://matklad.github.io/2023/10/06/what-is-an-invariant.html)

## Bugs versus errors

- Crash on bugs with asserts, and return errors for failures the world causes. A failed index or a broken invariant is a bug and shouldn't be catchable like a missing file. A layer may promote a lower layer's error to a crash, never the other way round.
  ```ts
  assert(i < xs.length)                          // bug: crash
  const f = await open(path)                     // world: may fail, caller handles
  ```
- Don't make a bug-signalling operation return an error people will just propagate. Offer a separate, louder variant where isolating a bug is really needed.
  ```
  lock() returning Result<Guard, Poisoned> made everyone write lock()? for what is a bug in another thread.
  ```
- Keep asserts on in production by default; turning one off should be the deliberate, longer spelling.
  ```
  assert!(x)  always on;   debug_assert!(x)  the opt-out
  ```
- Assert postconditions with `finally`, so every exit path checks them.
  ```ts
  assert(!freeSet.opened);
  try { openFreeSet(); } finally { assert(freeSet.opened); }
  ```
- Decide up front whether the system embraces failure or defeats it. An IDE contains a crash per feature and stays up; a database is rigorous, deterministic and has fixed limits. That choice sets the review bar, release pace and testing.
  ```
  IDE: feature PR bar is "happy path works and tested".   database: fixed limits, simulation tests, every edge reviewed.
  ```
- In request-response programs, contain a bug to its request: catch it at the request boundary, report it, keep serving.
  ```ts
  try { respond(await handle(req)); } catch (e) { report(e); respond(internalError()); }
  ```
- Never silence a checker (a cast, an `any`, a suppress comment) before knowing why it fired. A "safe" marker added to dodge a compiler bug later hid a real violation and caused a heisenbug.
  ```ts
  const x = y as unknown as Foo;   // first find out why `y as Foo` didn't type-check
  ```
- Reserve escape hatches (`unsafe`, `as any`, `@ts-expect-error`) so each one stays rare enough to review.
  ```ts
  // @ts-expect-error: lib types miss `signal`; fixed upstream in 2.3
  ```

Sources: [The Second Great Error Model Convergence](https://matklad.github.io/2025/12/29/second-error-model-convergence.html), [Notes On Lock Poisoning](https://matklad.github.io/2020/12/12/notes-on-lock-poisoning.html), [Why is Rust the Most Loved Programming Language?](https://matklad.github.io/2020/02/14/why-rust-is-loved.html), [Zig defer Patterns](https://matklad.github.io/2024/03/21/defer-patterns.html), [Zig And Rust](https://matklad.github.io/2023/03/26/zig-and-rust.html), [Exceptions vs Structured Concurrency](https://matklad.github.io/2018/07/24/exceptions-in-structured-concurrency.html), [Unsafe as a Human-Assisted Type System](https://matklad.github.io/2019/07/25/unsafe-as-a-type-system.html)

## Error values

- Throw one plain error with a message by default. Add an error kind only when a caller branches on it, and never make callers parse messages. Reporting (show a person) and handling (branch in code) are separate needs: a handler needs only a closed list of recovery paths, a reporter needs text.
  ```ts
  throw new Error(`config ${path}: missing "port"`)       // default
  if (err.kind === "Transient") retry(); else throw err;  // a kind exists because this branch exists
  ```
- When some callers want to show a failure and others only branch on it, pass an optional diagnostics sink instead of baking the text into the error.
  ```ts
  function parse(src: string, diag?: Diagnostics): Ast   // throws ParseFailed; details go to diag if given
  ```
- Report problems through a set of constructor functions, not one big union of payloads. Producers pass what they have, conversion to user text lives in one place, the sink can be swapped for an in-memory one in tests, and one grep finds every site.
  ```ts
  errors.addLongLine(file, lineIndex); throw new TidyError();   // grep 'errors.add'
  ```
- Mark fallible calls at the call site, and handle one specific error at one call, not anything thrown from a block.
  ```ts
  let widget: Widget;
  try { widget = await makeWidget(); }
  catch (e) { if (!isNotFound(e)) throw e; widget = defaultWidget(); }
  ```
- Enumerate errors exhaustively at low levels, and use one opaque error at high levels where "can fail" is the only bit that matters. Avoid mid-sized lists that every caller must update when a case is added.
  ```ts
  function readFrame(): Frame | "eof" | "bad-checksum"   // low level: every case
  async function handleRequest(): Promise<Response>        // high level: throws Error
  ```
- Don't wrap a dependency's errors in your own error type. Take the dependency's result as an argument, so the caller does the failing step.
  ```ts
  function parseConfig(text: string): Config // not: loadConfig(path), which needs a ConfigError.Io case
  ```
- Log the error where it starts when only that place has the context for a useful message, instead of threading context up through error values.
  ```ts
  log.error(`bad header in ${path} at byte ${offset}`); throw new ParseError();
  ```
- Add context per block, not per call: record it once in a handler around the block, so the calls inside stay unchanged.
  ```ts
  try { const fd = await open(path); ... } catch (e) { log.error({ path }); throw e; }
  ```
- When "nothing left" and "wrong thing" are handled the same way, return a sentinel value instead of an optional.
  ```ts
  peek(): Token   // returns { kind: "eof" } at the end, never undefined
  ```
- Define log levels by what they do: error pages someone now, warn pages if frequent, info is read when someone looks, debug is for developers.
  ```ts
  log.warn("retrying upload")   // fine to page on if it happens 100 times a minute, not once
  ```

Sources: [Error Codes for Control Flow](https://matklad.github.io/2025/11/06/error-codes-for-control-flow.html), [Study of std::io::Error](https://matklad.github.io/2020/10/15/study-of-std-io-error.html), [Diagnostics Factory](https://matklad.github.io/2026/02/16/diagnostics-factory.html), [The Second Great Error Model Convergence](https://matklad.github.io/2025/12/29/second-error-model-convergence.html), [Zig defer Patterns](https://matklad.github.io/2024/03/21/defer-patterns.html), [Minimal Viable Zig Error Contexts](https://matklad.github.io/2026/05/03/zig-error-context.html), [Resilient LL Parsing Tutorial](https://matklad.github.io/2023/05/21/resilient-ll-parsing-tutorial.html), [SemVer Is Not About You](https://matklad.github.io/2024/11/23/semver-is-not-about-you.html)

## Failing midway

- Do every fallible step before changing state, then mutate in a path that can't fail. Interleaving the two leaves half-updated objects, and hand-written rollback gets it wrong.
  ```ts
  const data = await fetchAll(ids);   // may throw; nothing changed yet
  // no errors after this line
  for (const d of data) cache.set(d.id, d);
  ```
- Say which guarantee a mutating operation gives on error: nothing changed, changed but valid, or broken. Aim for one of the first two.
  ```ts
  /** On error the atlas is unchanged. */
  async grow(size: number) { ... }
  ```
- When cleanup restores old state on error, check no earlier cleanup frees or resets what was restored. Ghostty put the old buffer back on error while a deferred free still released it.
  ```
  data = alloc(new); defer free(old); errdefer { free(data); data = old }   // on error, data points at freed memory
  ```
- Put cleanup in `finally` or a scope guard, so it runs the same on success, error and cancel. Cleanup that only runs at the end of the happy path is skipped when something throws, and bugs on rare paths go unnoticed because nothing exercises them.
  ```ts
  const conn = await pool.acquire();
  try { return await work(conn); } finally { pool.release(conn); }
  ```

Sources: [Reserve First](https://matklad.github.io/2025/08/16/reserve-first.html), [Zig defer Patterns](https://matklad.github.io/2024/03/21/defer-patterns.html), [Join Your Threads](https://matklad.github.io/2019/08/23/join-your-threads.html)

## Limits

- Put a limit on everything that waits or grows: calls, retries, queues, caches. Check limits at the system's edge, so the rest can rely on them and resource use is known in advance.
  ```ts
  if (orders.length > ORDERS_MAX) return reject("too many orders");   // not a bare number that grows forever
  ```
- Bound every "infinite" loop and crash when the bound is hit. There's almost always a known bound, and a crash with a stack trace is easier to debug than a hang. For a loop that must make progress, use fuel: refill it on progress, crash when it runs out.
  ```ts
  for (let i = 0; ; i++) { assert(i < SAFETY_BOUND, "loop safety counter exceeded"); ... }
  advance() { this.fuel = 256; this.pos++ }
  peek()    { assert(this.fuel-- > 0, "parser is stuck"); return this.tokens[this.pos] }
  ```
- To make user code safe to run, count steps and stop at a limit, instead of banning loops. A program that never halts and one that needs a billion steps are the same in practice.
  ```ts
  if (++steps > STEP_LIMIT) throw new Error("step limit exceeded");
  ```

Sources: [Zig's Lovely Syntax](https://matklad.github.io/2025/08/09/zigs-lovely-syntax.html), [Zig And Rust](https://matklad.github.io/2023/03/26/zig-and-rust.html), [Primitive Recursive Functions For A Working Programmer](https://matklad.github.io/2024/08/01/primitive-recursive-functions.html), [Retry Loop Retry](https://matklad.github.io/2025/08/23/retry-loop-retry.html), [Resilient LL Parsing Tutorial](https://matklad.github.io/2023/05/21/resilient-ll-parsing-tutorial.html)

## Changing code

- To change code, copy it, change the copy, switch the callers, then delete the original. It scales down to one switch statement, and the original stays in view to port pieces from.
  ```
  renderV2() beside render(); move callers one by one; delete render()
  ```
- Refactor from "shameless green": first spell out every case explicitly and get it passing, then merge duplicated cases in small steps with the tests green.
  ```
  Pratt loop with prefix, infix and postfix cases spelled out -> merge postfix into infix -> merge prefix -> smaller loop
  ```
- Start a stateful tool with a solid model of how its state changes over time, then add features. Features rushed onto a weak data model force a U-turn years later.
  ```
  language server: first decide how edits, snapshots and cancellation work, then add completion
  ```

Sources: [Inverse Triangle Inequality](https://matklad.github.io/2025/07/07/inverse-triangle-inequality.html), [From Pratt to Dijkstra](https://matklad.github.io/2020/04/15/from-pratt-to-dijkstra.html), [Zig Language Server And Cancellation](https://matklad.github.io/2023/05/06/zig-language-server-and-cancellation.html)
