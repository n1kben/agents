# Operability

Ask: if this fails, would anyone find out, and could they tell why? A silent bug that writes bad data for a month turns a small mistake into a permanent one.

## Fail loudly

Why: problems show up where they happen, not a month later somewhere else.

- **Swallowed errors**
  - Breaks: a sync skips every record it can't parse; a job retries forever and tells nobody.
  - Probe: if this fails, who finds out, and when?
  - Bad → good: `try { sync(r) } catch {}` → let it throw, or return `Result` and handle it; retry forever → bounded retries, then alert.
- **Error masking**
  - Breaks: a failed fetch shows "No results", so an outage looks like a quiet day; a missing price becomes 0.
  - Probe: does this default or fallback hide a bug?
  - Bad → good: `price ?? 0` → `price` required, or absence with a reason; `catch { return [] }` → `catch (e) { log.warn("search failed", { q, e }); return [] }`.
  - Unless: the fallback is real product behavior. Then still record that it happened.
- **Missing assertions**
  - Breaks: corrupt state continues quietly and is found far away.
  - Probe: which invariants must hold here, and are they asserted?
  - Bad → good: trusting `sum(parts) === total` → `assert(sum(parts) === total)`, kept on in production (TigerStyle).
- **Misconfiguration**
  - Breaks: a missing or wrong env variable fails at the first request, not at startup.
  - Probe: what happens if this value is missing or malformed?
  - Bad → good: `process.env.API_URL` read where it's used → `Config.parse(process.env)` at startup, which crashes on a bad value.

## Log with context

Why: you can only fix what you can trace.

- **Missing context**
  - Breaks: "Failed to save" with no ID; a stack trace without the input; an error that can't be traced to its request or user.
  - Probe: can you follow one request across every service it touched?
  - Bad → good: `log.error("Failed to save")` → `log.error("save failed", { requestId, eventId, reason })`, with correlation IDs and tracing.
- **Alert fatigue**
  - Breaks: so many alerts fire that real ones get ignored.
  - Probe: does each alert mean a user is affected and someone must act?
  - Bad → good: alert on CPU above 80% → alert when the error-rate SLO is burning.

## Make deploys reversible

Why: a deploy you can roll back is a mistake you can undo.

- **Irreversible deploys**
  - Breaks: a bad release can only be fixed by shipping forward.
  - Probe: how do you turn this off without a deploy?
  - Bad → good: new code replaces old on deploy → ship behind a feature flag, or run old and new side by side (Carmack), with rollback ready.
- **Environment drift**
  - Breaks: it works in staging and fails in production.
  - Probe: what differs between dev, staging and production?
  - Bad → good: each environment built its own way → the same image everywhere, with only config differing.
