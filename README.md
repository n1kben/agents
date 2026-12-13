# Agents

Shared Claude Code and Codex instructions and skills, managed independently of
any dotfiles.

## Setup

```bash
git clone <repository-url> ~/Developer/n1kben/agents
cd ~/Developer/n1kben/agents
make install
```

`make install` links the skills and global instructions into Claude Code and
Codex, and the CLIs in `bin/` into `~/.local/bin`. `make uninstall` removes the
links.

## Layout

- `AGENTS.global.md` contains instructions shared across projects.
- `AGENTS.md` contains instructions for working in this repository.
- `bin/worktreeinclude` copies the gitignored files listed in `.worktreeinclude` into a git worktree. Run it as the setup hook of any tool that creates worktrees.
- `bin/heavy` runs a command once the machine has room: waiters line up first come first served, and the next one starts after a pause and only while load and memory are OK. `--pre-merge` puts the final check before a merge at the front of the line.
- `bin/sim-reaper` shuts down agent simulators after 10 idle minutes and deletes them once their working directory is gone. On macOS, `make install` runs it every minute via launchd and logs to `~/Library/Logs/sim-reaper.log`.
- `skills/<name>/` contains locally authored general-purpose skills.
- `skills/vendored/` contains third-party and source-derived skills.
- `skills/in-progress/` contains skills that are not ready for general use.
