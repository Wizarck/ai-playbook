# D02. A router of at most 10 lines plus a pinned submodule

**Status:** decided 2026-12-02; first small test passed 2026-12-09.

## Decision

Each host pastes a router block of at most 10 lines into its AGENTS.md ([../router/ROUTER.md](../router/ROUTER.md)). The block points to `.ai-playbook/procedures/INDEX.md` in a git submodule pinned to a commit. Claude Code reaches AGENTS.md through a `CLAUDE.md` that holds `@AGENTS.md`. There is no plugin.

## Why

- Only the router is always loaded. Everything else is read on demand by following indexes, which keeps the cost in tokens low.
- A router is plain text in AGENTS.md, so any assistant that reads AGENTS.md can follow it. An import with a wrong path can fail silently, and Codex reads AGENTS.md without imports.
- A pinned submodule means the host decides when the method changes.
- Nothing guarantees an agent follows text it was given. So router rule 5 makes the agent say so when the submodule is empty, and checks look at outcomes.

## Facts that shaped it (Claude Code 2.1.334 documentation, read 2026-12-02)

- A plugin-root CLAUDE.md is not loaded. `@imports` resolve relative to the importing file, go four hops deep, arrive as a user message that is not enforced, and a wrong path may be skipped silently.
- AGENTS.md is read natively only when no CLAUDE.md exists (v2.1.277 or later); `@AGENTS.md` works in both cases.
- Submodules are documented only for marketplace clones. Imports or skills through a submodule path are unverified; a plain router pointing into one worked in the test.

## Sources

- Claude Code documentation, memory and plugin pages, read 2026-12-02. Recheck by 2027-03-09.
- Codex reads AGENTS.md with a 32 KiB cap and no imports. Research of 2026-12-02, recheck by 2027-03-09.
- Test: [../tests/router-test.md](../tests/router-test.md), 2026-12-09. Harder follow-up on gates, resume and a non-goal task: [../tests/gates-test.md](../tests/gates-test.md), 2026-12-09.
- No head-to-head test of always-loaded text against skills for a gated procedure was found. Skill invocation ranges from 46% to 99% by model and harness (SkillsBench v4). A single AGENTS.md rule was followed 64 to 78% of the time with one model (arXiv 2611.04367, 2026-11-03; the paper is confirmed, the figures are not).
- arXiv 2607.27250 (2026-07-28): an always-loaded AGENTS.md, an on-demand wiki and no context file gave the same correctness (15 to 17 tasks, underpowered). The skills documentation also says references should be one level deep ([D13](d13-tool-and-context-budgets.md)).
- Dismissed as older than the window: the Vercel AGENTS.md versus skills eval (2026-01-27) and SkillsBench v1 (February 2026).

## Not yet known

Interactive sessions, other assistants, a task that is not a goal, and how reliably an agent follows a chain of indexes deeper than one hop (no study found). See [../checks.md](../checks.md).
