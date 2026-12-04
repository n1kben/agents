---
name: git-repo-cache
description: Keep one reusable local checkout per remote git repo, so you read and search it locally instead of re-cloning or fetching files one by one. Use when a remote repo comes up as a reference: a GitHub, GitLab or Bitbucket URL, a `git@…` address, `owner/repo` shorthand, or a request to look at, check out, clone or learn from a repo you don't have locally.
---

Keep one reusable local checkout per remote repository instead of re-cloning, so later references reuse a stable, up-to-date, partial-clone copy.

Run `bash checkout.sh <repo> --path-only` to resolve the local path, then read and search there. The `<repo>` can be a full URL, a `git@…` address, or `owner/repo` shorthand (defaulting to `github.com`). Call the script again on later references to refresh — fetches are throttled to every 5 minutes, or pass `--force-update` to force one now. It handles parsing, cloning, and fast-forwarding; read `checkout.sh` for the details.

Don't edit inside the shared cache; copy it or make a worktree for task-specific changes.
