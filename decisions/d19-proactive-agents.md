# D19. Proactive agents are out of scope for now

**Status:** decided by the owner on 2026-12-15, in the conversation. The first version of this page (the same day) was a proposal; the owner dropped it because the proactive route would have to be built almost from scratch.

## Decision

- ai-playbook does not include proactive agents (agents that act without being asked, scheduled or event-driven). No runner, scheduler or adapter is built or shipped for them.
- What stays: [D14](d14-approval-by-the-human.md), including its addendum of 2026-12-13. A notification from any agent never approves, and a reply to it in another channel does not approve either. This holds whether or not a host ever runs a proactive agent.
- Parked until the owner reopens it: building a `claude -p` route, verifying cloud scheduled tasks, and using Duet or Cowork as hosts.

## Why

- The only route that fits the method as it is (`claude -p` on the owner's machine with a deny list) has to be built. The out-of-the-box routes cannot be shown to fit: nothing documents the gate, the submodule or an EU inference path for them.
- Rule 4 of [AGENTS.md](../AGENTS.md): no machinery until something has gone wrong in a way someone felt. Nothing has.

## What was found, kept so it need not be researched again

- `claude -p` without `--bare` runs the project's SessionStart and PreToolUse hooks. In 8 runs with `--permission-mode dontAsk` the heartbeat ran, the gate blocked an outward write with no approval line, passed it with one, and a write tool in `--disallowedTools` was never offered ([../tests/proactive-run-test.md](../tests/proactive-run-test.md)).
- Cloud scheduled tasks (Anthropic-managed VM) include all connected connectors "including writes" and no read-only setting is documented. Submodule cloning, the gate in a cloud run and the region of inference are not stated.
- Duet is not available where the plan is billed in the EEA, UK or Switzerland, Enterprise is private beta by request, and approvals are in its app. It can start or message Claude Code sessions, and "always allow" would let that skip the prompt. Cowork is off by default on Enterprise and is not documented to load repo instructions or hooks.
- Not found: any statement of EU inference location for these products.

## Reopen when

The owner names a proactive use case, and then: decide the route, run the cloud checks (gate fires in a cloud run, `.ai-playbook/` loads, a written EU answer from Anthropic or the account team) and keep Duet's "always allow" for Claude Code sessions off.

## Sources

- Owner decision, 2026-12-15, in the conversation.
- Claude Code documentation, read 2026-12-13 to 2026-12-15 (Anthropic, a vendor with a commercial interest; no page shows a date, so dates come from version numbers and the changelog entries of 2026-12-01 to 2026-12-11): [headless](https://code.claude.com/docs/en/headless) (`--bare` skips hooks and `CLAUDE.md`, default Manual mode since v2.1.302), [permission modes](https://code.claude.com/docs/en/permission-modes) (read in part), [scheduled tasks](https://code.claude.com/docs/en/routines), [cloud sessions](https://code.claude.com/docs/en/claude-code-on-the-web) and [data usage](https://code.claude.com/docs/en/data-usage) (read in part; no region statement), [memory](https://code.claude.com/docs/en/memory), [channels](https://code.claude.com/docs/en/channels) (a reply can approve a tool use).
- Claude Duet: [help article](https://support.claude.com/en/articles/17631495) (marked "Updated this week", read in full 2026-12-15), [announcement](https://claude.com/resources/articles/claude-duet-waitlist-lifted) and [safety article](https://claude.com/resources/articles/claude-duet-safety-privacy-and-security) of 2026-12-10. Vendor sources.
- Claude Cowork help articles and product page, read 2026-12-13 (vendor, undated). Not read: the supported-regions page, the DPA, the Trust Center.
- Test: [../tests/proactive-run-test.md](../tests/proactive-run-test.md), 2026-12-15, 8 runs, Claude Code 2.1.346.
