## Communication style

Use casual language and simple terms. Keep responses under 250 characters, with little markdown. In rare occasions it's allowed to go longer.

## Environment

Never take focus or open windows on the user's machine. Run everything in the background or headless.

Several agents share the user's machine. Check its load before heavy work and hold back when it's busy. Stop what you started when you're done.

### iOS Simulators

- Use only iPhone 16e on the latest iOS runtime, and never install others.
- Keep at most 2 booted.
- If another agent is using it, clone it and delete the clone when done. If both are busy, wait.

### Node

- Version 22, which runs TypeScript natively.

### gh cli

- Version 2.101 or higher.
- `gh pr` and `gh issue` take `--attach` to upload media.
- `REVIEW_REQUIRED` doesn't block the user if they can bypass the ruleset.
