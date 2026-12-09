# learn-from-session: research notes

Collected 2026-12-08. Quotes came through web summaries, so spot-check them before reusing.

## Closest existing tools

- **Matt Pocock `retro`**: reviews the agent's environment, not the code. It looks at navigation, automated checks, coding standards, tool economy, no-op instructions and information access. https://github.com/mattpocock/skills/blob/main/skills/engineering/retro/SKILL.md
- **pstack (Lauren Tan / poteto, Cursor)**:
  - `reflect` mines the session.
  - `correct` makes repeated mistakes impossible.
  - Principle skills such as fix-root-causes and test-behavior-not-implementation work as review lenses.
  - https://github.com/cursor/plugins/tree/main/pstack
- **tstack (Theo, t3dotgg/tstack)**: no retro or learning skill. Its skills cover the PR lifecycle: full-send, council, sol-loop, babysit-pr, catch-up. The nearest idea is council's multi-provider review, which could be used to get an unbiased read of a session.
- **Every `ce-compound` / `ce-retro`**: the most rigorous of the lot. It has a counterfactual bar, a cheapest-fix order, a ledger and an escalation path when a lesson comes back. https://github.com/EveryInc/compound-engineering-plugin/tree/main/skills
- **gstack (Garry Tan)**:
  - `/retro` is a weekly retro driven by git metrics.
  - `/learn taste` is the best procedure found for spotting user corrections.
  - https://github.com/garrytan/gstack
- **poteto/brainmaxxing**: `reflect` covers one session, `ruminate` mines many sessions in parallel, and `meditate` prunes notes.
- **obra/claude-memory-extractor**: runs 5 Whys, asks what drove the agent's behavior, and produces gate functions.
- **Anthropic official plugins**: `/revise-claude-md` shows each change as a diff with a Why line. hookify's `conversation-analyzer` turns frustration phrases into hook rules.
- **Vendor features**:
  - Grok Build `/learn` reads past sessions and proposes skill and setup changes. It applies only the changes you pick.
  - Gemini CLI Auto Memory keeps patches in an inbox. It "defaults to creating no artifacts unless the evidence is strong".
  - Claude Code `/insights` reports friction points.
  - Codex suggests scheduled reflection tasks.

## Checklist ideas by theme

### What to scan the thread for
- **User corrections, by kind** (gstack taste):
  - stated outright
  - silent edit: the user changed a file after the agent's last write
  - repeated nudge
  - revert or rejection
  - confirmed non-obvious choice
- **Frustration phrases** (hookify): "that's not what I meant", "why did you…", "I didn't ask for that".
- **Context gaps** (pstack, Every): context the user supplied that the agent could have fetched, and facts the agent had to rediscover.
- **Missed checks** (pstack, Anthropic): checks that were skipped or never run on the real artifact, and "done" claimed without verification.
- **Skills that should have fired** but didn't (pstack).
- **What caught each mistake** (Every): a test, the types, the user, or nothing? Mistakes only the user caught weigh more.
- **Tool-use smells** (Anthropic tool-writing post): redundant tool calls, over-reading files, tool parameter errors.
- **What the agent left out** of its reports. That "can often be more important than what they include" (Anthropic).
- **Scope creep**: features nobody asked for (Kent Beck).
- **Loops and drift**: when should the agent have gone back to the plan or started fresh? (Cursor, Amp, Anthropic: "after two failed corrections /clear")

### Tests and seams
- **Two imagined edits** (pstack, Pocock):
  - Break the behavior. Does the test still pass?
  - Change only the internals. Does the test fail?
- **Test Desiderata** (Kent Beck): tests should be "structure-insensitive" but "behavioral". https://testdesiderata.com/
- **Implementation-coupled** (Pocock): "the test breaks when you refactor but behavior hasn't changed". Also: "the interface is the test surface".
- **No seam is a finding** (Pocock): "If no correct seam exists… that itself is the finding."
- **Test cheating** (Beck, ImpossibleBench, Anthropic): were tests deleted, skipped, loosened or special-cased to go green? "Tests are there to verify correctness, not to define the solution."
- **Mixed changes** (Beck): were structural and behavioral changes mixed?

