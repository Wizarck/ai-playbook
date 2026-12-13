# D04. Observability is an opt-in module

**Status:** wanted by the owner (2026-12-09). The heartbeat and the gate hook are built and tested. Native OpenTelemetry and Langfuse are designed, not built.

## Decision

Observability is a module under `modules/observability/`, opt-in, local by default. It answers "is the method alive in this session?" from outside the agent. It does not score the quality of the work and it does not read prompts.

## Why

- The owner wants to see usage and to know when the method silently stops working.
- ai-playbook-legacy's telemetry logged only from inside the hook process, so a hook that never started left no trace. The check therefore has to be outside-in: the health line is put in the agent's context, and the router tells the agent to say so when the line is missing.
- Trace data sent to a hosted service leaves the machine. That needs an answer from the host's security team before use, so Langfuse is last.

## Build order

1. Heartbeat: done ([../modules/observability/heartbeat.md](../modules/observability/heartbeat.md), [D12](d12-heartbeat-asked-at-install.md)).
2. Native OpenTelemetry at user level.
3. A narrow gate hook on outward writes ([D07](d07-narrow-hooks.md)), with a wrapper that logs hook start and exit code (the wrapper is not built; the gate script logs its own decisions, and `onFailure: block` covers a hook that does not start).
4. Langfuse, only after the security answer.

## Facts that shaped it (Claude Code monitoring and hooks documentation, read 2026-12-09)

- Claude Code exports OpenTelemetry natively with `CLAUDE_CODE_ENABLE_TELEMETRY=1`: metrics and logs over OTLP, traces in beta. Events carry model, token counts, session id, tool name and duration. Prompt text is off by default.
- **The exporter variables are ignored in a project's `.claude/settings.json`.** They must be set in the shell, in `~/.claude/settings.json` or in managed settings, so a repository cannot switch telemetry on.
- Hooks can be plain shell commands. A hook that fails to start does not stop the action unless `"onFailure": "block"` is set (v2.1.295 or later).
- No Langfuse-specific guidance was found, so whether Langfuse accepts these signals is unverified.

## Sources

- code.claude.com/docs/en/monitoring-usage and /hooks. The pages are undated; the newest version gate seen was v2.1.336. About 80% of the monitoring page and 40% of the hooks page were read verbatim. Recheck by 2027-03-09.
- Test: [../tests/heartbeat-test.md](../tests/heartbeat-test.md), 2026-12-09.
