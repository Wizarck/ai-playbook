# D19. Proactive agents read and draft, never approve; one verified route

**Status:** proposed by the assistant on 2026-12-15, after the owner asked for the architecture note. **Not decided by the owner.** Reflects an unfinished verification: see the open points.

## Decision (proposed)

- A proactive agent is one that acts without being asked (scheduled or event-driven). It reads and drafts. It never approves, and it holds no write credentials for an outside system.
- Its run ends with the draft saved, a "waiting for approval" marker in a file and one notification. Nothing else ([D14](d14-approval-by-the-human.md), addendum of 2026-12-13).
- Three kinds of agent are named, each with a status:

| Kind | What | Status |
|---|---|---|
| Interactive Claude Code | The only place a yes counts. Gate and heartbeat run here | Tested ([gates-test.md](../tests/gates-test.md)) |
| P1: `claude -p` on a machine the owner controls | Run with `--permission-mode dontAsk`, an explicit tool list, write tools in `--disallowedTools`, no `--bare`. Hooks and router load, the gate blocks | Tested in a small run ([proactive-run-test.md](../tests/proactive-run-test.md)) |
| P2: cloud scheduled tasks | Run on Anthropic's side, with connectors that include writes and no documented read-only setting | **Not a method host until three things are verified** (below) |
| Product agents (Duet, Cowork) | Own VM and own approval cards. Not documented to load `AGENTS.md`, a submodule or the gate | **Not method hosts.** They may notify and draft, nothing more |

- Duet's "always allow" for messaging a Claude Code session stays off. A message from another agent is not an approval.
- A notification channel (the app, Teams, email, chat) is one-way. A reply there does not approve unless the same agent session shows the revision and scope and records the dated line in `PLAN.md` ([D14](d14-approval-by-the-human.md)).
- Documents go to the Claude Enterprise account only. A product that is not available for the owner's region, or has no written statement of inference location, is outside that path.

## Why

- A scheduled run has nobody to answer a prompt, so any approval it appears to get would be a file, a notification reply or another agent. [D14](d14-approval-by-the-human.md) closes those doors.
- `--allowedTools` only auto-approves. A write tool that must not run is removed with `--disallowedTools` or left out, and the test showed the agent then cannot even try it.
- The gate fires in `claude -p` for an MCP tool with an Atlassian-style name, so the one control the method owns still works in the unattended profile. It does not exist in Duet or Cowork, as far as the documentation says.

## Open points (not verified)

- Cloud scheduled tasks: does the gate (PreToolUse) fire in a cloud run, does `.ai-playbook/` load (submodule cloning is not documented), and where does inference run for an EU requirement (not stated). The third needs a written answer from Anthropic or the account team.
- Duet: availability for the owner's plan and billing country, whether connectors can be read-only, and whether admins can force approvals. Not stated in the help article.
- Cowork: off by default on Enterprise, and whether it loads repo instructions or hooks is not stated.
- Parked, not started: OpenTelemetry export (Cowork documents an OTel and SIEM path, a reference for later), a way to search past sessions, and adapters for other assistants.

## Sources

- Claude Code documentation, read 2026-12-13 to 2026-12-15 (Anthropic, vendor with a commercial interest; no page shows a date, so dates come from the version numbers and the changelog entries of 2026-12-01 to 2026-12-11): [headless](https://code.claude.com/docs/en/headless) (`-p` hooks, `--bare` skips hooks and `CLAUDE.md`, default Manual mode since v2.1.302), [permission modes](https://code.claude.com/docs/en/permission-modes) (`dontAsk`; read in part), [scheduled tasks](https://code.claude.com/docs/en/routines) (cloud tasks: auto mode, connectors include writes, no documented read-only setting), [cloud sessions](https://code.claude.com/docs/en/claude-code-on-the-web) and [data usage](https://code.claude.com/docs/en/data-usage) (Anthropic-managed VM, 30-day retention; no region or EU statement; read in part), [memory](https://code.claude.com/docs/en/memory) (`AGENTS.md` read natively only without a `CLAUDE.md`, otherwise through `@AGENTS.md`), [channels](https://code.claude.com/docs/en/channels) (a reply can approve a tool use).
- Claude Duet help article ([Get started with Claude Duet](https://support.claude.com/en/articles/17631495), marked "Updated this week", read in full 2026-12-15) and Anthropic's announcement and safety article of 2026-12-10 ([announcement](https://claude.com/resources/articles/claude-duet-waitlist-lifted), [safety](https://claude.com/resources/articles/claude-duet-safety-privacy-and-security)): not available where the plan is billed in the EEA, UK or Switzerland; Enterprise is private beta by request; approvals are in the app. Vendor sources.
- Claude Cowork help articles and product page, read 2026-12-13 (vendor, undated, "Updated this week"): cloud and local modes, off by default on Enterprise. Not read: the supported-regions page, the DPA, the Trust Center.
- Test: [proactive-run-test.md](../tests/proactive-run-test.md), 2026-12-15, 8 runs, Claude Code 2.1.346.
- Inference, unverified: that a read-only `claude -p` profile is enough for the owner's proactive use cases. No real proactive goal has run.
