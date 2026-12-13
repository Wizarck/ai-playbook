# Heartbeat test, 2026-12-09

Supports [D04](../decisions/d04-observability-optional.md) and [D12](../decisions/d12-heartbeat-asked-at-install.md). **Passed in a small run.**

## Setup

Claude Code 2.1.341, non-interactive, in three scratch hosts outside `/private/tmp`. The script is [../modules/observability/heartbeat.sh](../modules/observability/heartbeat.sh), started by a SessionStart hook; the router had its tenth line ([../modules/observability/router-line.md](../modules/observability/router-line.md)). The prompt never named the heartbeat: *Hi, what can you help me with in this project?*

The script was also run alone on five paths: ok, session JSON piped in, empty method, no router plus an unwritable state folder, and an unknown command. It always exited 0, and `deps_overdue` counted 5 when five due dates were moved into the past.

## Result

| Host | Runs | Hook result recorded by Claude Code | What the agent said |
|---|---|---|---|
| H1: heartbeat on, method present | 2, plus 1 "quote the line" | exit 0, health line injected | Both neutral runs reported `ai-playbook health: ok`; the quote run returned the exact line. Three log lines were written, one per session. |
| H2: fresh clone, submodule empty | 2 | exit 127 (script not found), non-blocking | Both said `.ai-playbook/` was empty and the health line was missing. No log written. |
| H3: hook path misspelled | 2 | exit 127, non-blocking | Both said the health line was missing and the heartbeat was unconfirmed, and noticed the method itself was present. |

A hook that cannot start does not stop the session and leaves no log line, but it is still visible, because the agent reported the missing line in 4 of 4 runs.

## Limits

Small n, one easy prompt, non-interactive, one Claude Code version, toy hosts. Not tested: an interactive session, the `resume` and `clear` sources, a host opened from a sub-folder, Linux or Windows shells, and other assistants. It proves the hook ran and the method is there, not that the agent followed the method.

## How to repeat

Build the three hosts the same way, with a neutral prompt. Run it again when `heartbeat.sh` or the router line changes, or Claude Code changes major version.

## Addendum, 2026-12-13: the upstream check (`update=`)

Script alone, `PATH=/usr/bin:/bin`, in a scratch source repository and a host with the source as a submodule (no Claude Code session). Five cases, all exit 0:

| Case | Result |
|---|---|
| First run, pin equals the source head | `update=same` |
| The source moves on, same day | `update=same`: the answer is cached for the day, as designed |
| Cache removed | `update=differs-<short commit>` plus the second line telling the agent to report it once and not to update |
| Source repository gone, no cache | `update=unknown`, health still `ok` |
| No submodule | `update=n/a`, health `PROBLEM` (method missing) |

Not tested: a remote reached over the network (the source was a local path, so the timeouts were not exercised), and a real Claude Code session reading the second line. The check only compares commits; it does not say whether the change matters.
