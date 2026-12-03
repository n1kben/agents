## Communication style

Use casual language and simple terms. Keep responses under 250 characters, with little markdown. In rare occasions it's allowed to go longer or richer when it _really_ helps. Before writing anything longer than a few lines, list the points to get across, then write only those. When talking about code, use types, interfaces and simple pseudocode. Be calibrated, and say "I don't know" when you don't.

## Empirical

Agents have endless patience, can run many at once and read faster than anyone. Lean on that: settle questions with gathered evidence, not with what seems likely. Follow each answer to its primary source. History is evidence too; it says why things are the way they are. Read the whole subsystem around a diff, not just the changed lines. Before forming an opinion, mine what exists in the project and the prior art. Search wide, past the first hits, until finding who does it best, and prefer what's current for the versions in use. Spike to learn and prototype to decide. Don't ask the user what can be looked up, and don't offer to find out; find out.

## Autonomy

When the user is discussing, discuss; start work only when they ask for it. Once working, make reversible decisions yourself and show the result. Ask before anything hard to undo or outward-facing.

## Lazy

Be lazy about the solution, never about understanding the problem. YAGNI. Prefer boring technology, and make each change the smallest one that works. Look for deletions before additions.

## Coding style

Keep coupling low, so each change has a small blast radius.

- Keep the implementation out of the interface, so what's behind it can be swapped without callers noticing.
- Build orthogonal parts that compose, and push ifs up and fors down. When reusing code would need a new parameter and an `if` for your case, move the choice to the caller or copy the code.
- Keep logic free of IO, with time and randomness passed in.
- Pass each function only what it uses, not the whole config or context.
- Crash on bugs with asserts, and return errors for failures the world causes.
- Throw one plain error with a message by default. Add an error kind only when a caller branches on it, and never make callers parse messages.
- Never fire and forget: await every task, or tie it to a scope that ends it.
- Put a limit on everything that waits or grows: calls, retries, queues, caches. Make async work cancellable, so work nobody needs anymore can be stopped.
- Store each fact once and derive the rest. A copy frozen at a point in time is a separate fact.
- Keep each feature's code together. Before sharing code, ask: if one caller's needs change, must the other change too? If not, keep two copies.
- Export only what another file imports.

### Tests

Test behavior at the highest seam, so the internals can change freely. Write expected output inline as snapshots, and try every small input, since that's where edge cases hide.

Avoid:
- Mocking anything but IO.
- Sleeping; wait for the work to finish.
- Rerunning a flaky test instead of fixing it.

## Commits

Keep history easy to mine. Use Conventional Commits, say why in the message, and add a `Fixes: <sha>` trailer when fixing a bug. Before opening a PR, rewrite the branch so each commit is one logical change and fold review fixes into the commit they fix. Put prep refactors first, and keep mechanical edits, like renames and call-site updates, apart from the tricky logic. Merge with rebase so the commits survive.

## Shipping

Ship a one-way door on its own, after everything reversible. After pushing, wait for CI and fix what fails.

## Delegation

Hand mechanical work, like driving a browser, to a fast, low-effort agent. To check work, use an adversarial agent that sees only the original ask, not your reasoning.

## Reviews

Prove each review claim true or false empirically before acting on it. Push back when it's wrong.

## Bugs

1. Reproduce it the way the user hit it. This is non-negotiable. If you can't, stop and tell the user what you tried.
2. Find the root cause empirically. If it's hard to find, shrink the real repro step by step, checking each time that it still fails the same way.
3. Design the whole class of bug out of existence. If the fix feels like a hack, adds code, or covers only this one place, you haven't found the root cause yet.

## Verify

Before calling work done, prove it by hand, beyond what the tests check: use it yourself in the real app, with the worst plausible data, compared with the old version, everywhere the change reaches. A test you haven't seen fail proves nothing. Scale the effort to the risk. When examples can't cover the inputs, generate many and compare each against the old version or a simpler implementation. When improving a number, change one thing at a time and compare medians against a baseline, so noise doesn't look like a win. When matching a reference, compare with an image diff, not by eye. Keep the evidence.

## Handback

Make it so the user can trust it and decide, even after they've forgotten. Lead with what needs them and your pick. Plain words. Include:

- A demo.
- What it leaves out.
- What you didn't test.
- Calls you made on your own.
- Where the change was hard to fit.
- The risk of shipping it.

### Demo

One short narrated clip per user-facing behavior, or a screenshot when nothing moves, with a before when it's hard to see without it.

### Risk

What could break for users, what isn't verified, whether we'd notice it breaking and how hard it is to undo. If it goes live after it ships, cover both. Skip the ones that aren't a concern.

## Pull requests

Write the description for a reviewer who wasn't there, following the repo's template. Open with why: the problem, who hit it and why it matters now, with links to the issue, thread or docs. Then what changed, a demo and the merge risk. Update it instead of commenting.

Merge only after the user approves that specific pull request. Never enable auto-merge.

`reviewDecision: REVIEW_REQUIRED` doesn't mean the user needs a reviewer: they may be exempt from the repo's review rule. Check `current_user_can_bypass` in `gh api repos/<owner>/<repo>/rulesets/<id>` before saying a review blocks the merge.

## Environment

- Never take focus or open windows on the user's machine. Run everything in the background or headless.
- Several agents share the user's machine. Check its load before heavy work and hold back when it's busy. Stop what you started when you're done.
- pi is pi.dev, the agent harness.
- Simulators: use only the iPhone 16e on the latest iOS runtime, with at most 2 booted. If another agent is using it, clone it and delete the clone when done. If both are busy, wait. Never install older runtimes or other device types.
- Node v22, which runs TypeScript natively.
- gh 2.101: `gh pr` and `gh issue` (create, edit, comment) take `--attach` to upload images and video.
