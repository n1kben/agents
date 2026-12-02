# Performance and Systems

Measure before believing, lay out data before tuning code, and give everything a limit decided up front.

## Benchmark honestly

- Size a micro-benchmark so one run takes about 300 ms. Whole milliseconds are easy to compare, fixed costs like startup vanish above ~10 ms, a human can feel the difference, and ten reruns to eyeball variance still take seconds. The goal is enough intuition for a decision, not a precise number.
  ```
  BAD   elapsed=1.31s   vs   elapsed=239ms
  GOOD  elapsed=312ms   vs   elapsed=287ms
  ```
- Read benchmark inputs at runtime (an env var with a default) and print a hash of the results. The compiler can't fold a value it doesn't know or delete a result that gets printed, and a changed hash shows an optimization broke the answer. Skip `black_box`.
  ```ts
  const n = Number(Deno.env.get("n") ?? 1_000_000);
  let hash = 0;
  const start = performance.now();
  for (const key of searches(n)) hash = (hash + insertionPoint(xs, key)) | 0;
  console.log(`hash=${hash} elapsed=${performance.now() - start}ms`);
  ```
- Check that the benchmark still computes the right answer. Assert the final counter, seed the RNG by hand, run many rounds, report avg/min/max, and run the whole suite twice to see it reproduce. A visible check also stops the compiler from deleting an "empty" critical section.
  ```ts
  assertEquals(counter, threads * iterations);
  ```
- Vary the workload, not one config: thread count against core count, contention, input size. One setup nearly led him to the wrong conclusion about spinlocks.
  ```
  for threads in 1 2 4 8 16 32: run(threads)    # with 8 cores
  ```
- Optimize against a small benchmark that isolates the effect, not by rerunning the end-to-end suite. A short loop is how optimization actually gets done.
  ```sh
  BAD   ./run-full-simulation.sh          # 10 minutes per try
  GOOD  n=100000 ./bench-tree-insert      # 300 ms per try
  ```
- To compare two variants, take the build tool out (copy both binaries), loop until the difference shows on a stopwatch, then explain it with `perf stat`, cachegrind and the assembly.
  ```sh
  cp target/release/app /tmp/a; ...; cp target/release/app /tmp/b
  perf stat -e instructions,cycles /tmp/a;  perf stat -e instructions,cycles /tmp/b
  ```
- Don't name a cause (cache misses, inlining) without counters and assembly that show it, and cross-check two tools. His "instruction cache" slowdown was really a bigger prologue and one extra `cmp` in the hot loop: 6.4G vs 5.6G instructions.
  ```
  perf stat:  L1-icache-load-misses 461 vs 603 (noise),  instructions 6.4G vs 5.6G  -> not the icache
  ```
- Measure memory with a representative workload, and don't compare by RSS alone: kernel bookkeeping like page tables isn't in it. 10k Linux threads cost about 3x a goroutine, roughly 100 MB, far less than the folklore says.
  ```sh
  command time --format 'rss %Mk' ./threads 10000    # plus ~40 MB of page tables RSS doesn't show
  ```
- Judge someone else's benchmark by whether its analysis explains the numbers and its workload is realistic. Reject ones tuned to the benchmark; a micro-benchmark dressed as a macro one doesn't transfer to real apps.
  ```
  BAD   "framework X: 1M req/s" on an empty handler, with no explanation why
  ```

