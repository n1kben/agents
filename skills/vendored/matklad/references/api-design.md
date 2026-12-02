# API design

## Shape

- When a function collects optional parameters, replace them with one named options object, let callers set every field, and add a shortcut for the common case. Pass resources (IO, allocator) positionally under fixed names, and settings that change behavior by name.
  ```ts
  readHistory(fs, { path, maxEntries: 100 })
  readHistory(fs, HistoryOptions.fromEnv(env))
  ```
- To add an optional dependency to a constructor, add a `withX` method that returns the object, not another constructor parameter. A new test-only dependency then touches one call site instead of seven.
  ```ts
  new Shape(geometry).withPosition(p).withMaterial(m)
  ```
- When a type does need a separate builder, start it from the type, so it shows up in the type's docs.
  ```ts
  Request.builder().url(u).build() // not: new RequestBuilder()
  ```
- Keep the implementation out of the interface. An interface has two sides, its users and its implementors, and they want different shapes. Don't force both through the same construct; then either side can change without the other noticing. For diagnostics, give producers a set of functions and let the sink choose how to store and render, instead of one big union both sides must agree on.
  ```ts
  diag.addBanned(file, offset)   // producer passes what it already has
  // not: diags.push({ kind: "banned", file, offset, message: render(...) })
  ```
- Pass a dependency or setting to the call that needs it, not into the object. Give each function only what it uses, not one global config or context, and give each feature its own config at the call instead of storing one global config in the state. Then its dependencies are visible, tests need no fake app, an unrelated config change can't break it, and the same function can run with different settings.
  ```ts
  function sendInvoice(ctx: AppContext, order: Order)                    // reads ctx.mailer, ctx.config.currency
  function sendInvoice(mailer: Mailer, currency: Currency, order: Order) // says what it needs
  getCompletions(analysis, completionConfig, file, offset)               // per-feature config, not analysis.config
  ```
- Keep specific names over one vague name that a shared interface forces.
  ```ts
  heap.popMax()   // not: heap.pop(), which readers guess is min
  ```
- Name construction by purpose, not by argument shape.
  ```ts
  Celsius.fromKelvin(x)  // not: new Celsius(x, true)
  ```
- Make all fields of a type public or none. Data, where any combination of fields is valid, is all public. A type whose fields must agree hides all of them behind methods, and exposes the few readable ones as getters.
  ```ts
  type Directories = { extensions: string[]; include: string[]; exclude: string[] };  // data
  class FileSet { #files = new Map<Path, FileId>(); #paths = new Map<FileId, Path>(); ... }  // two maps that must agree
  ```
- Give each kind of index or ID its own type, so two kinds can't be mixed or added, and a bare number never says what it points at.
  ```ts
  type AccountId = number & { __brand: "AccountId" }
  type TransferId = number & { __brand: "TransferId" }
  ```
- Read a loosely typed map (config, plugin data) through typed keys, so the name and its type travel together.
  ```ts
  const PORT = key<number>("port")
  config.get(PORT) // number; not config.get<number>("port") at every call site
  ```
- Write full signatures for every function other code calls. Don't make callers read the body to learn the return type.
  ```ts
  export function parse(src: string): Ast  // not: export function parse(src: string)
  ```
- Give building blocks used everywhere short names, and shape the result to fit the language.
  ```ts
  cut("--arg=key=value", "=") // ["--arg", "key=value"], or undefined when there's no "="
  ```
- Keep secure randomness and seeded randomness as two APIs. One is an OS call like reading the clock; the other is a pure function of its state.
  ```ts
  crypto.getRandomValues(key)   // keys, tokens
  const rng = new Prng(seed)    // simulations, tests
  ```
- Design an API by first writing the code that calls it, with imaginary functions, then build what that code needs.
  ```ts
  // written first: const result = await explore(seed, model); expect(result).toEqual(model.run())
  ```

