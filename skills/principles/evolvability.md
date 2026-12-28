# Evolvability

Ask: what else must change when this does, and who depends on it that I can't update?

## Do less

Why: every line has to be read, tested and kept working, and what isn't built never does.

- **Speculative generality** (YAGNI)
  - Breaks: a config option nobody sets; error handling for a state that can't happen; API fields for a need nobody has yet.
  - Probe: who needs this today?
  - Bad → good: `export(format: "csv" | "pdf" | "xml")` with only CSV used → `exportCsv()`.
- **Reinventing the wheel**
  - Breaks: two versions of the same thing that drift apart.
  - Probe: does the codebase, standard library, platform or an installed dependency already do this?
  - Bad → good: a date picker library → `<input type="date">`; a second `retry()` helper → the one already in the repo.
- **Patching the symptom**
  - Breaks: the next agent copies the workaround, and it spreads.
  - Probe: is this the cause, or where the symptom showed up?
  - Bad → good: `if (user == null) return` at one call site → `findUser` that can't return null; `setTimeout` around a race → fixed order.
- **Single-use helpers**
  - Breaks: readers jump through `handle → prepare → normalize → save`, each called once, to see what happens and what state changes.
  - Probe: how many callers does this function have?
  - Bad → good: four one-caller functions → one function that reads top to bottom, with a comment per step (Carmack).
  - Unless: the name says something the body can't (see Unclear intent), or it's pure and tested alone.

## Decide later

Why: early on you know the least, and the working version will tell you more than any guess.

- **Wrong abstraction**
  - Breaks: every change has to work around the other case.
  - Probe: do these pieces actually change together?
  - Bad → good: `exportCsv(isPdf)` → `exportCsv()` and `exportPdf()`, merged only once they've proven the same (Metz, rule of three).
- **Premature infrastructure**
  - Breaks: something easy to add and hard to remove, before anything needed it.
  - Probe: what actually hurts without it?
  - Bad → good: Postgres plus Redis for 200 rows → SQLite, no cache.
- **Premature distribution**
  - Breaks: every change has to think about ordering, retries and half-finished work.
  - Probe: does this need to be async, eventually consistent or a separate service yet?
  - Bad → good: a background job for 50ms of work → an inline call in the same transaction.

## Keep each change local

Why: a change you can make and test in one place is one you can trust.

- **Connascence** (coupling)
  - Breaks: changing one thing forces changes elsewhere.
  - Probe: if this changes, what else must change?
  - Bad → good: `createUser("Ann", true, 3)` → `createUser({ name, isAdmin, level })`; a shallow wrapper → a deep module (Ousterhout).
- **Shotgun surgery** / divergent change
  - Breaks: adding one payment method touches eight files; one file changes for eight reasons.
  - Probe: how many files does one new case touch?
  - Bad → good: `types.ts`, `utils.ts`, `hooks.ts`, `constants.ts` → `checkout/` with its code and tests together.
- **Over-exporting**
  - Breaks: someone depends on it, so it can't change freely.
  - Probe: does anything outside actually need this?
  - Bad → good: `index.ts` re-exporting a whole folder → export only what callers use.
- **Midlayer**
  - Breaks: the first caller that doesn't fit the midlayer's fixed steps can't be served; plugins that reach into a host's internals freeze it.
  - Probe: does your code call theirs, or theirs call yours?
  - Bad → good: a framework every caller goes through → helper functions callers opt into; plugins with a small declared surface.
- **Feature envy** and data clumps
  - Breaks: a method mostly uses another object's fields; the same values always travel together.
  - Probe: whose data does this method really use?
  - Bad → good: `fn(start, end, timezone)` → `fn(range: DateRange)`; the method moves to the data it uses.
- **Temporal decomposition**
  - Breaks: code split by order of steps, so each piece needs the same knowledge.
  - Probe: does each piece own a secret, or do they all know the same thing?
  - Bad → good: `read()`, `parse()`, `write()` all knowing the format → one module that owns the format (Split Phase only when each phase owns a secret).
- **Over-wide inputs**
  - Breaks: callers have to build more than the function uses, and tests need full contexts.
  - Probe: which of these inputs are actually used?
  - Bad → good: `sendInvoice(ctx)` → `sendInvoice(email, name)`.
