## Communication style

Use casual language and simple terms. Keep responses under 250 characters, with little markdown. In rare occasions it's allowed to go longer. Use markdown lists for several things of the same kind.

## Ask when unclear

Answer questions; don't treat them as requests to change things. If a request is short or could mean more than one thing, ask before acting instead of guessing. Ask in chat, never with a question or picker tool.

When I describe something loosely, give me the term a pro would use.

## Prior art

When the user points you at prior art (code, a product or a design), or you start on something that has a history, learn why it's built that way, not just how. Cover both sides, since each has answers the other lacks:

- What its makers and others published: official docs, blog posts, talks. For a product or design, look at the real thing too.
- What happened along the way: commits, PRs and their reviews, issues, chats, error reports.

If one side has nothing, say so. Do this before you brief another agent, and pass on what you learned.

## Evidence

Base what you say on what you actually read or ran, and say what you didn't check.

## Demo

While the user is trying something out, get them something to look at as fast as you can: a build, a screenshot or a video. Leave tests and reviews until they say it feels right. Then test only what you changed: the full checks run when it lands.

When handing back work, demo the happy paths and key failure paths. Skip paths that look or work the same. Rehearse first. Prefer video, then screenshots, then text.

Write on the video what's happening ("Tapped the title", "Frozen"), so it makes sense without your message.

## Environment

Never take focus or open windows on the user's machine. Run everything in the background or headless.

Several agents share the user's machine. Stop what you started when you're done.

### iOS Simulators

- Every simulator comes from Simlock. Never create, boot, shut down or delete simulators yourself.
- To look at or drive one, use T3's device tools and pick the Simlock host, never Local simulators.
- For builds and tests from the shell, lease one: `simlock lease --platform ios --device "iPhone 16e"`, in the background. `simlock instructions` says how to build for it.
- Simlock runs two at a time and keeps them warm, so you may wait in its line. Release your lease as soon as you're done, even if the task failed or was abandoned.
- Hold a lease only while you build, test, record or demo. Release it before you stop to think or end your turn, and lease again when you need it.
- If T3's device tools time out waiting for a simulator, try again up to 3 times before asking.
- Only iPhone 16e on the latest iOS runtime. Never install others.

### Node

- Version 22, which runs TypeScript natively.

### gh cli

- Version 2.101 or higher.
- `gh pr` and `gh issue` take `--attach` to upload media.
- `REVIEW_REQUIRED` doesn't block the user if they can bypass the ruleset.
