# Scripts, Build, CI and Dependencies

The build is how a fresh clone becomes a working binary, and CI only runs it. Keep both small, reproducible and written in the project's own language.

## Scripts

- Put ad-hoc commands in a gitignored file with a fixed name, and run the file instead of the shell history. Long commands get a real editor, several commands run with one keystroke, and the file grows into a proper script with no rewrite. Use the same name everywhere (`make.ts`) and list it in `.git/info/exclude`.
  ```ts
  #!/usr/bin/env -S deno run --allow-all
  await $`./zig/zig build -Drelease`;
  await $`box run 0-5 pkill tigerbeetle`.noThrow();
  ```
- Spawn processes with an argument list, never with a string handed to a shell. A shell string breaks on spaces and quotes and lets input run code. Prefer tagged templates that pass the pieces as argv, and avoid tools that go through the shell (zx). Mind that ssh joins its arguments with spaces and hands them to a remote shell. The same goes for any interpolation (shell, SQL, HTML): let the library see the literal parts and the values apart, so it can escape them.
  ```ts
  - exec(`curl ${line}`)       // line = "; cat /etc/passwd" runs cat
  + spawn("curl", [line])
  sql`select * from t where id = ${id}` // tagged template gets parts and values separately
  ```
- Write scripts and release glue in the project's main language, as ordinary programs in a `tools`/`xtask` package behind a short alias. Bash, Python and make are a second finicky ecosystem that differs per OS.
  ```
  BAD    ./scripts/deploy.sh --port 92     # depends on the OS
  GOOD   ./zig do deploy --port 92         # or: cargo xtask deploy
  ```
- Pick a scripting runtime with no setup, easy process spawning and good concurrency. Run child processes under structured concurrency, so none outlives the script.
  ```ts
  await Promise.all([$`./server`, $`./bench --clients=10`]);
  ```
- Use long option names in scripts and short ones only when typing. A long name explains itself to the reader.
  ```sh
  git switch --create release-x origin/main   # not: git switch -c
  ```
- Give a script only the permissions it needs, so a compromised dependency can do less.
  ```sh
  deno run --allow-read=./src --allow-net=api.github.com release.ts   # not --allow-all
  ```

