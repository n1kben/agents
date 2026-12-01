# Testing

The checks are the asset, and the code is fluid. Write tests so the implementation can be thrown away and the suite still holds.

## Test features, not code

- Test at the boundary: a library's public API, or what a user of an app sees. A good suite would still work if the implementation were swapped for an opaque one.
- Mock only IO and the clock, never your own code. Let a test run whatever code it naturally reaches.
- Send every test through one `check(input, expected)`. An API change then touches one function, and a new test is one line.
- Write the input and the expected result as data, in one compact text format.

Sources: [How to Test](https://matklad.github.io/2021/05/31/how-to-test.html), [Unit and Integration Tests](https://matklad.github.io/2022/07/04/unit-and-integration-tests.html), [Avoid Public Functions Calling Other Public Functions](https://matklad.github.io/2026/10/29/pub-calls-pub.html)

## Keep tests pure and fast

- Speed and flakiness come from IO, threads, time and processes, not from how much code runs. Keep logic free of IO, with data in and data out, and test it whole.
- Pass time, randomness and the environment in explicitly. Seed randomness from a constant so failures replay.
- Anything that starts background work needs a way to wait for it. Never sleep in a test.
- Show test durations, and fix flakes instead of rerunning them.

Sources: [How to Test](https://matklad.github.io/2021/05/31/how-to-test.html), [On Random Numbers](https://matklad.github.io/2023/01/04/on-random-numbers.html), [Vibe Coding Terminal Editor](https://matklad.github.io/2025/08/31/vibe-coding-terminal-editor.html), [Catch Flakes On Main](https://matklad.github.io/2026/05/14/catch-flakes-on-main.html)

## Generate the inputs

- Compare against an oracle, a slower and obviously correct implementation. If there is none, building one is part of the job.
- Enumerate every small input before sampling at random. Most bugs have a tiny reproducer.
- Sample from a small space, so duplicates and degenerate cases actually occur. Randomize which features each run uses, not just the values.
- Build random inputs from a finite stream of bytes, where running out counts as a pass. To shrink a failure, search for the shortest stream that still fails. A failure replays from its length and seed.
- Test concurrent code by stepping threads one at a time under a seeded scheduler, and compare with a sequential model.
- Keep a few hand-picked examples beside the generated tests. Something consistently wrong can pass a fuzzer.
- When a bug slips past the fuzzer, fix the fuzzer until it finds the bug, then fix the bug.

Sources: [Finding Bugs](https://matklad.github.io/2026/09/19/finding-bugs.html), [Generate All the Things](https://matklad.github.io/2021/11/07/generate-all-the-things.html), [Test Case Minimization](https://matklad.github.io/2026/04/20/test-case-minimization.html), [Properly Testing Concurrent Data Structures](https://matklad.github.io/2024/07/05/properly-testing-concurrent-data-structures.html), [Underusing Snapshot Testing](https://matklad.github.io/2025/04/15/underusing-snapshot-testing.html)

## Make expectations cheap to change

- Use snapshot tests for whatever can't be checked by a property: inline expected values, with a mode that rewrites them.
- When a test claims a branch did something, mark the branch in code and assert the test hit the mark. Otherwise it can pass for the wrong reason.

Sources: [Underusing Snapshot Testing](https://matklad.github.io/2025/04/15/underusing-snapshot-testing.html), [A Trick For Test Maintenance](https://matklad.github.io/2018/06/18/a-trick-for-test-maintenance.html)

## Checks that only tighten

- Anything that must stay true about the repo gets a test. Start it with a list of current violators that may only shrink.
- Commit the failing test before the fix. Pin known-wrong behavior with an assert and a TODO, instead of skipping the test.
- Run benchmarks and fuzzers as tiny tests in the normal suite, or they rot.

Sources: [Of Rats and Ratchets](https://matklad.github.io/2024/01/03/of-rats-and-ratchets.html), [Basic Things](https://matklad.github.io/2024/03/22/basic-things.html), [Git Things](https://matklad.github.io/2023/12/31/git-things.html)
