# Checks

Set up the checks the stakes call for, so agents can prove their own work.

- Commands: one command each for lint, format, type checks and tests, the same locally and in CI. Fix any that fail or never run. Put them in the README; it's the most useful line for an agent.
- Rules: turn each rule with no exceptions into a check, hook or permission, not prose. Copy the encode-lessons bundled lint rules that fit.
- Proof: how an agent starts the app from empty, tells it's usable, uses it like a user and keeps the evidence. Which tests the user trusts, and how they check a change themselves. Whether two copies can run side by side, and which processes are heavy.

Prove each new check fails on a real mistake before keeping it.

On a rerun, run every recorded command. Fix what drifted, and report a failure in the product as a bug instead of loosening the check.
