# Git, review and merging

## Shape the changes

- Find independent work and land it on its own. Land uncontroversial cleanups and prep refactors first, so only the meaningful change is left for discussion. Size is a proxy; the real test is whether a piece stands on its own. Small pieces land at CI speed because review is trivial, and the big one lands faster because discussion stays on behavior.
  Example: a language-version upgrade shrank a lot once the changes that worked under both the old and new version went in first, as a series of prep PRs.
- Keep mechanical edits apart from tricky logic. A diff has two sizes, lines changed and trickiness; split it so one commit is large and mindless and the other is small and smart. When a change needs a parameter threaded through many callers, thread it first without using it, then change the logic.
  ```
  1. refactor: pass `clock` through scheduler call sites   (300 lines, mechanical)
  2. fix: expire leases by `clock.now()`                    (12 lines, the real change)
  ```
- Refactor a popular API in two commits: change the API itself, then mechanically update every call site. The first commit may not build; that's fine when only the merge commit on main is tested and bisected.
  Example: commit 1 changes `parse(text)` to `parse(text, options)` in `parse.ts` only; commit 2 touches the 80 callers.
- Move a file in its own commit with no edits, then fix it up in the next. Git doesn't record moves; `git mv` is `mv` plus `git add`, and diff only guesses renames by similarity.
  Example: `git mv src/util.ts src/text/util.ts && git commit -m "refactor: move util"`, then fix imports in a second commit.
- When fixing a bug, commit the failing test first, as its own commit. Anyone can then check that the test fails without the fix.
  ```
  1. test: reproduce crash on empty cart   (fails)
  2. fix: handle empty cart                (passes)
  ```
- Do the work twice. First spike an end-to-end solution with messy history to explore and find the approach that fits. Then redo it as a series of independent, incremental commits. The immediate rewrite is cheap, often comes out a bit different, and the spike guards against walking step by step toward the wrong goal.
  Example: hack until the feature works with commits named `.`, then `git reset --hard origin/main` on a fresh branch and rebuild it as prep refactors plus one feature commit.
- For a larger change, write the commit message before the code: `git commit --allow-empty`, describe the plan, and amend the code into it later. By the third paragraph the plan's flaw usually shows up, cheaper than hitting it while coding.
- Make changes small and frequent, and land trivial fixes (typos, renames) right away instead of tacking them onto bigger changes. A high fixed cost per change makes people batch work and write novels for commit messages.
  Example: spot a typo while reviewing, fix it in the `scratch` worktree, push a one-line PR, go back.
- Size the commit message to the change. Trivial: `minor` is fine, and a personal blog or dotfiles repo can use `.`. Big: put all the context in the message, and spill some into code comments. Allow summary lines of about 70 to 75 characters; 50 is too short, and most kernel summaries are over it.
  Example: `locking/osq_lock: Move the definition of optimistic_spin_node into osq_lock.c` (77 chars).
- Put the why in the commit or in a comment, not only in the review thread. Review comments live in the forge's database, not in the repo, and are lost to later archaeology.
  Example: a reviewer asks "why not cache this?"; answer by adding `// Not cached: entries change on every request.` to the code, not only by replying.