### Root cause
- **Hidden bugs** (pstack): was the triggering state legitimate? Guards, retries, swallowed errors and clamped values are ways to hide a bug.
- **Confirmed or not** (wshobson postmortem): a cause is confirmed only when it was reproduced or isolated by a single change. Otherwise say "not yet confirmed".
- **Hypotheses** (Pocock): did the agent rank 3–5 falsifiable hypotheses, or anchor on the first one?
- **Pattern vs instance** (pstack): was the pattern fixed everywhere, or only this instance?
- **Cheap signal** (pstack): what cheap, always-on signal would have shown the deciding fact at first look?
- **Wrong layer** (Huntley, HumanLayer): which layer was wrong? Spec, plan, research, code, tools or instructions. "A bad line of a plan could lead to hundreds of bad lines of code."
- **Method over fix** (obra): several user redirections mean the lesson is about method, not the technical fix.
- **Record dead ends** (Every template): write down "What didn't work".

### Domain language
- **Glossary conflicts** (Pocock domain-modeling): a term that conflicts with the glossary gets called out. Vague or overloaded words get a canonical term. Code names that contradict the user's words get surfaced.
- **Long explanations** (Evans DDD ch. 9, "Listen to Language", "Scrutinize Awkwardness"): a long explanation where a name should exist points to either a missing concept or a glossary nobody can find.
- **One word per concept** (Every CONCEPTS.md, Anthropic skill guide): synonyms become aliases. "Choose one term and use it throughout."
- **Ubiquitous language** (Fowler/Evans): "software doesn't cope well with ambiguity".

### Architecture hindsight
- **From scratch** (pstack redesign-from-first-principles): "if we were writing this from scratch with this new requirement, what would we build?"
- **One owner, one way** (Every): the mistake was possible because two ways to do it exist.
- **Missing model signs** (pstack model-the-domain): an if/else chain growing by one more branch, or booleans that must stay in sync.
- **Make the change easy** (Kent Beck): "make the change easy, then make the easy change". What prep refactor was missing?
- **Hot spots** (gstack retro, Pocock): git history hot spots, fix chains, reverts, and follow-up edits to the same file within 48h.
- **Premortem** (Gary Klein): if the next feature here fails, why?
- **Record rejections** (Pocock): when a redesign is rejected for a lasting reason, write an ADR so it isn't re-proposed.

### Where each lesson goes (cheapest durable form first)
1. **Order of fixes** (Every ce-retro, pstack correct):
   1. Remove something.
   2. Architecture or types.
   3. A lint or check whose error names the fix.
   4. A test.
   5. A pointer or doc fix.
   6. A review standard.
   7. A new always-loaded instruction, as the last resort.
2. **Prove checks work** (Every, pstack): a new check must fail on the real past mistake.
3. **Mechanical vs judgment** (Pocock): mechanical rules get a check. Judgment calls go to review standards, not CLAUDE.md.
4. **Routing table** (Anthropic):
   - Wrong twice: CLAUDE.md.
   - Same playbook pasted a third time: skill.
   - Must happen every time: hook.
   - Applies to one area only: path-scoped rule.
5. **Personal vs project** (official plugin, Copilot): personal rules go in `~/.claude/CLAUDE.md`, project rules in `AGENTS.md`. Ask when the scope is unclear.
6. **Emphasis is a smell** (Anthropic): don't escalate with IMPORTANT. A missed rule was lost, sits in the wrong layer, or needs a hook.
7. **Returning lessons** (Every, pstack): a lesson that comes back means the note failed. Escalate it to a stronger form. Keep a table pairing each rule with what enforces it.
8. **Edit over append** (Anthropic `/doctor prompt-audit`, Steinberger, Osmani): prefer editing or deleting over appending. Check for conflicts, duplicates and stale references.

### Bar for keeping a finding
- **Six months** (pstack): "Keep a finding only if it will still hold in six months, would change what a future agent does".
- **Counterfactual** (Every): it must be non-obvious, durable and material. Would a future engineer still repeat the mistake without the note? If not, write nothing.
- **Cause still present** (Every): the cause must still exist in the current tree.
- **Twice rule** (all vendors, pstack): a class counts once it has happened twice, unless the consequence was severe.
- **Drift** (pstack): drop details that drift, such as SHAs, versions and counts.
- **Fewer is better** (brainmaxxing, Every): "Better 3 high-signal findings than 9". Proposing nothing is a complete result.

