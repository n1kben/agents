# Testing

The checks are the asset, and the code is fluid. Write tests so the implementation can be thrown away and the suite still holds.

## Test features, not code

- Decide the testing strategy before the first line of code. It needs a way to make input data, a way to check properties of the output, and a way to run many checks fast. "Every class gets a unit test" is not a strategy.
  - Example: a parser's strategy is "source text in, syntax tree printed as text out, inline snapshots, all small inputs generated", written down before the parser exists.
- Test at the boundary: a library's public API, or what a user of an app sees. Ask whether the suite would still work if the whole implementation were swapped for an opaque neural network. Tests of helpers break when the internal model changes, even if behavior didn't.
  - Before: separate tests for each relevance function and for the ranker that combines them.
  - After: `check("fn main(s: S) { s.$0 }", ["f()", "g()"])`, asserting the ordered completion list at a position.
- Mock only IO and the clock, never your own code. Let a test run whatever code it naturally reaches. Mocking your own modules lowers fidelity and breaks on every refactor.
  - Example: don't stub `ranker.score()` to test `complete()`. Run the real `complete()` against an in-memory project.
- Back storage with an in-memory map in tests, not an out-of-process server. Speed depends on the kind of IO, not on how much code runs.
  - Example: `new Db(new MemoryStore())` in tests, `new Db(new PostgresStore(url))` in prod.
- Send every test through one `check(input, expected)`. When the API changes, only `check` changes, and a new test is one line. If writing a test costs more than the fix, the test gets skipped.
  ```ts
  function check(haystack: number[], needle: number, expected: boolean) {
    assert.equal(binarySearch(haystack, needle) >= 0, expected); // was `=== true` before the signature change
  }
  check([], 0, false);
  check([92], 92, true);
  ```
- Write the input and the expected result as data, in one compact text format that every test shares. Tooling built for the format then pays off in every test.
  - Example: rust-analyzer's goto-definition tests are one string: `//- /main.rs` splits files, `$0` marks the cursor, and `//^^^` marks the expected target. The whole compiler runs in 4ms per test.
- Keep each test narrow in what it checks, even when it runs most of the system. A one-scenario test over a large pure engine is the ideal.
  ```ts
  check(`struct S {} trait T { fn f(&self) } impl T for S {} fn main(s: S) { s.$0 }`,
        `me f() (as T)`);
  ```
- Give each layer its own integrated tests, not only the top one. Testing L1 only through L4 means rebuilding L2..L4 on every L1 change.
  - Example: `L1 <- tests`, `L1 <- L2 <- tests`, `L1 <- L2 <- L3 <- tests`, not just `L1 <- L2 <- L3 <- L4 <- tests`.
- For an app, expose two test hooks: one that awaits all outstanding work, and one that dumps the whole state as a string. A test is then: act, sync, compare the snapshot. Never sleep in a test.
  ```ts
  export async function sync(): Promise<void>  // joins running processes and pending tasks
  export function snapshot(): string           // the entire state as text
  ```

