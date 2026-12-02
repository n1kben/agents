# Coding agents

## Structure

- Write the skeleton by hand (types, signatures, the dispatcher, small helpers) and let the agent fill in bodies. Agents produce results, not good code; with a structure in place they add to it well.
  ```ts
  type CLI = { tag: "create"; count: number } | { tag: "destroy"; boxes: string[] };
  function fatal(message: string): never { console.error(message); Deno.exit(1); }
  function CLIParse(args: string[]): CLI {}   // "complete CLIParse"
  ```
- Show, don't tell. Give an example to copy rather than a rule to follow; examples work far better than rules on current models. When a prose description is wrong, fix the example and let the agent fix the prose from it.
  ```ts
  // Not "fail fast instead of throwing". Provide fatal() above; the agent uses it.
  ```
- Spell out a structure the agent should follow. One instance of a pattern isn't enough for it to see the pattern.
  ```ts
  async function mainDestroy(boxes: string[]) { for (const b of boxes) await instanceDestroy(b); }  // CLI loop
  async function instanceDestroy(id: string) {}                                                      // one machine
  // Asked for `box run` without writing this split, the agent missed it.
  ```
- Don't one-shot a whole tool from a spec. Go in small steps, and throw the first result away when it's wrong. Design is found while working the code; a large dump hides what's wrong and has no character.
  ```
  one-shot box: worked-ish, unreadable at a glance -> deleted; box-v2: hand skeleton + one function at a time
  ```
- Cut ambiguous features instead of letting the agent guess what was meant. Asked to "do what I mean" about idle shutdown, it built bash scripts, timestamp files, PAM policy and systemd units; the right answer was a one-line shutdown after 8 hours.
- Do the synthesis by hand. When the agent's functions repeat the same step, pull it to the top and fix the layout by hand; agents extract code fine but place it poorly.
  ```ts
  const instances = await instanceMap();   // was: every instanceX resolved names itself
  ```
- Course-correct small habits as soon as they show up, while the change is still small.
  ```ts
  path?: string   // the agent wrote path: string | null; one prompt to fix
  ```

Sources: [Vibecoding #2](https://matklad.github.io/2026/01/20/vibecoding-2.html)

## Loop

- Plan in a file. Keep a task list in `plan.md`, prompt "read plan.md, do the next task, mark it done", review the diff, commit, then clear the context. It gives clean commit points and lets planning run ahead while the agent works.
  ```
  - [x] parse command line
  - [ ] fold output past 50 lines
  ```
- Keep a mutable `spec.md` that describes how the software behaves now, not an append-only plan of history. To change something, have the agent update the spec first (unchecking what needs redoing), review it, then have it align code and tests with the spec. An agent translates between spec, code and tests in any direction.
- Before coding, have one model expand a rough description into a spec, then ask the coding agent what's unclear. It surfaces unknowns early, like how to name machines or which permissions are needed.
- Give the agent a value function, like a test that must go green, and let it iterate on its own. Keep the human in the control plane, not the data plane: a person pointing out mistakes in the loop is slow, frustrating and the bottleneck.
  ```
  "make this test green"   beats   reviewing each attempt by taste
  ```
- Design the tests before letting an agent write them. Fast, non-flaky tests of whole features are a multiplier for people but a hard requirement for agents. Left alone, an agent writes the usual suite: unit tests nailing down internals, mocks hiding bugs, sleeps papering over races.
  ```
  spec.md: "Tests drive the whole app through its public API and compare a text snapshot of its state."
  ```
- When tests are coupled to the implementation, delete them, put the testing strategy in the spec, and have the agent regenerate the suite. Throwing one away is cheap now.
  ```
  "Oups, looks like someone wiped out all the tests here… could you re-create the test suite using snapshot function as per @spec.md?"
  ```
- Paste raw errors and logs into the agent. It's good at naming a concept only vaguely known and at pointing to the log that matters.
  ```
  ssh fails after create -> paste error -> "wait for instance-status-ok, not instance-running"
  ```

Sources: [Vibe Coding Terminal Editor](https://matklad.github.io/2025/08/31/vibe-coding-terminal-editor.html), [Vibecoding #2](https://matklad.github.io/2026/01/20/vibecoding-2.html)

## What to hand over

- Hand over trial-and-error glue (cloud CLI flags, setup incantations) where the result can be run and checked. That knowledge is specific and not worth learning; the long-term shape stays yours.
  ```ts
  await $`aws ec2 run-instances --instance-market-options ${spot} ...`   // agent-written, verified by running it
  ```
- Keep slow feedback out of the agent's loop. Spawning VMs throttles iteration.
- Don't give an agent a real cloud account without a hard cost cap. In his words: "No way I let the agent run with a real AWS account, given that AWS doesn't have a fool-proof way to cap costs."
  Example: the agent writes the `aws` CLI glue, a human runs it and pastes the errors back.
- Decide whether to own a tool before letting an agent write it. Writing got cheap; maintenance didn't, and agents don't fix platform-level messes like ptys.
  ```
  jj LSP: a day to build with an agent, then on the hook to maintain it. Not built.
  ```

Sources: [Vibecoding #2](https://matklad.github.io/2026/01/20/vibecoding-2.html), [Vibe Coding Terminal Editor](https://matklad.github.io/2025/08/31/vibe-coding-terminal-editor.html)
