# Parsers and Compilers

Hand-write the parser, never fail on bad input, and keep a full-fidelity tree. Make incremental work follow from the language's structure, not from a generic engine.

## Hand-written parsing

- Hand-write the parser. Parse left-recursive rules with a loop and expressions with a Pratt parser; don't rewrite the grammar to remove left recursion. Loops make left recursion a non-problem, and a precedence table matches how people think, unlike layered BNF.
  ```ts
  function sum(p: Parser) { int(p); while (p.eat("+")) int(p); }
  ```
- Express precedence as a pair of binding powers per operator. Make the right power one higher for left-associative operators and one lower for right-associative ones. Recurse with `minBp = rBp` and stop when `lBp < minBp`.
  ```ts
  const infix = { "+": [1, 2], "-": [1, 2], "*": [3, 4], "/": [3, 4], ".": [10, 9] };
  function expr(p: Parser, minBp = 0): Expr {
    let lhs = atom(p);
    for (;;) {
      const op = p.peek(); const bp = infix[op]; if (!bp) break;
      const [lBp, rBp] = bp; if (lBp < minBp) break;
      p.next(); lhs = { op, lhs, rhs: expr(p, rBp) };
    }
    return lhs;
  }
  ```
- Never give two operators that compete the same binding power. Use odd numbers for the base and add one for associativity, so no two reductions are equally good.
  ```ts
  BAD   { "+": [1, 1] }     // 1 + 2 + 3 is ambiguous
  GOOD  { "+": [1, 2] }     // left-associative
  ```
- Treat bracketed syntax (indexing, calls, ternary) as a postfix or infix operator plus a delimited middle. Parse the middle with `minBp = 0`, since it takes no part in the precedence contest.
  ```ts
  if (op === "[") { p.next(); const index = expr(p, 0); p.expect("]"); lhs = { op: "[]", lhs, index }; }
  ```
- To turn recursion into an explicit stack, first reduce the function to one recursive call and one return, move the live locals into a `Frame` record, then push and pop frames. Each step keeps behavior and runs against the same tests; done on Pratt, it yields the shunting-yard algorithm.
  ```ts
  type Frame = { minBp: number; lhs: Expr | null; op: string | null };
  const stack: Frame[] = [];
  ```

