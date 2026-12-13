# D07. Hooks are narrow

**Status:** decided 2026-12-02. The gate hook was built and tested on 2026-12-12: [../modules/observability/gate.md](../modules/observability/gate.md), [../tests/gate-hook-test.md](../tests/gate-hook-test.md).

## Decision

Hooks, if any, run only on outward writes to the systems a project has recorded as writable ([D15](d15-outside-systems-recorded.md)) and check that a dated approval line exists in `PLAN.md`. They fail closed. There are no hooks on Bash or Edit in general. The one exception is the heartbeat, which only reads and reports ([D04](d04-observability-optional.md)).

## Why

- Broad hooks were the part of ai-playbook-legacy that failed silently or locked sessions out ([D01](d01-own-repository.md)).
- A gate written in a plan is an instruction to the agent. Only a hook can enforce it. OpenSpec's own release notes say its lifecycle actions "are agent instructions, not background jobs or enforced CI checks", which matches how we use the "suggest or auto" idea.
- Anthropic's best-practices page says rules that must hold every time belong in hooks, because CLAUDE.md and skills are advisory ([D13](d13-tool-and-context-budgets.md)).
- Caution for other assistants: a GitHub Copilot `preToolUse` hook that crashes fails closed and blocks the write ([D12](d12-heartbeat-asked-at-install.md)).
- Limit: a hook that checks the approval line does not prove the text sent equals the text approved ("approval laundering"). Checking that is a candidate check for the gate hook and is not built ([../contracts/approval-record.md](../contracts/approval-record.md)).

## Sources

- OpenSpec v2.3.0 release notes (2026-12-02), github.com/Fission-AI/OpenSpec (MIT). Tracked as DEP-003 in [../dependencies.md](../dependencies.md). Re-read on 2026-12-09 with the lifecycle guide on main (`docs-lab/customize/lifecycle-actions.md`), which says the same in its "Good to know" section: actions are agent instructions, OpenSpec does not enforce their results as policy gates, and "use CI for checks that must run independently of the agent". Its modes are `auto` (run without asking) and `suggest` (offer and wait).
- arXiv 2609.38983 on approval laundering. Not read in full.
- Claude Code best practices, code.claude.com/docs/en/best-practices (vendor, undated, read 2026-12-09).
- Claude Code hooks documentation, read 2026-12-09: `PreToolUse` can match MCP tools as `mcp__<server>__.*`; exit code 2 or a JSON deny blocks. See [D04](d04-observability-optional.md).
