# Testability

Ask: can a test prove this works, the same way every run, without knowing its internals?

## Pass in nondeterminism

Why: tests repeat exactly, and simulation testing becomes possible.

- **Nondeterminism**
  - Breaks: flaky tests; works on my machine.
  - Probe: does this read the clock, randomness or environment directly?
  - Bad → good: `isExpired() { return Date.now() > this.at }` → `isExpired(now)`; deterministic simulation testing.
- **Hidden dependencies**
  - Breaks: a singleton or global reached from deep inside makes the code impossible to test alone.
  - Probe: what does this reach for that isn't passed in?
  - Bad → good: `Db.instance.query()` → `query(db)`; a forty-method interface → a two-method one the consumer defines.

## Test behavior at the highest seam

Why: internals can change without breaking tests, and timers make tests flaky.

- **Flaky tests**
  - Breaks: a test passes or fails depending on timing or what ran before it.
  - Probe: does this test sleep, or share state with others?
  - Bad → good: `await sleep(500)` → `await job.done`; testing a private helper → testing through the public API.
- **Hand-written expected values**
  - Breaks: tests are slow to write, so few get written; an intended change means hand-editing dozens of asserts.
  - Probe: when the output changes on purpose, who updates the expected value?
  - Bad → good: `expect(formatInvoice(x)).toBe("…")` typed by hand → `toMatchInlineSnapshot()` filled in by the runner, reviewed as a diff (expect tests).
  - Unless: the value is a rule you know before running the code, like a price or a status. Write that by hand.

## Let each test own its data

Why: tests run in parallel, and bugs that need existing data still show up.

- **Tests that wipe the DB**
  - Breaks: truncating between tests is slow, hides bugs that need existing data, and blocks parallel runs.
  - Probe: does any test assert on totals (`count == 1`) or need an empty table?
  - Bad → good: `TRUNCATE users; …; expect(count).toBe(1)` → create a user with a unique ID and check only that one.
