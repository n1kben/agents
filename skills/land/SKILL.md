---
name: land
description: Use when the user asks to land, merge or ship finished work.
---

Commit and land this work on main: merge its pull request if it has one, otherwise merge into main with `merge-queue "<what changes for the user>"`.

`merge-queue` waits for its turn, rebases, runs the repository's checks and merges, so don't do those yourself first. Run it in the background, with the longest timeout you can set: if it's stopped, the branch loses its place. If it says the branch wasn't merged, fix what it says and run it again.

Once it's landed, read [the retro skill](../retro/SKILL.md) and follow it for this session. If nothing is worth fixing, say so in one line and settle the thread. Otherwise leave it open, so the user can pick what to fix.
