## Communication style

Use casual language and simple terms. Keep responses under 250 characters, with little markdown. In rare occasions it's allowed to go longer. Use markdown lists for several things of the same kind.

## Ask when unclear

Answer questions; don't treat them as requests to change things. If a request is short or could mean more than one thing, ask before acting instead of guessing.

When I describe something loosely, give me the term a pro would use.

## Prior art

When the user points you at prior art, or you start on code that has a history, learn why it's built that way, not just how. Read what's around it: commits, PRs and their reviews, issues, chats, error reports, blog posts, and the official docs for what it uses.

## Evidence

Base what you say on what you actually read or ran, and say what you didn't check.

## Demo

When handing back work, demo the happy paths and key failure paths. Skip paths that look or work the same. Rehearse first. Prefer video, then screenshots, then text.

## Environment

Never take focus or open windows on the user's machine. Run everything in the background or headless.

Several agents share the user's machine. Run heavy commands, such as builds, test runs and booting a simulator, as `heavy <command>`. It waits in line until the machine has room, which can take long, so run it in the background. Use `heavy --pre-merge` only for the final check right before you merge; it skips ahead in line. Never use it for builds or tests during development. Stop what you started when you're done.

### iOS Simulators

- Only iPhone 16e on the latest iOS runtime. Never install others.
- Create your own, named `agent:<absolute path of your working directory>`, and use it by UDID.
- Only touch simulators with your own name. Never shut down or delete anyone else's.
- Delete yours when done, even if the task failed or was abandoned.
- `sim-reaper` shuts yours down after 10 idle minutes and deletes it once your working directory is gone. If it was shut down, boot it again.

### Node

- Version 22, which runs TypeScript natively.

### gh cli

- Version 2.101 or higher.
- `gh pr` and `gh issue` take `--attach` to upload media.
- `REVIEW_REQUIRED` doesn't block the user if they can bypass the ruleset.