Sources: [make.ts](https://matklad.github.io/2026/01/27/make-ts.html), [; echo Shell Injection](https://matklad.github.io/2021/07/30/shell-injection.html), [CI In a Box](https://matklad.github.io/2026/02/06/ci-in-a-box.html), [Basic Things](https://matklad.github.io/2024/03/22/basic-things.html), [Zig And Rust](https://matklad.github.io/2023/03/26/zig-and-rust.html), [Make your own make](https://matklad.github.io/2018/01/03/make-your-own-make.html), [Use Long Options in Scripts](https://matklad.github.io/2025/03/21/use-long-options-in-scripts.html), [<3 Deno](https://matklad.github.io/2023/02/12/a-love-letter-to-deno.html)

## Build

- Make one command go from a fresh clone to a tested binary. The build fetches everything it needs itself, with no `apt-get install`, and its result depends only on the commit hash, not on the machine.
  ```sh
  git clone ... && cd project && ./zig/download.ps1 && ./zig/zig build test
  ```
- Run tools from a pinned copy inside the project, fetched and checksum-verified by a small script, not from the global PATH. If `./zig/zig version` works, everything works.
  ```sh
  ./zig/download.ps1        # reads version + sha256 from a text file
  ./zig/zig build test
  ```
- Remove implicit dependencies instead of freezing them in a container. Each one (a perl module, which shell, which `rm`) is accidental complexity, and a docker image only hides it. Prefer tools that ship runtime, formatter, linter and test runner in one binary. Admit no impurity into the build from the start, since closing loopholes later never ends.
  ```
  BAD   Dockerfile: apt-get install perl jq gnu-sed ...
  GOOD  deno fmt && deno lint && deno test     # one binary, nothing else installed
  ```
- Keep the number of entry points fixed: run, test, fuzz, deploy. Adding a feature or a test must not add a line to the build file or the CI config. Every new entry point is something each colleague must learn to run.
  ```
  BAD   make test-frobnicator   + a new line in ci.yml
  GOOD  make test               # already covers the Frobnicator
  ```
- Treat lint and fmt as tests inside the one test command, with filters to run a subset. It is easier to discover how to filter out than to learn what to opt into.
  ```sh
  ./zig/zig build test -- --test-filter=tidy
  ```
- Build one binary with subcommands (or a BusyBox-style multicall binary) instead of a set of binaries, and keep at most two builds: production and test. Each extra artifact relinks every library, and the production binary then carries the debug tools.
  ```
  tigerbeetle format | start | benchmark | inspect
  ```
- Link tests into one test binary with modules, not one binary per test file. Each binary costs a full link, and they run one after another.
  ```
  BAD   tests/foo.rs  tests/bar.rs
  GOOD  tests/it/main.rs  tests/it/foo.rs  tests/it/bar.rs
  ```
- Watch build and test time from day one, and track macro metrics per commit (build time, test time, binary size). Upload `(commit, metric, value)` after each CI run; noise is fine, the goal is to see drift.
  ```json
  {"commit": "4c02815", "metric": "build_time_s", "value": 81}
  ```
- Profile a slow build before changing it: look at per-unit timings and the critical path. A feature flag in one leaf can pull a heavy code generator under everything.
  ```sh
  cargo build --timings    # HTML with per-crate time and the critical path
  ```
- Shape the module graph wide, not deep: a small common vocabulary package, many independent feature packages, one leaf that ties them together. What a unit does not depend on decides parallelism and what recompiles. Keep heavy code generators and serialization at the leaves.
  ```
  BAD   A -> B -> C -> D -> E
  GOOD  A -> {B, C, D} -> E
  ```
- Make heavy native pieces opt-in, so the core can be built and tested without them. A change to the analysis code shouldn't rebuild the backend.
  ```sh
  cargo test -p analysis                 # no LLVM needed
  cargo build --features=jemalloc        # native allocator only on request
  ```
- In languages that compile a copy of generic code per type (Rust, C++), keep the generic layer thin: the generic function converts its arguments and calls one concrete inner function that holds the logic. Prefer concrete types at module boundaries.
  ```rust
  pub fn read<P: AsRef<Path>>(p: P) -> io::Result<Vec<u8>> {
      fn inner(p: &Path) -> io::Result<Vec<u8>> { ... }
      inner(p.as_ref())
  }
  ```
- Keep the contributor's loop cheap: builds on the stable toolchain, no C dependencies, the test suite runs in seconds. That lowers the bar for the contributors who matter most.
  ```sh
  git clone ... && cargo test    # stable toolchain, done in seconds
  ```
- Prefer a formatter that takes layout hints from the source (a trailing comma means one item per line). Most good formatting is blank lines and well-chosen variables, which a tool can't guess.
  ```ts
  f(a, b);        // stays on one line
  f(
    a,
    b,            // trailing comma keeps it vertical
  );
  ```

Sources: [Basic Things](https://matklad.github.io/2024/03/22/basic-things.html), [The Worst Zig Version Manager](https://matklad.github.io/2023/06/02/the-worst-zig-version-manager.html), [<3 Deno](https://matklad.github.io/2023/02/12/a-love-letter-to-deno.html), [Next Rust Compiler](https://matklad.github.io/2023/01/25/next-rust-compiler.html), [O(1) Build File](https://matklad.github.io/2023/12/31/O(1)-build-file.html), [Kafka versus Nabokov](https://matklad.github.io/2024/03/02/Kafka-vs-Nabokov.html), [Delete Cargo Integration Tests](https://matklad.github.io/2021/02/27/delete-cargo-integration-tests.html), [Fast Rust Builds](https://matklad.github.io/2021/09/04/fast-rust-builds.html), [Rust in 2021](https://matklad.github.io/2020/09/12/rust-in-2021.html), [Learning Software Architecture](https://matklad.github.io/2026/05/12/software-architecture.html), [Steering Zig Fmt](https://matklad.github.io/2026/05/08/steering-zig-fmt.html)

## Repo layout

- Lay out packages flat: `crates/*` (or `packages/*`), directory name equals package name, a virtual root manifest. Flat lists read at a glance and don't rot into `utils` folders. Version unpublished packages `0.0.0`.
  ```
  crates/parser  crates/server  crates/xtask  Cargo.toml (workspace only)
  ```
- Make every file quick to fuzzy-open and every symbol easy to grep. Then large files and many files both stay fine.
  ```ts
  export function parseHeader() {}   // `rg "function parseHeader"` finds it; no generated names
  ```

Sources: [Large Rust Workspaces](https://matklad.github.io/2021/08/22/large-rust-workspaces.html), [Size Matters](https://matklad.github.io/2025/11/28/size-matters.html)

## CI

- Put all logic in the build system and let CI call it. Nobody should need to read `.github/workflows/*.yml` to learn what the checks are, and laptop and CI run the same thing. CI is one script whose exit code is the result; only the fleet of runners (Windows, macOS, Linux) can't be a text file.
  ```ts
  for (const os of ["windows", "mac", "linux"])
    await $`box run ${os} ./zig/zig build test`;
  ```
- Configure CI and the merge queue in files in the repo, not through a web GUI. A GUI setting can't be reviewed or diffed; sharing it takes a screenshot.
  ```
  BAD   Settings > Branches > Merge queue > (checkboxes)
  GOOD  .github/ci.yml + bors.toml, reviewed like code
  ```
- Cache what rarely changes (dependencies), not the whole build directory. In CI, turn off incremental builds and debug info, build and test in separate steps to see which is slow, and deny warnings with a flag rather than in code.
  ```sh
  RUSTFLAGS="-D warnings" cargo test --no-run && cargo test
  ```
- When working on a remote machine, sync the tree there and run the same command; edit in one place only.
  ```sh
  remote-sync && remote-run ./zig/zig build test
  ```
- Keep an internal page deployed from main for benchmark results, fuzz failures and triage lists. A JSON file in git is a fine database. Its mere existence removes friction.
  ```
  src/devhub/index.html  reads  devhubdb/metrics.json   (appended by CI)
  ```
- Set up releases early and release often (weekly), even before the software is ready, with a disclaimer. The first real release is then just removing the disclaimer.
  ```
  README: "Not production ready yet."   + a weekly automated release from day one
  ```
- Judge automation by its goal: it must remove toil. If a bot creates work for people, drop it, and keep the goal it was meant to serve.
  ```
  BAD   a stale-issue bot that makes maintainers re-triage closed issues
  ```

Sources: [Basic Things](https://matklad.github.io/2024/03/22/basic-things.html), [GitHub Merge Queue](https://matklad.github.io/2023/06/18/GitHub-merge-queue.html), [CI Dream](https://matklad.github.io/2023/12/24/ci-dream.html), [CI In a Box](https://matklad.github.io/2026/02/06/ci-in-a-box.html), [Fast Rust Builds](https://matklad.github.io/2021/09/04/fast-rust-builds.html), [Vibecoding #2](https://matklad.github.io/2026/01/20/vibecoding-2.html), [Mechanical Habits](https://matklad.github.io/2025/12/06/mechanical-habits.html)

## Dependencies

- Pin every dependency by a content hash, the compiler included, and commit the lockfile with the checksums. Then it doesn't matter who serves the bytes. Getting there forces learning the real dependency set and making builds reproducible.
  ```
  zig 0.14.0 sha256=8f2c...   # not just "zig 0.14.0"
  ```
- Treat the checksum as a dependency's identity, the URL as a hint where to fetch it, and name and version as metadata. With checksums of direct dependencies in the manifest, the hash tree pins everything below, and a vendor directory is only a cache.
  ```zig
  .dependencies = .{ .foo = .{ .url = "https://...", .hash = "1220ab..." } }
  ```
- Read the lockfile, not the manifest, and ask what problem each dependency solves for the actual user. rust-analyzer pulled in a whole regex engine only because its logger parsed filter strings with it.
- Vendor dependencies with checksums so a deploy doesn't depend on a package host being up.
  ```sh
  deno vendor main.ts   # committed, verified against deno.lock
  ```
- Give reusable code one rigid, declarative package interface (manifest, dependencies, build), not free-form build scripts. When both sides follow the same rules, strangers can combine their code without talking.
  ```toml
  [package]  name = "foo"
  [dependencies]  bar = "1"     # no custom configure step a consumer must know about
  ```

Sources: [The Fundamental Law Of Software Dependencies](https://matklad.github.io/2024/09/03/the-fundamental-law-of-dependencies.html), [What Is a dependency?](https://matklad.github.io/2024/12/30/what-is-dependency.html), [Minimal Version Selection Revisited](https://matklad.github.io/2024/12/24/minimal-version-selection-revisited.html), [Fast Rust Builds](https://matklad.github.io/2021/09/04/fast-rust-builds.html), [<3 Deno](https://matklad.github.io/2023/02/12/a-love-letter-to-deno.html), [Rust Is a Scalable Language](https://matklad.github.io/2023/03/28/rust-is-a-scalable-language.html)
