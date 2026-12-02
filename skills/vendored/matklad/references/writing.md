# Writing docs and comments

## Write less

- Before writing anything long, list the points to get across as bullets, then write a short paragraph in plain words that says exactly those. For the same content, shorter prose is easier to understand. Lines of text are spent, not produced.
  ```
  points: 1. cache is per-process  2. so restarts drop it  3. warm-up takes ~30s
  text:   The cache lives in the process, so a restart empties it; expect ~30s of slow requests after a deploy.
  ```
- Before explaining a fix, explain how to diagnose the problem: how to check this is the cause, and how to confirm the fix worked. Without that, a reader whose problem persists can't tell whether the fix doesn't apply or was applied wrong.
  Example: "add `i915.force_probe=46a6`" should come with "check with `lspci -k` that the device has no driver before, and uses `i915` after". When helping with git, start with `git status` and `git log`, not `git reset` and `git reflog`.
- Document what is true, not what should be. When docs and reality disagree, the docs lose all force, so delete the parts that disagree. A short doc that holds beats a long one full of hopes.
  Example: if CONTRIBUTING says "every PR gets two reviews" but most get one, change it to one or delete the line.
- Promise nothing in a README that isn't done, and spell out the limits. It's easy to say more later and hard to take words back. Publishing usage docs already invites users and sets expectations.
  Example: don't write "fast, reliable and secure" before it is. To release early, add a line like "Experimental: not ready for production use."

Sources: [Write Less](https://matklad.github.io/2024/01/12/write-less.html), [Why Linux Troubleshooting Advice Sucks](https://matklad.github.io/2022/10/19/why-linux-troubleshooting-advice-sucks.html), [Of Rats and Ratchets](https://matklad.github.io/2024/01/03/of-rats-and-ratchets.html), [Basic Things](https://matklad.github.io/2024/03/22/basic-things.html), [Unless Explicitly Specified Otherwise, Open Source Software With Users Carries Moral Obligations](https://matklad.github.io/2023/10/18/obligations.html)

## Project docs

- Keep the README a one-page landing page that mostly links elsewhere, above all to the user docs and the dev docs. A README that grows by accretion is neither a good landing page nor a good reference, and is hard to restructure later.
  ```md
  # frob
  Frobnicates widgets. [User guide](docs/user/) · [Developer docs](docs/README.md)
  ```
- Give developers a `docs/` folder with a short landing page, a few curated docs (ARCHITECTURE.md, CONTRIBUTING.md), and an explicit place for unstructured, append-only notes. With no place for docs, none get written; with only curated docs, small things go undocumented; with only a pile, every newcomer re-sorts it.
  Example: `docs/README.md` links ARCHITECTURE.md and CONTRIBUTING.md and says "everything else here is unorganized topical notes".
- For a project of roughly 10k to 200k lines, write a short ARCHITECTURE.md. A newcomer takes about 2x longer to write a patch but 10x longer to find where to make it. Include: a bird's-eye view of the problem; a codemap that answers "where is the thing that does X?" and "what does this thing do?"; the architectural invariants, which are often absences no one can see in the code; the boundaries between layers; then cross-cutting concerns.
  Example invariant: "Nothing in `model/` depends on `views/`."
- In ARCHITECTURE.md, name important files, modules and types but don't link them; tell readers to symbol-search. Links go stale, and search also finds similarly named things. Keep only what rarely changes, don't sync it with every change, and revisit it a couple of times a year.
  Example: "Parsing lives in `parser`; see `Parser` and `TokenKind`." rather than a link to `src/parser/mod.rs#L40`.
- Write the process down in a doc: how code gets into main, branch naming, who reviews and how they learn about it, what review is for, merge versus rebase. Ambiguity here costs the most.
  Example: "Branches are named `<user>/<topic>`. The author assigns one reviewer. PR branches are rebased; the bot merges them with a merge commit."
- Keep a project style guide. When the same review comment comes up twice, move it into the guide and link to it from then on, so newcomers learn from a dozen links, not a hundred PR comments. Put naming conventions there, and let one person (a style tsar) settle trivial choices. Style is mostly about removing needless options, not finding the best one.
  Example: "Name a function's result `result`, not `res`." Then review comments just say "see STYLE.md#naming".

Sources: [Basic Things](https://matklad.github.io/2024/03/22/basic-things.html), [ARCHITECTURE.md](https://matklad.github.io/2021/02/06/ARCHITECTURE.md.html), [Two Kinds of Code Review](https://matklad.github.io/2021/01/03/two-kinds-of-code-review.html), [Git Things](https://matklad.github.io/2023/12/31/git-things.html)

## Comments

- Wrap code at about 100 columns, and wrap comment text at about 70, counted from where the comment starts, but never past the 100 limit. Prose reads better narrow, while indentation already eats into code lines.
  ```ts
  // A top-level comment is wrapped at 70 columns.
  class S {
      // A nested comment is also 70 wide, shifted right, until
      // it would cross column 100.
  }
  ```
- Hard-wrap comments; don't rely on soft wrap. Wrapping correctly needs to understand the text, like continuing a markdown list item at the item's indent.
  ```ts
  // * item one, long enough that it needs
  //   wrapping, continues indented,
  // * item two.
  ```
- When code relies on a cryptic trick, pair it with a sizable comment that explains it.
  Example: in Rust, `let worker; let (tx, rx) = channel(); worker = spawn(..);` declares `worker` first only so it is dropped last: the channel closes, then the thread is joined. The real code carries a long comment saying so.

Sources: [Wrapping Code Comments](https://matklad.github.io/2026/02/21/wrapping-code-comments.html), [Join Your Threads](https://matklad.github.io/2019/08/23/join-your-threads.html)
