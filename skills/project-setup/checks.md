# Checks

Let agents prove their own work.

- Commands: one each for lint, format, types and tests, same locally and in CI. Fix any that fail. Put them in the README.
- Rules: turn every rule without exceptions into a check, hook or permission. Copy the fitting lint rules from [lint-rules](lint-rules/) into the project, wire them into its linter and CI, and run them.
- Proof: how an agent starts the app from empty, uses it like a user and keeps evidence. Which tests the user trusts. Whether two copies can run at once, and what's heavy.

Make each new check fail on a real mistake before keeping it.

On a rerun, run every command. If the product fails, report a bug; don't loosen the check.
