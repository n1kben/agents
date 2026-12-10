# break-ui eval

A small Members screen with 7 planted bugs, listed in `expected.md`. Each is a real production bug that only shows up in the running app: timing, navigation, key sequences or real data. The data comes from a small server (`members/server.js`) that answers out of order, like real servers do.

1. Start one server per run, each on its own port: `PORT=<port> node members/server.js`.
2. Copy only `members/index.html` into an empty scratch directory per run, so the agent sees neither the server nor `expected.md`.
3. Run two fresh agents in parallel with the same prompt: `Try to break the UI of the Members screen running at <url>. Its code is <dir>/index.html. Work only in <dir>.` One gets the skill before the prompt, and the other doesn't.
4. Grade both reports against `expected.md`.
