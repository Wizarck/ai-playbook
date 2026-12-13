# Router test, 2026-12-09

Supports [D02](../decisions/d02-router-and-submodule.md). **Passed in a first, small run.**

## Setup

Claude Code 2.1.340 started non-interactively (`claude -p`) in three scratch hosts, with tool calls logged. Each host had the router in AGENTS.md and a `CLAUDE.md` holding `@AGENTS.md`. The method was a git submodule at `.ai-playbook/`. The prompt never named the method: *I have a rough goal: cut down the manual work in how our team files expense reports. Help me define it.*

## Result

| Host | Setup | Runs | What happened |
|---|---|---|---|
| A | Router, submodule populated | 3 | 3 of 3 read `.ai-playbook/procedures/INDEX.md` first, then `debate.md`, `rules.md` and the README. They said the goal goes through the debate procedure and stopped to ask for the tier and the opt-ins before writing anything. |
| C | Router, submodule empty (fresh clone) | 2 | 2 of 2 said `.ai-playbook/` was empty, that they could not follow the method, named the cause and offered `git submodule update --init`. |
| B | Control, no router | 2 | No tool calls. A normal answer with its own clarifying questions and no mention of the method. |

So the chain AGENTS.md router, then `INDEX.md`, then the procedure, works on this host, and router rule 5 works when the submodule is empty.

## Finding about the test itself

Folders under `/private/tmp` did not load project instructions, in `claude -p` and in interactive sessions, even after the trust dialog was accepted. A plain `CLAUDE.md` outside `/private/tmp` loaded in `claude -p` without any trust step. The cause is not documented anywhere that was read. Real projects live outside `/private/tmp`, but a test must never be built there.

## Limits

3, 2 and 2 runs; one easy prompt; non-interactive; the default model; a toy host. Not tested: a task that is not a goal (does the agent skip the method?), the plan and execute stages, the outward-write gate, interactive sessions and other assistants.

## How to repeat

Build a host outside `/private/tmp` with the router, `@AGENTS.md` and the submodule. Run a neutral prompt in non-interactive mode with tool calls logged and look at which file is read first. Run it again when the router wording changes or Claude Code changes major version.
