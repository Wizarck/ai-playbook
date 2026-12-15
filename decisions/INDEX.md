# Decisions

What was decided and why, one page per decision. Read this table, then open only the page you need.

Each page has the same three parts: **Decision** (one or two lines), **Why** (high level, no history) and **Sources** (a URL, a paper, a document or a test in [../tests/](../tests/INDEX.md), each with a date). If a "why" has no source, the page says so.

Sources older than about 3 to 6 months are dismissed, because the models change fast. Today the window starts on 2026-06-02. A source that is outside it appears only to say it was dismissed.

| ID | Decision | Status | Page |
|---|---|---|---|
| D01 | The method has its own lean repository, mounted as `.ai-playbook/`; ai-playbook-legacy is not adopted | Decided | [d01-own-repository.md](d01-own-repository.md) |
| D02 | Delivery is a router of at most 10 lines plus a pinned submodule, no plugin | Decided, first test passed | [d02-router-and-submodule.md](d02-router-and-submodule.md) |
| D03 | Everything is in English | Decided | [d03-english-only.md](d03-english-only.md) |
| D04 | Observability is an opt-in module: heartbeat and gate hook built, OpenTelemetry and Langfuse designed | Heartbeat and gate hook built and tested in small runs | [d04-observability-optional.md](d04-observability-optional.md) |
| D05 | Debate is one session plus cold readers; independent subagents are an opt-in | Decided, untested on a real goal | [d05-debate-default.md](d05-debate-default.md) |
| D06 | Ideas from icm-architect and mcpfs are candidates, adopted only after a real failure | Decided in principle | [d06-ideas-from-other-repos.md](d06-ideas-from-other-repos.md) |
| D07 | Hooks are narrow: only on outward writes, checking an approval line | Decided; built and tested in small runs ([gate.md](../modules/observability/gate.md)) | [d07-narrow-hooks.md](d07-narrow-hooks.md) |
| D08 | No GitHub remote until the owner says so | Superseded by D17 for this repository | [d08-no-remote.md](d08-no-remote.md) |
| D09 | Graphify is on by default, local and code-only | Decided, tested in scratch | [d09-graph-default-on.md](d09-graph-default-on.md) |
| D10 | Add-ons live under `modules/` | Decided | [d10-modules-folder.md](d10-modules-folder.md) |
| D11 | Every outside dependency is tracked with a due date and checked read-only | Decided, first check run | [d11-track-dependencies.md](d11-track-dependencies.md) |
| D12 | Hooks that cannot ask are asked once at install; the heartbeat stays optional because other assistants need different adapters | Decided by the owner; research done | [d12-heartbeat-asked-at-install.md](d12-heartbeat-asked-at-install.md) |
| D13 | Budgets: router at most 10 lines, no tools shipped, about 10 to 20 host tools up front (inference), hooks for rules that must hold | Written; ranges are inference | [d13-tool-and-context-budgets.md](d13-tool-and-context-budgets.md) |
| D14 | The human in the conversation approves with an explicit yes; the agent records it as the dated line | Decided by the owner; retested, small run | [d14-approval-by-the-human.md](d14-approval-by-the-human.md) |
| D15 | Outside systems are recorded per project in `PROJECT.md`, asked at install and checked at need; one rulebook for process, plus a no-secrets rule | Decided by the owner; written, not tested | [d15-outside-systems-recorded.md](d15-outside-systems-recorded.md) |
| D16 | The host keeps one project index, named in `PROJECT.md`; the method updates a project's row at open, goal approval, phase change and close | Decided by the owner; written, not tested | [d16-project-index.md](d16-project-index.md) |
| D17 | The method is renamed ai-playbook, versioned 0.5.0 and published as a public repository with fresh history; the earlier ai-playbook is archived as ai-playbook-legacy | Decided by the owner; published as 0.5.0 | [d17-ai-playbook-v0-5.md](d17-ai-playbook-v0-5.md) |
| D18 | Working rules from the first real run: doubts first, self-review, cheap writer and strong reviewer, installs asked, corrections written to files | Decided by the owner; written, not tested | [d18-owner-working-rules.md](d18-owner-working-rules.md) |
| D19 | Proactive agents read and draft and never approve. `claude -p` with a deny list is the one tested route; cloud tasks, Duet and Cowork are not method hosts until verified | Proposed by the assistant, not decided by the owner; `claude -p` route tested in a small run | [d19-proactive-agents.md](d19-proactive-agents.md) |

## Open points

- The first real goal to run through the method.
- An adapter for any assistant other than Claude Code, built only when one is used ([D12](d12-heartbeat-asked-at-install.md)).
- Whether a number of tools, skills or hooks can be fixed with evidence. The research of 2026-12-09 found only vendor guidance ([D13](d13-tool-and-context-budgets.md)).
