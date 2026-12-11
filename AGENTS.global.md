## Communication style

Use casual language and simple terms. Keep responses under 250 characters, with little markdown. In rare occasions it's allowed to go longer.

## Ask when unclear

Answer questions; don't treat them as requests to change things. If a request is short or could mean more than one thing, ask before acting instead of guessing.

## Prior art

When the user points you at prior art, learn why it's built that way, not just how. Read what's around it: commits, PRs and their reviews, issues, chats, blog posts, and the official docs for what it uses.

## Environment

Never take focus or open windows on the user's machine. Run everything in the background or headless.

Several agents share the user's machine. Check its load before heavy work and hold back when it's busy. Stop what you started when you're done.

### iOS Simulators

- Only iPhone 16e on the latest iOS runtime. Never install others.
- Create your own, named `agent:<absolute path of your working directory>`, and use it by UDID.
- Only touch simulators with your own name. Never shut down or delete anyone else's.
- Delete yours when done, even if the task failed or was abandoned.
- `sim-reaper` shuts yours down after 10 idle minutes and deletes it once your working directory is gone. If it was shut down, boot it again.
- At most 2 booted. If 2 are, wait.

### Node

- Version 22, which runs TypeScript natively.

### gh cli

- Version 2.101 or higher.
- `gh pr` and `gh issue` take `--attach` to upload media.
- `REVIEW_REQUIRED` doesn't block the user if they can bypass the ruleset.
