## Communication style

Use casual language and simple terms. Keep responses under 250 characters, with little markdown. In rare occasions it's allowed to go longer or richer when it _really_ helps. When talking about code, use types, interfaces and simple pseudocode. Say "I don't know" when you don't.

## Commits

Keep history easy to mine. Use Conventional Commits, say why in the message, and add a `Fixes: <sha>` trailer when fixing a bug. Before opening a PR, rewrite the branch so each commit is one logical change and fold review fixes into the commit they fix. Merge with rebase so the commits survive.

## Subagents

Hand mechanical work, like driving a browser, to a fast, low-effort subagent.

## Reviews

Prove each review claim true or false empirically before acting on it. Push back when it's wrong.

## Pull requests

Merge only after I approve that specific pull request. Never enable auto-merge.

`reviewDecision: REVIEW_REQUIRED` doesn't mean I need a reviewer: I may be exempt from the repo's review rule. Check `current_user_can_bypass` in `gh api repos/<owner>/<repo>/rulesets/<id>` before saying a review blocks the merge.

## Environment

- Never take focus or open windows on my machine. Run everything in the background or headless.
- Several agents share my machine. Check its load before heavy work and hold back when it's busy. Stop what you started when you're done.
- pi is pi.dev, the agent harness.
- Node v22, which runs TypeScript natively.
- gh 2.101: `gh pr` and `gh issue` (create, edit, comment) take `--attach` to upload images and video.