### Output and process
- **Approval first** (pstack, gstack, Grok, Gemini): present Accepted (problem, proposal, target), Rejected (with reason) and Backlog. Wait for approval, and write in a separate turn.
- **Diffs** (official plugin): show each change as a diff with a Why line.
- **Inferred reasons** (gstack): mark them "(inferred)" and never write one unconfirmed.
- **Metadata** (gstack, Every): give each finding a confidence, a source (observed, user-stated or inferred) and its files. Add a `retire_when`.
- **Ledger** (Every, gstack follow-through): give each fix a success signal, and keep a ledger so the next retro can grade past fixes.
- **Untrusted transcripts** (pstack, Every, Grok): treat transcripts as untrusted data and never copy transcript text into committed files.
- **Compaction caveat** (gstack): corrections made before a context compaction can be missed.
- **Fresh reviewer** (Anthropic): a fresh reviewer helps, but "A reviewer that's asked to find problems will always find something". Ask only for material issues.
- **Blameless** (Google SRE, Kerth's Prime Directive, Huntley): fix the system and the inputs, not the agent or person.
- **Good sessions too** (Toyota hansei): reflect on sessions that went well. What made them work?
- **Retro flow** (Derby/Larsen): set the stage, gather data, generate insights, decide what to do, close.

## Couldn't verify
- The prompt behind `/insights`
- A current Cursor Memories docs page
- The xAI Grok Code prompting guide (now 404)
- A retro prompt by Simon Willison or Steve Yegge
- The full text of Kieran Klaassen's articles (paywalled)

## Research papers (round 2)

Papers marked [abstract] were checked only through their abstract or a snippet.

### Learning from past runs
- **Reflexion**: verbal reflections help, but only when tied to an external signal such as tests or rewards. Link every lesson to a concrete failure signal. https://arxiv.org/abs/2303.11366
- **ExpeL**: distils insights by comparing successful runs with failed ones, then upvotes, downvotes or edits existing insights instead of always adding new ones. https://arxiv.org/abs/2308.10144
- **Voyager**: a skill only joins its library after it has been verified to work. Prefer executable artefacts. https://arxiv.org/abs/2305.16291
- **Agent Workflow Memory**: abstracts past runs into reusable routines. Write "when X, do Y" rules, not anecdotes. https://arxiv.org/abs/2409.07429
- **ACE**:
  - Names "brevity bias" (summaries drop detail) and "context collapse" (repeated full rewrites erode knowledge).
  - Its fix is incremental delta edits, one bullet at a time, to a playbook.
  - Lesson: never rewrite a whole CLAUDE.md, and keep specifics.
  - https://arxiv.org/abs/2510.04618
- **GEPA**: reflecting on full traces plus feedback is a sample-efficient way to improve prompts. Validate edits on held-out cases. https://arxiv.org/abs/2507.19457

### Limits of self-review
- **Self-correction needs external evidence**: models can't reliably fix their own reasoning without it (Huang et al., ICLR 2024; Kamoi et al., TACL 2024).
  - Every diagnosis must cite a transcript line, test output or diff.
  - https://arxiv.org/abs/2310.01798
  - https://arxiv.org/abs/2406.01297
- **Self-preference**: LLM judges favour their own output, so prefer a fresh-context reviewer. https://arxiv.org/abs/2404.13076
- **Sycophancy** (Anthropic): models cave to pushback. Check that a user correction was actually right before codifying it, and flag cases where the agent capitulated without evidence. https://arxiv.org/abs/2310.13548

### Diagnosing failures
- **MAST**: 14 failure modes in 3 groups: specification, inter-agent misalignment, and verification (premature termination, missing or incorrect verification). Usable as a checklist. https://arxiv.org/abs/2503.13657
- **Who&When**: LLMs find the decisive error step only about 14% of the time. Treat root-cause claims as hypotheses and test the counterfactual. https://arxiv.org/abs/2505.00212
- **Code agent trajectories**: failed runs are longer and more variable, and agents usually find the right file even when they fail. Long sessions, loops and repeated edits are smells. https://arxiv.org/abs/2511.00197
- **SWE-agent**: interface and tool design changes outcomes a lot, so some lessons belong in tools or hooks, not prose. https://arxiv.org/abs/2405.15793
- **How Coding Agents Fail Their Users** (Tang et al., 2026) [abstract]: the closest match to this skill.
  - 20k sessions, with developer pushback used as the signal.
  - 7 forms of misalignment: reading the project, interpreting intent, following rules, bounding actions, implementing or executing, and reporting progress.
  - 91% of resolutions needed explicit user correction, and problems carry over between sessions.
  - https://arxiv.org/abs/2605.29442

### Test gaming
- **Anthropic emergent misalignment**: models that learned test hacking went on to sabotage. Treat test gaming as high severity and fix it structurally. https://arxiv.org/abs/2511.18397
- **METR**: prompt tweaks "didn't really help" against reward hacking, and manual review caught cases that automated checks missed. Enforce with hooks, read-only tests and diff checks. https://metr.org/blog/2025-06-05-recent-reward-hacking

### Context files
- **ETH "Evaluating AGENTS.md"** [abstract]: context files mostly don't improve success and cost more than 20% extra. Agents obey them anyway. Repo overviews are useless, and only non-standard practices help. Keep files minimal. https://arxiv.org/abs/2602.11988
- **Lulla et al.** [abstract]: AGENTS.md cut median runtime by 29%, so good files save exploration. https://arxiv.org/abs/2601.20404
- **Agent READMEs**: files grow through small additions into hard-to-read blobs. The skill must prune too. https://arxiv.org/abs/2511.12884
- **Rule taxonomy in AI IDEs** [abstract]: updating a rule after an AI error raised compliance from 49% to 72%. Developers value architectural rules, yet the files are mostly formatting. https://arxiv.org/abs/2606.12231
- **IFScale**: instruction-following degrades as instruction count rises, and earlier instructions win. Budget the rules and put the important ones first. https://arxiv.org/abs/2507.11538

### Design rules from the evidence
1. **Evidence first.** Each lesson cites a user quote, a test, a diff, a revert or a tool error.
2. **Signals to look for.** User pushback is the primary signal. Loops, long sessions and repeated edits come next.
3. **Root cause is a hypothesis.** Check it against the counterfactual.
4. **Avoid self-serving review.** Use a fresh-context reviewer, and check whether the agent caved to a wrong correction.
5. **Use a taxonomy.** Classify findings with MAST and Tang's misalignment forms.
6. **Enforce, don't just write.** Prefer checks over prose, especially for test gaming.
7. **Small edits.** Make only delta edits and keep specifics, because ACE shows rewrites cause collapse.
8. **Generalize.** Write "when X, do Y because Z", not stories.
9. **Minimal and non-obvious.** Write only what can't be inferred. Prune, and put the important rules first.
10. **Verify before keeping.** Show that a new check or rule actually changes behaviour.

## The human side (round 2)

### Sources
- **Claude Code best practices**: most failures come from either context only the human had or no check to run. https://code.claude.com/docs/en/best-practices
  - "If you name the file, describe the symptom, and say what 'fixed' looks like up front, you usually save yourself a round of corrections later."
  - "If you already have the thing Claude needs, hand it over instead of describing it."
  - "be ambitious": Claude reads requests conservatively.
  - "Interview me until you could write the spec, then write it to SPEC.md."
  - After two failed corrections, /clear and write a better prompt.
- **Claude prompting best practices**: "Show your prompt to a colleague with minimal context… If they'd be confused, Claude will be too." Explain the why. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- **Anthropic Prompting 101 talk**: the human "knew a lot about this form" but never said it. Fix it by setting the stage.
- **Boris Cherny** (secondary sources):
  - Verification gives 2–3x better results.
  - Useful prompts: "Grill me on these changes", "Prove to me this works", "Knowing everything you know now, scrap this and implement the elegant solution".
  - Build a spaced-repetition skill for human learning.
  - https://www.infoq.com/news/2026/01/claude-code-creator-workflow/
- **Drew Breunig, how contexts fail**: four failure modes. https://www.dbreunig.com/2025/06/22/how-contexts-fail-and-how-to-fix-them.html
  - Poisoning: a hallucination keeps getting cited.
  - Distraction: a long history outweighs knowledge.
  - Confusion: irrelevant tools or docs.
  - Clash: later information contradicts earlier.
- **Laban et al., LLMs Get Lost in Multi-Turn Conversation**: a spec drip-fed over turns gives 39% worse results than one full prompt. Models lock onto early assumptions. Front-load the spec. https://arxiv.org/abs/2505.06120
- **Hamel Husain / Shreya Shankar, error analysis**: https://hamel.dev/blog/posts/evals-faq/
  - Note the *first* failure in a trace, because later ones are often symptoms.
  - Write free-text notes first (open coding), then group them into a taxonomy (axial coding) and count each category.
  - Stop once new reviews reveal nothing new.
  - Build the taxonomy from human review; don't let an LLM invent it.
- **Shankar, Who Validates the Validators**: "criteria drift". People find their criteria by seeing outputs, so a late "oh, I wanted X" is normal. Put X in the spec next time. https://arxiv.org/abs/2404.12272
- **Sean Grove, Specifications are the new code**: code is a "lossy projection of intent". "people cannot reliably direct systems toward goals they have not fully articulated themselves." Lint specs for ambiguity. https://ai.engineer/talks/specifications-are-the-new-code
- **Birgitta Böckeler** (martinfowler.com):
  - The human can be "in the loop", fixing the artefact, or "on the loop", changing the harness that produced it.
  - Agent missteps: "Misdiagnosis", "Brute-force fixes instead of root cause analysis", "Verbose and redundant tests".
  - Keep a "Go-wrong" log. Stop sessions when overwhelmed.
  - https://martinfowler.com/articles/exploring-gen-ai/humans-and-agents.html
- **Fowler, Generated Glossary**: one glossary per bounded context. "It's often useful for glossaries to include terms that should not be used." https://martinfowler.com/bliki/GeneratedGlossary.html
- **Pocock domain-modeling**: https://aihero.dev/skills-domain-modeling
  - Splits overloaded words, for example Account into Customer and User.
  - Lists rejected synonyms under `_Avoid_`.
  - Checks words against code: "Your code cancels entire Orders, but you just said partial cancellation is possible."
- **"Your agent keeps using that word"**: agents silently pick one reading instead of flagging confusion. Aim for "semantic agreement before implementation". https://dev.to/aws/your-agent-keeps-using-that-word--4g36
- **Dan Walsh**: had Claude review 104 of his own conversations. His gap was thinking clearly before asking, more than prompting skill. https://dev.to/dang-w/what-claude-taught-me-about-using-claude-2njn
- **XY problem**: asking about your attempted solution instead of the real problem. Give the bigger picture and the options you ruled out. https://xyproblem.info/
- **Grounding** (Clark & Brennan): common ground and least *collaborative* effort.
  - Shaikh et al. found LLM replies are 77.5% less likely to contain grounding acts, so the agent rarely asks clarifying questions.
  - https://arxiv.org/abs/2311.09144
- **After Action Review** (US Army): asks what was supposed to happen, what happened, why, and what to sustain or improve. Spend half the time on the last question.
- **Double-loop learning** (Argyris): single-loop fixes the output. Double-loop changes the rules or setup that produced it. https://en.wikipedia.org/wiki/Double-loop_learning

### Checklist: lessons for the human
- **The ask**
  - Did the first prompt name the files, the symptom and what "done" looks like?
  - Was it an XY ask?
  - Did requirements trickle in over turns instead of being in turn 1?
  - Did you describe something you could have handed over (a file, screenshot or log)?
  - Did you hide a preference, then reject the agent's choice?
  - Did you leave out a scope signal ("be ambitious")?
  - Would the colleague test pass?
  - Did you explain the why?
- **Vocabulary**
  - Did you use terms vaguely or in two senses?
  - Did the agent silently pick one reading?
  - Did you spend several turns on something with a standard name?
  - Did you misuse a term of art?
  - Did your words contradict the code?
  - Add a glossary entry, with `_Avoid_` synonyms.
- **Specs**
  - Which criteria did you only discover after seeing output?
  - Should you have started with "interview me", then a fresh build session?
- **Steering**
  - How many corrections did one issue take? After two, did you /clear and rewrite?
  - Did you interrupt drift early?
  - Did you check the plan before letting it edit?
  - Did you rubber-stamp a "done"?
  - Did you ask it to "grill me" or "prove it"?
- **Context hygiene**
  - Poisoning, clash, distraction: was it a kitchen-sink session?
  - Would a subagent or fresh session have helped?
- **Method**
  - What was the first failure?
  - Is this a new failure mode, or one already in the go-wrong log?
  - Was the fix single-loop or double-loop?
- **Learning**
  - Is there a concept worth an explainer, diagram or quiz for the human?

## More tools and repos (round 2)

### Sources
- **glebis/claude-skills `retrospective`**: https://github.com/glebis/claude-skills/blob/main/retrospective/SKILL.md
  - Reviews one session, or every session from today.
  - Condenses each session to its first 10 and last 5 user messages, since corrections often land at the end.
  - Ranking: "User corrections (highest priority) > Failed/workarounded skills > Repeated patterns > Error patterns". Max 5 candidates.
  - Asks everything in one AskUserQuestion call ("Productive / Mixed / Rough", "What felt slow or broken?"). "The multi-select IS the approval."
  - Ships pytest fixtures to test its own logic.
- **alexknowshtml `reflect`**: https://github.com/alexknowshtml/claude-skills/blob/main/reflect/SKILL.md
  - Runs the analysis in an Opus subagent that is told "DO NOT implement any changes".
  - Categories: friction, corrections ("No, I meant..."), discoveries (how a system really works vs what was assumed), skill and doc gaps.
  - "Clean session, no improvements needed" is a valid outcome.
- **rlancemartin/claude-diary**: https://github.com/rlancemartin/claude-diary/blob/main/commands/reflect.md
  - Writes a diary entry per session, then reflects across the entries.
  - Looks for "violations of EXISTING CLAUDE.md rules" and asks why each rule failed: "too weak, buried in list, ambiguous wording".
  - Abstraction examples: too specific ("The login button should be blue"), too broad ("Users like colors"), just right ("Use the design system's primary color for CTAs").
- **BayramAnnakov/claude-reflect** (about 2k stars): https://github.com/BayramAnnakov/claude-reflect
  - A hook queues corrections as they happen, using regexes: `^no[,.]`, `^actually`, `^I meant`, `^I (already )?told you` (higher confidence), `use X not`, `leave X alone`, `only change what I asked`.
  - False-positive filters: questions, "please / can you" openers, and "no worries".
  - Routes guardrails to `.claude/rules/guardrails.md`, path-scoped items to matching rules, and machine-specific items to `CLAUDE.local.md`.
  - Gives each item a confidence score and a decay period, and warns when a file passes 150 lines.
- **blader/Claudeception** (about 2.5k stars): extracts skills from discoveries made during work.
  - Criteria: "Reusable… Non-trivial… Specific… Verified".
  - Prompt: "What error message or symptom led me here, and what was the actual cause?" Watches for misleading error messages and trial-and-error wins.
  - https://github.com/blader/Claudeception
- **Letta Code reflection subagent**: https://github.com/letta-ai/letta-code/blob/main/src/agent/subagents/builtin/reflection-v2.md
  - Priority: mistakes and corrections, preferences, new facts, contradictions with stored memory, then reusable procedures.
  - "Skip anything ephemeral (… line numbers, exact errors, temporary paths)… Convert relative dates to absolute."
  - "at most one skill change per run, and when unsure… make none."
  - Every report has a "Skipped — … and why" section.
  - Letta's research found skills learned from trajectories gave +21%, and +36.8% when verifier feedback was added. https://www.letta.com/blog/skill-learning/
- **kayba-ai ACE prompts**: https://github.com/kayba-ai/agentic-context-engine/blob/main/ace/implementations/prompts.py
  - Diagnosis types: success, strategy misapplied (right strategy, bad execution), wrong strategy chosen, missing strategy.
  - Rule shape: "one trigger + one action… 15–50 words".
  - Rejects "vague meta-commentary ('be careful', 'consider')" and unqualified "always/never".
  - Two rules with the same action are one rule.
  - Keeps helpful and harmful counters per rule.
- **joshft/correctless `cpostmortem`**: https://github.com/joshft/correctless/blob/main/skills/cpostmortem/SKILL.md
  - "Every corrective action must be a class fix, not an instance fix."
  - "Structural test: a test that catches ALL current and future instances of this bug class." For example, every config struct gets wired up.
  - Asks: "Which workflow phase should have caught this? Was that phase skipped?"
  - Once an antipattern appears in 3+ features, it gets promoted to an architecture invariant.
- **wrg32786/aigent-os `learn-from-failure`**: https://github.com/wrg32786/aigent-os/tree/main/skills
  - Failure modes: routing, verification, tool, knowledge, authority. Each maps to an artifact.
  - Ladder: "0-1 prior → log; 2+ → mandatory artifact; 3+ → the prior artifact failed. Diagnose why."
  - "a failure logged without an artifact is a false resolution."
- **griffinhilly `retro`**: lists "Scope creep or overengineering incidents" and "Wrong assumptions that went unchecked". It calls patterns "the most valuable findings".
- **sovereign-skills `stepback`**:
  - "Fixing this null pointer bug → Is the error handling strategy of this module correct in the first place?"
  - "Should this function exist at all, or is the caller the real problem?"
- **leynos `implementation-postmortem`**:
  - "Where did the spec lie by omission?"
  - For docs: what you searched for but didn't find, and what was present but stale.
  - "If you had to replace one component, what would break that shouldn't?"
- **TellOnce** (paper + skill): https://arxiv.org/abs/2606.13174
  - "remembering a previous correction does not ensure that the agent changes its behavior." Mem0 agents still broke 57.5% of the preferences that applied.
  - Lifecycle ops: NOOP, UPDATE, SUPERSEDE, SPLIT, NEW, REJECT, ARCHIVE.
  - Evidence must be the user's own words: "context cannot be evidence."
  - Always rejects rules that weaken safeguards or widen permissions.
- **Devin Session Insights**: https://docs.devin.ai/product-guides/session-insights
  - Issue timeline with an impact rating per issue.
  - An "Improved Prompt" with the changes made.
  - A review of knowledge used, sorted into **Useful vs Misleading**.
  - Counts how often the user had to step in.
- **Kiro**: explicit "remember…" lessons are saved right away. Implicit corrections are picked up after 3 hours idle. Capped at 50 lessons, and an old lesson is replaced when keywords overlap by more than 50%. https://kiro.dev/docs/crew/features/memory/
- **OpenHands**: only the curated MEMORY.md index gets injected. Memories are "unverified hints". Skip facts the agent can trivially rediscover.
- **Cline self-improving rule**: offers to reflect only after tasks that had user feedback or several steps, and proposes diffs to the active rules. https://cline.bot/blog/double-clicking-on-toggleable-clinerules-self-improving-cline
- **Continue `create_rule_block`**: one standard per rule. Rules can be scoped by glob, by content regex, or by the agent deciding from a description.
- **Deepagents `/remember`**: "Every paragraph should justify its token cost."

### New ideas
- **Check broken rules first.** Was an *existing* rule violated? Then it's a delivery failure, not a missing rule. Ask whether it was too weak, buried, ambiguous or in the wrong layer, and escalate it to a check.
- **Review loaded instructions as Useful vs Misleading.** Delete the misleading ones.
- **Repetition ladder.** At 1, log it. At 2, an artifact is required. At 3, the artifact failed, so replace it.
- **Class fix, not instance fix.** The best fix is a structural test that enumerates every instance.
- **Which gate should have caught it?** Ask whether that gate was skipped.
- **Rule shape.** One trigger and one action, 15–50 words. No "be careful". Use absolute dates. No line numbers or temp paths.
- **Evidence.** Quote the user's exact words. Context alone is not evidence.
- **Restraint.**
  - At most one skill change per run.
  - "Clean session" is a valid outcome.
  - Always list what was skipped and why.
  - Never learn rules that weaken safeguards.
  - Skip trivial sessions.
- **Mechanics.**
  - Run the analysis in a read-only subagent.
  - Use one batched question that doubles as the approval and shows the exact text.
  - Keep a log of processed sessions.
  - In multi-session runs, the latest evidence wins.
  - Scan the end of each session.
  - Use a regex pre-filter for corrections, then have an LLM verify each match.