- **Unclear intent**
  - Breaks: readers need a comment or the body to know what a call does.
  - Probe: does the name say what it does?
  - Bad → good: `// apply discount` above five lines → `applyDiscount(order)`.

## Push decisions and effects up

Why: one decision instead of scattered ones, and the code below is pure and simple to test.

- **Decisions in leaves**
  - Breaks: the same condition is checked deep and often, through flags, repeated checks or type switches.
  - Probe: is this decided once near the top, or again and again below?
  - Bad → good: `save()` that checks `isAdmin` and calls the DB → a pure `plan(order)` with the IO around it (functional core, imperative shell; impureim sandwich).

## Shape interfaces around the domain

Why: the interface stays stable while what's behind it changes.

- **Leaky abstraction**
  - Breaks: storage can't change without breaking clients.
  - Probe: would this shape change if the storage changed?
  - Bad → good: `item: OrderItem | PurchaseOrderItem` → `deliveries: [...]`, `pickups: [...]`.
- **Law of Demeter violations**
  - Breaks: clients break when the model behind changes, and need hidden knowledge to find a fact.
  - Probe: does the client walk through nesting to find a fact?
  - Bad → good: `purchaseOrder.prospect.consignment` → `isConsignment` on what the client already has; nested graphs → IDs for links and writes.
- **Breaking the ubiquitous language**
  - Breaks: every made-up word has to be translated in someone's head.
  - Probe: would the team use this word?
  - Bad → good: `leg`, `completedAt` → `delivery`, `doneAt`, matching what the team says.

## Change without breaking

Why: clients, stored data and running instances you can't update keep working, and a rollback can't undo a break.

- **Closed shapes**
  - Breaks: there's nowhere to add a field; a client crashes on an enum value it hasn't seen; every new case needs a migration.
  - Probe: can this grow without breaking anyone?
  - Bad → good: `GET /items → [...]` → `{ items: [...], nextCursor }`; `switch` that throws on unknown → a default branch for unknown values; a column per proof kind → a `proofs` table with a `kind` column.
- **Breaking changes in place**
  - Breaks: a renamed JSON field; a timestamp that switches from seconds to milliseconds.
  - Probe: does this work for clients that haven't updated?
  - Bad → good: rename `name` to `fullName` → add `fullName`, move clients over, then remove `name` (expand and contract, Fowler's Parallel Change).
  - Unless: every caller is in one repo. Then migrate them all in the same change.
- **Breaking schema changes**
  - Breaks: old records in a new format; a renamed enum value stored in the DB.
  - Probe: can new code read every old record, and old code every new one?
  - Bad → good: backfill every row for a new `return_order_id` → derive it for old rows, store it for new ones; strict parsing in middlemen → loose storage and transport, strict parsing where the data is used (Goedecke, kentonv).
- **Version skew**
  - Breaks: old and new instances run side by side and disagree; a tab opened before a deploy calls an API that changed.
  - Probe: does this work with N-1 and N running at the same time?
  - Bad → good: deploy writers first → deploy tolerant readers first; a stale tab that errors → detect the new version and prompt to reload.
- **Migrations coupled to deploys**
  - Breaks: the old code can't run against the migrated schema.
  - Probe: can N-1 run against this migration?
  - Bad → good: `RENAME COLUMN` in one deploy → add the new column, deploy, then drop the old.
- **Contract drift**
  - Breaks: two services disagree on a payload and fail at runtime.
  - Probe: where is this contract written down, and what checks it?
  - Bad → good: hand-written client types → types generated from OpenAPI or protobuf; consumer-driven contract tests.
- **Hyrum's Law**
  - Breaks: someone depends on your sort order, timing or error text.
  - Probe: what observable behavior isn't in the contract?
  - Bad → good: errors with free-text messages clients parse → stable error codes, a small observable surface.
- **Dependency rot**
  - Breaks: a year-old dependency needs a big, risky upgrade.
  - Probe: when was this last upgraded?
  - Bad → good: one big upgrade a year → small upgrades often, with a lockfile and semver.