Sources: [Simple but Powerful Pratt Parsing](https://matklad.github.io/2020/04/13/simple-but-powerful-pratt-parsing.html), [From Pratt to Dijkstra](https://matklad.github.io/2020/04/15/from-pratt-to-dijkstra.html)

## Resilient parsing

- Produce a syntax tree plus a list of diagnostics, never bail on the first error. In an editor, incomplete code is the normal case, and a mistake in one function must not hurt the next one.
  ```ts
  function parse(text: string): { tree: Tree; errors: Diagnostic[] }
  ```
- Recover by skipping tokens only until a recovery set: the follow sets of the current node and its ancestors. When expecting X and seeing Y, skip Y only if it isn't in the follow set; emit the error either way. Don't try to anticipate every mistake in the grammar.
  ```ts
  const PARAM_LIST_RECOVERY = ["->", "{", "fn"];
  while (!p.at(")") && !p.eof()) {
    if (p.at("name")) param(p);
    else if (p.atAny(PARAM_LIST_RECOVERY)) break;
    else p.advanceWithError("expected parameter");
  }
  ```
  With this, a half-typed `fn foo(` still yields a function, and the next item parses fine.
- Make every arm of a "parse one thing or skip" loop consume at least one token. A catch-all arm that forgets to advance turns the loop infinite, and that shows up only as an out-of-memory crash.
  ```ts
  while (!p.at("}") && !p.eof()) {
    if (p.at("fn")) fn(p);
    else p.advanceWithError("expected item");   // an empty else here loops forever
  }
  ```
- Assert progress instead of keeping a mental map of which functions always consume. Push the token index before a loop body or recursive call, and assert it grew after. The assert fires at the bug, and the map lives in the code.
  ```ts
  advancePush() { this.advances.push(this.index); }
  advancePop()  { const a = this.advances.pop()!; assert(a < this.index); }
  advanceDrop() { this.advances.pop(); }   // on the exit path
  ```
- For tools that handle broken code, pair a top-down parser with a homogeneous tree (a node kind plus children). Code is written top to bottom, left to right, and a rigidly typed tree has no room for error nodes or comments.
  ```ts
  type Tree = { kind: TreeKind; children: (Tree | Token)[] };   // TreeKind includes "ErrorTree"
  ```
- Keep the tree lossless: every node has a kind, a text range and children, including whitespace and comments. Build typed AST views on top as thin wrappers. Tools need the trivia and the broken parts, and anything can be built on a lossless tree.
  ```ts
  class StructDef { constructor(readonly node: SyntaxNode) { assert(node.kind === "STRUCT_DEF"); } }
  ```
- Have the parser emit a flat stream of events (start node, token, finish node) instead of building the tree. Parsing then doesn't allocate, tree backends can be swapped, and comment attachment and reshaping happen in one later pass.
  ```ts
  type Event = { kind: "start"; node: NodeKind } | { kind: "token" } | { kind: "finish" };
  ```
- Lex a string literal as anything between the quotes, and check escapes in a later layer. A typo in an escape then doesn't break recognizing the literal.
  ```ts
  STRING = /"(\\.|[^"\\])*"/   // escapes validated after lexing
  ```
- Make syntax errors fast and precisely placed. In an IDE a plain "syntax error" at the right spot beats an elaborate message.
  ```
  main.ts:12:17: expected expression
  ```

Sources: [Parsing Advances](https://matklad.github.io/2025/12/28/parsing-advances.html), [Resilient LL Parsing Tutorial](https://matklad.github.io/2023/05/21/resilient-ll-parsing-tutorial.html), [Modern Parser Generator](https://matklad.github.io/2018/06/06/modern-parser-generator.html)

## Compiler and IDE architecture

- Don't reach for a query-based (incremental, memoized) architecture by default. Push the need for queries as far down the pipeline as possible, and use coarse phases that are independent by construction: parse each file, then summarize, resolve signatures, check each function. Update work can't be smaller than the change in the output, queries spend CPU and memory proving that nothing depends on something, and they are hard to profile.
  ```
  parse(file) for each file, in parallel     # no queries
  resolve names per file                     # no `use *`, so possible
  check(function) for each body              # queries, if any, start here
  ```
- Think about the Big-O of a change: the time to react should scale with the size of the edit, not of the codebase. For a simple index, apply a per-file diff to a global map instead of recomputing.
  ```ts
  function onFileChanged(file: string, newSymbols: Set<string>) {
    for (const s of oldSymbols.get(file)!) index.delete(s);
    for (const s of newSymbols) index.set(s, file);
    oldSymbols.set(file, newSymbols);
  }
  ```
- Design the language so that editing one function's body can't create errors in another function. Then signatures and bodies can be processed independently, and the coarse scheme above stays valid.
  ```
  fn f() -> u32 { ... }     # edit the body: only f is rechecked
  fn f() { ... }            # return type inferred from the body: every caller may change
  ```
- Represent code nobody is editing (dependencies, closed files) in a compact read-only form behind the same interface, and switch to the full representation only for what the user touches. IntelliJ's PSI has three backends: syntax trees for open files, stub trees without bodies for the rest, compiled classes for libraries.
  ```ts
  interface Module { items(): Item[] }
  // SyntaxModule (open files), StubModule (other files), MetadataModule (dependencies)
  ```
- Handle macros and code generators in tooling by describing their effect through a plugin, not by running them. Running real code in an IDE is slow and generates a lot of code.
  ```rust
  // instead of expanding #[derive(Serialize)]:
  impl Serialize for T {}   // shim with an empty body, enough for analysis
  ```
- Give every view a consistent snapshot of the code, and use a sound sync protocol between client and server where one exists instead of heuristics. Native file watchers are racy; out-of-place inlay hints after agent edits come from this.
  ```ts
  const snap = db.snapshot();                         // all answers for one request come from snap
  return { hints: inlayHints(snap, file), version: snap.version(file) };
  ```

Sources: [Against Query Based Compilers](https://matklad.github.io/2026/02/25/against-query-based-compilers.html), [Rust Glancer](https://matklad.github.io/2026/08/21/rust-glancer.html)

## Language design for tools

- Prefer syntax that is easy to parse and grep: a leading keyword per construct (`fn foo`), `name: Type`, mandatory braces, blocks as expressions. Text search then finds definitions, parsing stays close to LL(1), and recovery can sync on keywords.
  ```
  rg "fn parse_header"     # finds the definition, not the call sites
  ```
- Let a file's path decide where it sits in the module tree, with no `mod foo;` registry. Declare-then-include systems leave files forgotten, duplicated or misplaced, and tools can't process files independently.
  ```
  src/net/http.rs  is  crate::net::http     # no `mod http;` anywhere
  ```

Sources: [Why is Rust the Most Loved Programming Language?](https://matklad.github.io/2020/02/14/why-rust-is-loved.html), [Notes On Module System](https://matklad.github.io/2021/11/27/notes-on-module-system.html)
