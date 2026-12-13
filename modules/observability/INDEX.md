# Module: observability

**State: opt-in.** Nothing here is read or installed unless the owner says yes ([rules.md](../../rules.md), rule 6; [decisions/d04-observability-optional.md](../../decisions/d04-observability-optional.md), [d07](../../decisions/d07-narrow-hooks.md) and [d12](../../decisions/d12-heartbeat-asked-at-install.md)).

It answers one question, from outside the agent: **is the method alive in this session?** It does not measure how good the work is, and it does not read prompts.

| Part | State | File |
|---|---|---|
| Heartbeat: a health line at session start and one log line per session | Built, tested in scratch on 2026-12-09 | [heartbeat.md](heartbeat.md), [heartbeat.sh](heartbeat.sh) |
| Heartbeat for other assistants (Gemini CLI, Antigravity CLI and more) | Design only, untested; build when one is used | [other-assistants.md](other-assistants.md) |
| Native OpenTelemetry (model, tokens, tools) | Designed, not built | [decisions/d04-observability-optional.md](../../decisions/d04-observability-optional.md) |
| Gate hook on outward writes to a recorded system (Atlassian as built) | Built, tested in small runs on 2026-12-12 | [gate.md](gate.md), [gate.sh](gate.sh) |
| Langfuse as an exporter | Not started; needs an answer from Security first | [decisions/d04-observability-optional.md](../../decisions/d04-observability-optional.md) |

## How the opt-in works

Rule 6 says opt-ins are asked every time. A hook cannot ask, so the question is asked once at install and the choice is a visible fact: the hook entry in the host's `.claude/settings.json`. Remove the entry and the heartbeat is off. The agent never switches it on by itself, and a session that finds no entry does not offer to add one unless the owner asks about observability.

Everything stays on the user's machine. The log is `.ai-playbook-state/events.jsonl` in the host, gitignored. No log line is sent anywhere. The one network request is the heartbeat's daily check of the submodule's source repository (`git ls-remote`, see [heartbeat.md](heartbeat.md)), which that host can see as an ordinary git request.