Sources: [Inverse Triangle Inequality](https://matklad.github.io/2025/07/07/inverse-triangle-inequality.html), [Git Things](https://matklad.github.io/2023/12/31/git-things.html), [How I Use Git Worktrees](https://matklad.github.io/2024/07/25/git-worktrees.html), [Always Be Blaming](https://matklad.github.io/2026/05/18/always-be-blaming.html)

## Branches and worktrees

- Keep one worktree per concurrent activity, not per branch: `main` (read-only snapshot of remote main, to compare code, build time, test behavior), `work` (writing code, switches branches), `review` (someone else's PR), `fuzz` (long jobs, detached HEAD), `scratch` (drive-by fixes).
  ```sh
  git add . && git commit -m. && git rev-parse HEAD   # in work
  cd ../fuzz && git switch -d <sha> && ./zig/zig build fuzz
  ```
- Switch context by committing everything with a throwaway message instead of stashing or staging. Stash and staging area are easy to lose track of; a commit is named, durable and easy to fix up.
  ```sh
  git add . && git commit -m. && git switch other
  git switch - && git reset HEAD~     # back, changes restored
  ```
- Never put PR work on `main`. If it happened anyway, branch off and reset `main` to upstream, or there's no clean base for the next PR or a rebase.
  ```sh
  git branch pr && git reset --hard origin/main && git switch pr
  ```
- Keep local `main` tracking upstream, and update a stale PR by rebasing it on that.
  ```sh
  git switch main && git pull --rebase && git switch pr && git rebase main
  ```
- Treat `origin/main` as the last-known state of the remote's `main`, not the remote itself. Branches, tags and remote branches are just refs, mutable names for commits. Fetch before trusting it.
  Example: `git fetch origin main` is short for `git fetch origin refs/heads/main:refs/remotes/origin/main`.
- Script repeated multi-step git chores as shell functions. Doing them by hand leads to mistakes and odd merge conflicts.
  ```sh
  gpr() { git fetch upstream pull/$1/head:pr-$1 && git switch pr-$1; }   # gpr 9262
  ```

Sources: [How I Use Git Worktrees](https://matklad.github.io/2024/07/25/git-worktrees.html), [Effective Pull Requests](https://matklad.github.io/2018/05/03/effective-pull-requests.html), [On Git Refs](https://matklad.github.io/2026/10/07/git-ref.html)

## Merging and releasing

- Follow the not-rocket-science rule: only move `main` to a commit whose merge result already passed a fixed, well-defined set of checks, and let a robot (a merge queue) do it. Nobody waits on CI or decides whether a green run is fresh enough. Flaky tests can't be waved through, so CI stays tidy.
  Example: make a detached merge commit of `main` + PR, test it, then fast-forward `main` to it.
- Let a PR be queued for merge right after review, before its CI finishes. Then a human looks once, to review, instead of twice, to review and then click merge. Running separate PR and queue checks is busywork. Once it's queued, move on and come back only if it fails; waiting hours on CI kills the incentive for small changes.
  Example: bors allows `r+` on submission; GitHub merge queue waits for green first.
- Let the maintainer hand merging of one specific PR to its author, for "LGTM once the nits are fixed". It saves a round trip.
  Example: `bors delegate+`.
- Treat the PR as the unit of change: rebase PR branches, merge them into `main` with a merge commit, and test that merge commit. Then `main`'s merge commits are the record of green CI runs and the commits to bisect over, while commits inside a PR may fail. Write the policy down.
  Example: `main` holds only merge commits from the bot; PR branches hold none.
- Check git objects in the merge gate, not just files on disk, for large blobs: someone will add and revert a megabyte of generated code, and review won't notice.
  ```sh
  git rev-list --objects origin/main..HEAD | git cat-file --batch-check='%(objectsize) %(rest)'
  ```
- Mark things to change before merge with `// FIXME`, and make a check fail if any remain at merge. It lets the working tree carry notes that never ship.
  Example: `// FIXME: drop this log` is fine on the branch; CI fails if it reaches the merge queue.
- Keep every line releasable now. "I'll fix it before the release" is the killer: by then it takes twice as long just to reload it. Weekly releases force this, and make skipping one cheap.
  Example: release every Friday; if anyone doubts Monday's build, skip it and take a week to look.

Sources: [Mechanical Habits](https://matklad.github.io/2025/12/06/mechanical-habits.html), [GitHub Merge Queue](https://matklad.github.io/2023/06/18/GitHub-merge-queue.html), [Git Things](https://matklad.github.io/2023/12/31/git-things.html), [Basic Things](https://matklad.github.io/2024/03/22/basic-things.html), [Inverse Triangle Inequality](https://matklad.github.io/2025/07/07/inverse-triangle-inequality.html)

## Review

- Read the whole subsystem around a diff, not just the changed lines, and use `git blame` and `git log -S` to learn why the code is the way it is. Bugs live in the gap between the code and the reader's model, and a diff alone hides that gap.
  Example: a PR changes how `retry()` counts attempts; read every caller of `retry()` and `git log -S retry` before judging the change.
- Review a big change as checked-out code, not as a diff. Fetch it, then reset to the merge base keeping the changes, so tests, goto-definition and local edits all work and the changes show up as uncommitted hunks.
  ```sh
  git fetch upstream refs/pull/1234/head && git switch --detach FETCH_HEAD
  git reset $(git merge-base HEAD main)
  ```
- Decide what a review is for before doing it: good code, or good coders. A real quality review costs about as much as writing the change. With trusted contributors, teach the project's architecture and values instead of polishing every line.
  Example: homework, share knowledge; a crypto library, demand perfect code; a young open-source project, grow a co-maintainer.
- Cap review at about two rounds and merge when good enough, not when nothing is left to improve. Make further improvements in a follow-up PR with the code open and tests running, cc'ing the author.
  Example: merge after round two, then send `refactor: simplify retry loop` and add the author as reviewer.
- Give each PR one reviewer, assigned rather than requested. A crowd triggers the bystander effect; an assignment stays until the PR merges. Reviewing finished code comes before writing new code.
  Example: the author assigns one reviewer; "request review" is only a poke after a round of fixes.
- Name the trick in a review comment. A short shared label points at both the change and its justification.
  Example: "raise the abstraction level: name these four params `HistoryOptions`", or "midlayer mistake: make every option settable".
- Make dangerous code stand out and keep its safety argument local to one small function, so a reviewer can check it without understanding the whole PR.
  Example: a casual reviewer caught a use-after-free by reading one one-line function marked `unsafe`. In TS, keep each `as` cast or `// @ts-expect-error` in a tiny helper with a comment saying why it holds.
- Turn on `diff.colorMoved` so moved code doesn't read as added and deleted.
  ```sh
  git config --global diff.colorMoved default
  git config --global diff.colorMovedWS allow-indentation-change
  ```

Sources: [Look Out For Bugs](https://matklad.github.io/2025/09/04/look-for-bugs.html), [Unified Versus Split Diff](https://matklad.github.io/2023/10/23/unified-vs-split-diff.html), [Two Kinds of Code Review](https://matklad.github.io/2021/01/03/two-kinds-of-code-review.html), [Basic Things](https://matklad.github.io/2024/03/22/basic-things.html), [Programming Aphorisms](https://matklad.github.io/2026/02/11/programming-aphorisms.html), [Unsafe as a Human-Assisted Type System](https://matklad.github.io/2019/07/25/unsafe-as-a-type-system.html), [Git Things](https://matklad.github.io/2023/12/31/git-things.html)

## Mine history

- Trace how a snippet evolved, not who touched each line of a file. Blame the line, check out that commit, then step to its parent and repeat. At each stop read the whole tree as of that commit, not just the diff. Most code is shaped by its previous version, and the goal is to understand what the author was thinking.
  ```sh
  git blame -L 120,120 src/replica.ts        # -> abc123
  git switch --detach abc123                 # in a worktree kept for archaeology
  git switch --detach HEAD~                  # "blame prior to this change"
  ```
- Do this in place, in a dedicated worktree, so the editor, tests and search all work at the old commit. Open the commit in the forge as well, to reach the PR discussion.
  Example: on GitHub, press `y` to pin the URL to a commit hash, so every file opened from there is shown as of that commit.

Sources: [Always Be Blaming](https://matklad.github.io/2026/05/18/always-be-blaming.html)