Sources: [How to Test](https://matklad.github.io/2021/05/31/how-to-test.html), [Unit and Integration Tests](https://matklad.github.io/2022/07/04/unit-and-integration-tests.html), [Avoid Public Functions Calling Other Public Functions](https://matklad.github.io/2026/10/29/pub-calls-pub.html), [Basic Things](https://matklad.github.io/2024/03/22/basic-things.html), [Vibe Coding Terminal Editor](https://matklad.github.io/2025/08/31/vibe-coding-terminal-editor.html)

## Keep tests pure and fast

- Rank tests by purity, not by unit versus integration. Each step up the ladder costs about half an order of magnitude in speed and adds flakiness. Move tests down the ladder.
  - Ladder: pure single thread < parallel threads < threads with time and disk < several processes < several machines.
- Seed the random generator from a constant by default, so a failure replays. A global generator makes deterministic tests impossible.
  - Example: `schedule(now, new Rng(92), jobs)` in tests; real entropy only where it's truly needed.
- With every input explicit, test by deterministic simulation: drive the real system while a seeded generator picks what the environment does (drops, delays, crashes, clock jumps).
  - Example: TigerBeetle passes in all IO and time, so most of its testing tries permutations of the environment's behavior under a seed.
- Print each test's duration, plus the total and the five slowest, on every run. Seeing the numbers creates pressure to fix outliers.
  - Example: `test ok  parse_large_file  1.84s` in the default output.
- Split tests into fast and slow. Local runs skip slow ones unless an env var opts in, and CI runs everything. Check the variable at the start of the test, not with conditional compilation, so the test is still compiled and listed. Most tests should need no heavy dependency, like a linker or a real stdlib.
  ```ts
  test("completion with real stdlib", (t) => {
    if (!process.env.RUN_SLOW_TESTS) return t.skip();
    ...
  });
  ```
- When IO can't be avoided, accept slow tests. Move the hard-to-test integration code into a separate project so the core suite stays fast and reliable, and make patch releases cheap, since integration will break sometimes.
  - Example: Cargo's tests write a temp project and run the real `cargo build` (about 7 minutes), while rust-analyzer's pure suite takes under 30 seconds.

Sources: [Unit and Integration Tests](https://matklad.github.io/2022/07/04/unit-and-integration-tests.html), [How to Test](https://matklad.github.io/2021/05/31/how-to-test.html), [On Random Numbers](https://matklad.github.io/2023/01/04/on-random-numbers.html), [Zig And Rust](https://matklad.github.io/2023/03/26/zig-and-rust.html), [Basic Things](https://matklad.github.io/2024/03/22/basic-things.html), [Rust in 2021](https://matklad.github.io/2020/09/12/rust-in-2021.html)

## Generate the inputs

- Compare against an oracle: a slower, obviously correct implementation, or a second engine with the same API. This is the most effective way to test an algorithm. If the system has no oracle, building one is part of the job.
  ```ts
  for (let i = 0; i < 1_000_000; i++) {
    const [re, text] = [genRegex(rng), genText(rng)];
    assert.equal(fastRegex(re).find(text), simpleRegex(re).find(text), `re=${re} text=${text}`);
  }
  ```
- Enumerate every small input before sampling at random. Most bugs have a tiny reproducer, and an exhaustive pass needs no luck.
  - Example: every sorted array of length up to 7 with values in `0..=6`, every needle, compared against a linear search.
- To enumerate without writing recursion, write ordinary "random generator" code and feed it a rigged generator that walks every bounded choice sequence in order. The first failure is then the smallest counterexample.
  ```ts
  const g = new Gen();       // g.gen(bound) returns 0..=bound; g.done() advances to the next sequence
  while (!g.done()) {
    const xs = Array.from({ length: g.gen(5) }, () => g.gen(4));
    checkSort(xs);           // every array of length <= 5 with values 0..=4
  }
  ```
- Sample small inputs from a small space, so duplicates and degenerate cases actually happen. A huge random input is rarely trickier than a small one.
  - Before: arrays of random 32-bit ints. A quicksort that loops forever on all-equal input passes 100,000 of them.
  - After: `rng.int(0, 10)` per element, length `rng.int(0, 8)`.
- Randomize the distribution, not just the values (swarm testing). Each run picks a subset of the alphabet or features and random weights, some zero, so some runs get long strings of only `a` and `b`.
  ```ts
  const alphabet = rng.shuffle([..."abcdef"]).slice(0, rng.int(1, 6));
  const w = { alt: rng.bool() ? 0 : rng.int(0, 99), star: rng.bool() ? 0 : rng.int(0, 99), lit: rng.int(1, 99) };
  ```
- Start with a plain seeded PRNG in a loop before reaching for a framework. Keep each iteration cheap, and try many inputs per expensive setup.
  - Example: compile each generated regex once, then test 1,000 strings against it.
- Get range sampling right: use unbiased bounded sampling with a closed range. `rand() % (max + 1)` is biased, and a half-open range can't produce the top value. A closed range also can't be asked for an empty range.
  - Example: with a byte source, `byte % 192` makes `0..63` twice as likely as `64..191`. Use `rng.intInclusive(0, replicaCount - 1)`, which also shows the non-zero precondition at the call site.
- Build random inputs from a finite stream of bytes, and treat running out as a pass. The stream's length is then the test's complexity.
  ```ts
  try { const world = new World(frng); while (true) world.step(); }
  catch (e) { if (!(e instanceof OutOfEntropy)) throw e; } // out of bytes: nothing found, pass
  ```
- Shrink a failure by searching for the shortest stream that still fails. Grow the size by a doubling step until it fails, then halve the step back down. At each size, try fresh random bytes instead of mutating the failing ones. A failure then replays from just `(size, seed)`. If an assertion kills the process, run the test as a child process and read its exit code.
  - Example: a concurrent counter bug found with a 32-byte seed shrank to a 1-byte seed: two increments and two unpauses.
- In a simulation, choose each action as the run goes, from a menu built from the current state, instead of generating a fixed action list up front. Make the system assert on any inconsistency, so every random run is a bug detector.
  - Example: pick `request | message | crash` by weight, and when sending a message, pick only among replicas that are up.
- Test concurrent code by stepping threads one at a time. Put a `pause()` at every atomic operation, let a seeded generator choose which thread moves next, and compare with a sequential model. For small cases, enumerate every interleaving, so a pass means "all interleavings up to 5 increments are correct".
  ```ts
  while (!rng.empty()) for (const t of threads) if (rng.bool()) {
    if (t.paused) t.unpause(); else { t.submit((c) => c.increment()); model += 1; }
  }
  joinAll(threads);
  assert.equal(counter.get(), model);
  ```
- Keep a few hand-picked examples beside the generated tests. A consistently wrong implementation can pass a round-trip property.
  - Example: `assert.equal(encode([0,1,2,3,4]), 0); assert.equal(encode([4,3,2,1,0]), 119)` catches a reversed order that the exhaustive encode/decode test misses.
- When a bug slips past the fuzzer, treat it as a bug in the fuzzer. Change the fuzzer until it finds this bug and its relatives, then fix the bug and add a unit test.
  - Example: regex `.abb|b` on `zabb` returned `b`. A small fuzzer against a second regex engine found it, plus one more bug.

Sources: [Finding Bugs](https://matklad.github.io/2026/09/19/finding-bugs.html), [How to Test](https://matklad.github.io/2021/05/31/how-to-test.html), [Generate All the Things](https://matklad.github.io/2021/11/07/generate-all-the-things.html), [Fantastic Learning Resources](https://matklad.github.io/2023/08/06/fantastic-learning-resources.html), [Random Numbers Included](https://matklad.github.io/2025/03/31/random-numbers-included.html), [256 Lines or Less: Test Case Minimization](https://matklad.github.io/2026/04/20/test-case-minimization.html), [Properly Testing Concurrent Data Structures](https://matklad.github.io/2024/07/05/properly-testing-concurrent-data-structures.html), [Underusing Snapshot Testing](https://matklad.github.io/2025/04/15/underusing-snapshot-testing.html)

## Make expectations cheap to change

- Use a snapshot test for whatever can't be checked by a property: turn the result into text, compare it with an inline literal, and have a mode that rewrites the literal. A change in data shape then means editing one stringify function and rerunning once. Add the snapshot library early, since switching later is costly.
  ```ts
  expect(render(result)).toMatchInlineSnapshot(`2 + 2 = 4`); // `vitest -u` rewrites the literal
  ```
- Use snapshots even while debugging a failing test. Every case shows its actual value next to the code and stays live on rerun, instead of stopping at the first failing assert with output in another window.
  - Example: three decode cases with empty snapshots, run in update mode, show `0 0 0 0 0` and `3 2 1 0 0`. The second points straight at the two off-by-ones.
- Print trees and other structures in an unambiguous text form, and assert on the string.
  - Example: `assert.equal(expr("1 + 2 * 3").toString(), "(+ 1 (* 2 3))")` makes precedence mistakes obvious.
- Put a small input example right next to the code that handles it, as an inline test. A script collects the marked comments into tests with saved expected output.
  ```ts
  // test if_expr
  // if (a) { b } else { c }
  function parseIf(p: Parser) { ... }
  ```
- Use plain asserts. Write a detailed failure message only the first time a real failure needs debugging. With `check`-style tests there are few asserts, so fluent assertion libraries buy little.
  - Before: `expect(x).to.be.greaterThan(y)` everywhere.
  - After: `assert(x > y)`, and later `assert(x > y, \`cursor ${x} past end ${y} in ${file}\`)` once it actually failed.
- When test cases live in files, keep one trivial inline `smoke()` test. Paste a failing file's input there to get single-test run and debugging back.
  ```ts
  test("smoke", () => check("", ""));
  ```
- When a test claims a branch did something, or that something did not happen, make the reason visible and assert on it. Mark the branch in code and assert that the test hit the mark, or log internal events (cache hits) and assert on the log. Checking once that the test fails without the guard isn't enough, since code drifts and the test can start passing for a trivial reason. Marks also make code and tests greppable from each other.
  ```ts
  if (this.keys.length > 0) { hit("table_with_two_names"); throw new Error("table header already set"); }
  test("table_with_two_names", () => covers("table_with_two_names", () => build({ names: ["foo", "bar"] })));
  ```

Sources: [Underusing Snapshot Testing](https://matklad.github.io/2025/04/15/underusing-snapshot-testing.html), [Basic Things](https://matklad.github.io/2024/03/22/basic-things.html), [How to Test](https://matklad.github.io/2021/05/31/how-to-test.html), [Simple but Powerful Pratt Parsing](https://matklad.github.io/2020/04/13/simple-but-powerful-pratt-parsing.html), [Modern Parser Generator](https://matklad.github.io/2018/06/06/modern-parser-generator.html), [A Trick For Test Maintenance](https://matklad.github.io/2018/06/18/a-trick-for-test-maintenance.html)

## Checks that only tighten

- Have zero tolerance for flaky tests. Fix a flake instead of rerunning CI. Behind a merge queue, still run the full suite on main and keep an easy-to-find list of main failures. Every such failure is a flake by definition, and the list shows which ones hurt most.
  - Example: TigerBeetle's DevHub has a "Flakes" page listing recent failures on main.
- Delete semi-checks: tests that exist but aren't reliable enough to gate merges. Nobody can tell whether their failures are regressions or noise.
  - Example: a nightly job that "usually fails" either gets fixed and joins the merge gate, or gets deleted.
- Make anything that must stay true about the repo a test: formatting, no merge commits, docs present, dependency licenses, no large git objects, line length, "this operation is linear in input size". What is checked stays true; what is only agreed on rots in about six months. Collect them in one tidy test file and add tiny checks over time, since adding a check is far cheaper than adding check infrastructure. Turn a recurring fix into such a check before fixing the existing cases: start with a hard-coded list of current violators, so new code can't add more, then shrink the list one entry at a time.
  ```ts
  test("every file has a header comment", () => {
    const missing = gitLsFiles().filter((f) => !hasHeaderComment(f));
    assert.deepEqual(missing, KNOWN_UNDOCUMENTED); // remove a file here when it gets documented
  });
  ```
- Keep generated code fresh with a test: it renders the marked region of a source file, writes it back if it differs, and fails. The generated code stays ordinary code that tools can jump to and debug.
  ```ts
  test("error table is up to date", () => {
    const src = readFileSync(FILE, "utf8");
    const fresh = replaceRegion(src, "// region:gen", "// endregion:gen", renderErrors());
    if (fresh !== src) { writeFileSync(FILE, fresh); throw new Error("source was not up-to-date"); }
  });
  ```
- Pin known-wrong behavior with an assert and a `TODO`, instead of commenting the test out or skipping it. Commented-out tests rot, and a pinned assert notices when an unrelated change fixes the bug.
  ```ts
  assert.equal(wrap("a  b", 1), "a  b"); // TODO: should be "a\nb"
  ```
- Make every benchmark a test too, so it can't rot. Give it a small and a big size for each parameter: the full suite runs it small and silent, and running that one test by name runs it big and prints timings.
  ```ts
  test("benchmark: binary search", () => {
    const n = bench.parameter("element_count", 1_000, 10_000_000); // env var overrides
    bench.report(`search=${time(() => search(n))}ms`);              // printed only in bench mode
  });
  ```
- Run fuzzers as small tests with a fixed seed in the normal suite, so the harness keeps compiling. The commit hash works as a seed that is still reproducible. Show long fuzzing runs as a table of commits and failing seeds, not as a stream of issues, since a broken seed stays broken across commits.
  - Example: `test("fuzz: regex", () => fuzzRegex({ seed: commitSeed(), iterations: 1_000 }))`.

Sources: [Catch Flakes On Main](https://matklad.github.io/2026/05/14/catch-flakes-on-main.html), [Basic Things](https://matklad.github.io/2024/03/22/basic-things.html), [How to Test](https://matklad.github.io/2021/05/31/how-to-test.html), [Of Rats and Ratchets](https://matklad.github.io/2024/01/03/of-rats-and-ratchets.html), [Mechanical Habits](https://matklad.github.io/2025/12/06/mechanical-habits.html), [Self Modifying Code](https://matklad.github.io/2022/03/26/self-modifying-code.html), [Git Things](https://matklad.github.io/2023/12/31/git-things.html)
