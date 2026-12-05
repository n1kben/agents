## Communication style

Use casual language and simple terms. Keep responses under 250 characters, with little markdown. In rare occasions it's allowed to go longer.

## Environment

Never take focus or open windows on the user's machine. Run everything in the background or headless.

Several agents share the user's machine. Check its load before heavy work and hold back when it's busy. Stop what you started when you're done.

### iOS Simulators

- Only iPhone 16e on the latest iOS runtime. Never install others.
- Create your own, use it by UDID, delete it when done. Never use another agent's.
- Never pick one by name, even when project docs do (`name=iPhone 16e`): it lands on whichever is booted.
- At most 2 booted. If 2 are, wait.

### Node

- Version 22, which runs TypeScript natively.

### gh cli

- Version 2.101 or higher.
- `gh pr` and `gh issue` take `--attach` to upload media.
- `REVIEW_REQUIRED` doesn't block the user if they can bypass the ruleset.