Sources: [Programming Aphorisms](https://matklad.github.io/2026/02/11/programming-aphorisms.html), [Zig's Lovely Syntax](https://matklad.github.io/2025/08/09/zigs-lovely-syntax.html), [Builder Lite](https://matklad.github.io/2022/05/29/builder-lite.html), [Who Builds the Builder?](https://matklad.github.io/2020/08/12/who-builds-the-builder.html), [Diagnostics Factory](https://matklad.github.io/2026/02/16/diagnostics-factory.html), [Call Site Dependency Injection](https://matklad.github.io/2020/12/28/csdi.html), [Code Smell: Concrete Abstraction](https://matklad.github.io/2020/08/15/concrete-abstraction.html), [Perils of Constructors](https://matklad.github.io/2019/07/16/perils-of-constructors.html), [Binary Privacy](https://matklad.github.io/2022/05/29/binary-privacy.html), [Newtype Index Pattern](https://matklad.github.io/2018/06/04/newtype-index-pattern.html), [Comptime Zig ORM](https://matklad.github.io/2025/03/19/comptime-zig-orm.html), [Typed Key Pattern](https://matklad.github.io/2018/05/24/typed-key-pattern.html), [Types and the Zig Programming Language](https://matklad.github.io/2023/08/09/types-and-zig.html), [Three Different Cuts](https://matklad.github.io/2023/07/16/three-different-cuts.html), [On Random Numbers](https://matklad.github.io/2023/01/04/on-random-numbers.html), [Properly Testing Concurrent Data Structures](https://matklad.github.io/2024/07/05/properly-testing-concurrent-data-structures.html)

## Boundaries and protocols

- A wire protocol is a serialization format, not your internal model. Build the feature as a library first and put the protocol on top. A library works in tests and other front ends; protocol-first code only works behind the protocol.
  ```ts
  ide.completions(file, offset): Completion[] // library, own types
  lsp.onCompletion = (req) => toLsp(ide.completions(...)) // thin protocol layer
  ```
- Shape a protocol shared by many tools around what's shown, not around one shared model of the domain. Each side keeps its own full model.
  ```ts
  // LSP sends completion items for the widget (label, detail), not each language's types and scopes
  ```
- Prefer requests that get responses over fire-and-forget notifications, and keep it possible to order changes against events. Without a response, errors have nowhere to go.
  ```ts
  // LSP: client sends didChange (notification), then gets applyEdit from the server;
  // it can't tell which came first, so document versions patch over it
  await server.request("change", edit) // acked, ordered
  ```
- For state that changes over time, sync the state with subscriptions instead of polling.
  ```ts
  server.subscribe("diagnostics", file, (update) => apply(update)) // not: getDiagnostics(file) after each edit
  ```
- Keep wire formats boring, like newline-delimited JSON.
  ```
  {"id":1,"method":"hover"}\n       // not: Content-Length: 52\r\n\r\n{"jsonrpc":"2.0",...}
  ```
- Count positions in units the storage can index in O(1), like UTF-8 bytes. Any coordinate needs converting for display anyway.
  ```ts
  type Pos = { byteOffset: number } // not UTF-16 columns; convert to graphemes only when showing
  ```
- Say which stability state an API is in: experimental, production but may change, or stable.
  ```ts
  /** @experimental may vanish */  /** @unstable works, may change */  /** @stable semver applies */
  ```
- Bump a major version rarely, thinking of transitive users. A major bump means two copies somewhere, and spreads to every library that exposes your types. Deprecate first, so the next major only removes what already warned.
  ```ts
  /** @deprecated use bar */ export function foo() {} // 1.x warns; 2.0 deletes foo, nothing else
  ```
- Put a thing in the standard library only if there should be exactly one of it, like a type other libraries' APIs share. Leave anything with several good designs to third parties.
  ```ts
  // Vec: in std, every library's interface uses it
  // lazy_static: often needed, not a shared interface type, stays a crate
  ```

Sources: [Why LSP?](https://matklad.github.io/2022/04/25/why-lsp.html), [Modern Parser Generator](https://matklad.github.io/2018/06/06/modern-parser-generator.html), [LSP could have been better](https://matklad.github.io/2023/10/12/lsp-could-have-been-better.html), [Three-State Stability](https://matklad.github.io/2023/02/16/three-state-stability.html), [SemVer Is Not About You](https://matklad.github.io/2024/11/23/semver-is-not-about-you.html), [STD Doesn't Have to Abstract OS IO](https://matklad.github.io/2024/08/12/std-io.html)