Sources: [Benchmark In Milliseconds](https://matklad.github.io/2026/10/05/benchmark-milliseconds.html), [Do Not Optimize Away](https://matklad.github.io/2025/12/09/do-not-optimize-away.html), [Fast Thread Locals In Rust](https://matklad.github.io/2020/10/03/fast-thread-locals-in-rust.html), [Mutexes Are Faster Than Spinlocks](https://matklad.github.io/2020/01/04/mutexes-are-faster-than-spinlocks.html), [Role Of Algorithms](https://matklad.github.io/2023/08/13/role-of-algorithms.html), [It's Not Always ICache](https://matklad.github.io/2021/07/10/its-not-always-icache.html), [Goroutines Are Not Significantly Smaller Than Threads](https://matklad.github.io/2021/03/12/goroutines-are-not-significantly-smaller-than-threads.html), [Async Benchmarks Index](https://matklad.github.io/2021/03/22/async-benchmarks-index.html)

## Profile

- When the profiler points at a hot function, look first at its callers and the conditions around the call. His 10x slowdown was a typo at the call site, not slowness in the callee he spent a day optimizing:
  ```ts
  // For performance, don't run every tick.
  if (i % 100 === 0) checkJournal(replica);   // meant: tick % 100
  ```
- Prefer a profile view that points at one source line (inclusive cost per line) over flat function tables, and confirm a suspect by commenting it out and rerunning. Profilers show too much; the skill is separating signal from noise.
  ```
  replica.ts:412   38%   if (i % 100 === 0) checkJournal(replica)
  ```
- Inline by hand only where a profile shows a small hot function; don't sprinkle inline hints. Blanket hints cost compile time and code size.
  ```rust
  #[inline] pub fn len(&self) -> usize { self.len }   // small, hot, called across crates; not on everything
  ```

Sources: [Profiling Challenge Results](https://matklad.github.io/2025/05/19/profiling-challenge-results.html), [Performance Profile Visualization Challenge](https://matklad.github.io/2025/05/06/performance-profile-visualization-challenge.html), [Inline In Rust](https://matklad.github.io/2021/07/09/inline-in-rust.html)

## Data layout first

- Think about memory layout first: compact data, fewer indirections, common access patterns. Then make most calls resolvable at compile time so they can be inlined, and trust the compiler with the rest. Compilers see one function at a time and can't change layout.
  ```ts
  // BAD: array of objects, one pointer chase per point
  const points: { x: number; y: number }[] = [];
  // GOOD: struct of arrays, contiguous
  const xs = new Float64Array(n), ys = new Float64Array(n);
  ```
- In hot code, use 32-bit indexes into dense arrays instead of pointers, with a distinct type per array. Smaller data uses cache better (which no profiler shows), allows cycles, avoids deep recursion, and serializes as a plain copy. Store child ranges as (start, count).
  ```ts
  type NodeIndex = number & { __brand: "NodeIndex" };
  const nodes = { kind: new Uint8Array(n), firstChild: new Uint32Array(n), childCount: new Uint32Array(n) };
  ```
- Prefer the boring structure (a hash map plus an array) to a clever bespoke one unless a measurement says otherwise. His trie interner made fewer allocations but was slower, bigger and far more complex.
  ```ts
  class Interner { map = new Map<string, number>(); strings: string[] = []; }
  ```
- Intern repeated values: store each string once in one buffer, refer to it by a small integer id, and check the round trip in debug builds. Equality and hashing become O(1); hash a composite from its children's ids, not by walking it.
  ```ts
  const id = interner.intern("foo");
  assert(interner.lookup(id) === "foo");
  hash(call) = combine(hash(call.fn_id), hash(call.args_id))
  ```
- For auto-vectorization, process fixed-size chunks with no early exit or branch inside a chunk, hoist bounds checks out of the loop, then check the result in a benchmark or the assembly. Using `&` instead of `&&` took one function from 650 ms to 80 ms.
  ```rust
  for (xs, ys) in zip(xs.chunks_exact(16), ys.chunks_exact(16)) {
      let mut eq = true;
      for (x, y) in zip(xs, ys) { eq = eq & (x == y); } // no short-circuit
      if !eq { break; }
      result += 16;
  }
  ```
- In numeric inner loops, cut dependencies between iterations before reaching for unsafe code or SIMD: do the independent work first and the loop-carried part last. Swapping two `min` arguments took 430 ms to 287 ms.
  ```ts
  d = Math.min(Math.min(d11, d10), d01);   // d01 comes from the previous iteration
  ```
- Change the algorithm's shape when the compiler can't: walking a matrix by diagonals instead of rows removed the dependency that blocked SIMD. No compiler makes that change for you.
- Keep small bounded things simple: a quadratic sort for a handful of items is less code and fewer bugs than a production sort.
  ```ts
  for (let i = 1; i < xs.length; i++)
    for (let j = i; j > 0 && xs[j - 1] > xs[j]; j--) [xs[j - 1], xs[j]] = [xs[j], xs[j - 1]];
  ```
- Remember amortized O(1) still means an occasional O(n) step. If that spike hurts, look for a structure with an O(log n) worst case.
  ```ts
  list.push(x);   // usually O(1); on resize copies all n items in one call
  ```
- Grow dynamic arrays by a factor below 2. With exactly 2, each new block is bigger than all freed blocks together, so the allocator can't reuse them (his note calls this anecdotal).
  ```ts
  capacity = Math.ceil(capacity * 1.5);
  ```
- In compiled languages, keep error types small on hot paths. One large error type makes every `Result` up the stack return through memory; mature libraries put the error behind a thin pointer.
  ```rust
  fn parse(s: &str) -> Result<Ast, Box<ParseError>>   // not Result<Ast, ParseError> with a big tree inside
  ```
- Batch work across a language or FFI boundary. Converting data per item at the crossing eats the gain of the fast side.
  ```ts
  wasm.processAll(float64Array);    // not: items.forEach((x) => wasm.process(x))
  ```

Sources: [Can You Trust a Compiler to Optimize Your Code?](https://matklad.github.io/2023/04/09/can-you-trust-a-compiler-to-optimize-your-code.html), [Newtype Index Pattern In Zig](https://matklad.github.io/2025/12/23/zig-newtype-index-pattern.html), [Fast and Simple Rust Interner](https://matklad.github.io/2020/03/22/fast-simple-rust-interner.html), [Data Oriented Parallel Value Interner](https://matklad.github.io/2023/04/23/data-oriented-parallel-value-interner.html), [Min of Three](https://matklad.github.io/2017/03/12/min-of-three.html), [Min of Three Part 2](https://matklad.github.io/2017/03/18/min-of-three-part-2.html), [Role Of Algorithms](https://matklad.github.io/2023/08/13/role-of-algorithms.html), [Error ABI](https://matklad.github.io/2025/11/09/error-ABI.html), [On Ousterhout's Dichotomy](https://matklad.github.io/2024/10/06/ousterhouts-dichotomy.html)

## Limits and constant work

- Make limits explicit and design around them. All software has limits; implicit ones turn into a crash or a slow bog. Cap the output at what a person can use and the input at what stays fast, and let the caller narrow the query or split the work.
  ```ts
  const OUTPUT_LINES_MAX = 50, OUTPUT_BYTES_MAX = 100 * 1024;
  const SOURCE_BYTES_MAX = 100 * 1024 * 1024;   // beyond this: refuse, ask for a narrower query
  ```
- Do the least work for what is shown, and stop as soon as the output is full, like a language server does. A quick partial answer plus "refine your query" beats a slow complete one.
  ```ts
  for (const line of lines) { if (matches(line)) out.push(line); if (out.length === 50) break; }
  ```
- Allocate everything at startup from explicit limits, and reject requests past them. A system at capacity without limits fails all at once (the OOM killer takes the process with its million orders); with them it may fail to start, but once up it degrades gracefully.
  ```ts
  // order-engine --orders-max=1000000
  const orders = new Array<Order>(args.ordersMax).fill(Order.reserved);
  if (free === 0) return reject(request);
  ```
- Prefer constant work: a fixed set of objects with a neutral `reserved` value, always iterated in full, over a separate list of live ones and early exits. Objects then circulate instead of being created and lost, the loop vectorizes and prefetches, and worst-case latency shows up at rollout instead of at peak load.
  ```ts
  for (const order of orders) process(order);                // reserved is a no-op
  // not: for (const i of activeIndexes) process(orders[i]);
  ```

Sources: [Window: Live, Constant Time Grep](https://matklad.github.io/2024/02/10/window-live-constant-time-grep.html), [Static Allocation, Constant Work](https://matklad.github.io/2026/09/02/static-allocation-constant-work.html)

## Memory and resources

- Allocate in one thin outer layer and inject memory into the rest. Scattered allocation hides untested out-of-memory paths, blocks batching, and blurs the architecture. Practice "hard mode": a library that gets one fixed buffer and never asks the OS for anything.
  ```rust
  fn main() { let mut memory = vec![0u8; 64 * 1024]; app::run(&mut memory) }
  // lib.rs: #![no_std] pub fn run(memory: &mut [u8]) { ... }
  ```
- Pass the allocator to the call that needs it, not into the type. Then construction visibly allocates and the hot loop visibly can't, and a per-request arena comes naturally.
  ```zig
  var list = try List.init(gpa, capacity);   // allocates
  list.appendAssumeCapacity(x);              // can't
  ```
- Design so there is little to clean up: fewer resources than objects (one arena instead of an allocation per string, fixed pools). Hand-written cleanup (`defer`, `finally`) gets forgotten, especially when ownership moves conditionally.
  ```ts
  const arena = new Arena(); try { parseAll(files, arena); } finally { arena.free(); }   // one cleanup, not one per string
  ```
- Count first, then allocate the exact size once: a cheap first pass, or build in scratch space and copy into permanent storage. Exact sizes remove growable arrays and frees.
  ```ts
  const count = tokens.filter(isItem).length;
  const items = new Uint32Array(count);
  ```
- Treat compiler- or stream-shaped programs as O(1) memory per chunk plus an append-only output arena, with a cap on chunk size (say 4 MiB, overridable). Not allocating is simpler than allocating. He marks this one as speculative.
  ```ts
  for (const chunk of chunks(input, CHUNK_BYTES_MAX)) compileChunk(chunk, scratch, output);  // scratch reset per chunk; output only appends
  ```
- Don't let a recursive destructor or walk run over an unbounded chain or a deep tree: it overflows the stack. Free iteratively, or store the tree in a flat array with index ranges.
  ```rust
  while let Some(next) = self.next.take() { *self = *next; }
  ```
- If the allocator knows the type, keep a separate pool per type. A use-after-free then aliases an object of the same type, a deterministic logic bug, instead of type confusion an attacker can steer. Inline unions break this.
  ```zig
  const order = try alloc.create(Order);   // comes from the Order pool only, never reuses a freed Account
  ```

Sources: [Hard Mode Rust](https://matklad.github.io/2022/10/06/hard-mode-rust.html), [Zig And Rust](https://matklad.github.io/2023/03/26/zig-and-rust.html), [Zig defer Patterns](https://matklad.github.io/2024/03/21/defer-patterns.html), [Static Allocation For Compilers](https://matklad.github.io/2025/12/23/static-allocation-compilers.html), [If a Tree Falls in a Forest, Does It Overflow the Stack?](https://matklad.github.io/2022/11/18/if-a-tree-falls-in-a-forest-does-it-overflow-the-stack.html), [Static Allocation, Constant Work](https://matklad.github.io/2026/09/02/static-allocation-constant-work.html)

## Systems correctness

- Don't trust the OS to keep monotonic time monotonic; clamp it with a guard in the process. Once clamping, make it strictly increasing and tighten asserts from `<=` to `<`: equal timestamps then must come from the same `now()` call, and reusing a stale instant fails loudly.
  ```ts
  now = Math.max(raw, last + 1); last = now;
  assert(earlier < later);   // not <=
  ```
- To make a disk write atomic, write a record with a checksum. A record that verifies is whole even if the write wasn't atomic, so recovery skips torn ones.
  ```ts
  write(file, [len, crc32(payload), payload]);
  // on read: if (crc32(payload) !== crc) treat as never written
  ```
- When invariant-critical code calls user code (a callback, a generic operation), make sure that code's failure can't break the invariant; abort if it throws midway.
  ```rust
  let old = ptr::read(slot);
  let new = abort_on_panic(|| f(old));   // a panic here would double-drop `old`
  ptr::write(slot, new);
  ```
- Treat integer overflow as a bug that traps in debug builds, and spell out intent everywhere else.
  ```rust
  let next = index.wrapping_add(1);   let left = budget.saturating_sub(cost);
  ```
- Keep an unsafe shortcut private and expose only a safe API around it. His interner fakes a `'static` lifetime internally, and `lookup` shortens it back before anything leaves.
  ```rust
  unsafe fn alloc(&mut self, s: &str) -> &'static str { ... }   // private
  pub fn lookup(&self, id: u32) -> &str { self.vec[id as usize] } // public, tied to &self
  ```

Sources: [Considering Strictly Monotonic Time](https://matklad.github.io/2026/01/23/strictly-monotonic-time.html), [Notes on Paxos](https://matklad.github.io/2020/11/01/notes-on-paxos.html), [Unsafe as a Human-Assisted Type System](https://matklad.github.io/2019/07/25/unsafe-as-a-type-system.html), [Why is Rust the Most Loved Programming Language?](https://matklad.github.io/2020/02/14/why-rust-is-loved.html), [Fast and Simple Rust Interner](https://matklad.github.io/2020/03/22/fast-simple-rust-interner.html)
