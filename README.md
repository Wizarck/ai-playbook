# ai-playbook

A small, reusable method for AI-assisted analysis and planning work: debate a goal, turn it into a plan with approval gates, execute it against the goal, and keep the state in files so any session can resume.

It holds no company-specific knowledge. Domain knowledge (Jira conventions, KPIs, sensitivity labels) stays in the project that uses it.

**Version 0.5.0, early.** The router, the heartbeat, the gate hook and the selection prompts were tested in small runs on Claude Code. The procedures are working outlines until a real goal has gone through them. It succeeds an earlier, larger project that is now archived as `ai-playbook-legacy`; there is no migration path ([decisions/d17-ai-playbook-v0-5.md](decisions/d17-ai-playbook-v0-5.md)).

| Tested in small runs | Not tested yet |
|---|---|
| The router reaching the procedures through a submodule | A real goal through debate, plan and execution |
| The heartbeat, including the update check | The Standard and Thorough tiers |
| The gate hook, against a local stub and in real sessions | The gate hook against a real outside system |
| Approval by selection prompt, and rules 3 and 6 | The outside-systems flow and the project index in a session |
| The graph module on a code project and on a document set | Any assistant other than Claude Code (design only) |

New here? Start with [OVERVIEW.md](OVERVIEW.md). Licence: MIT ([LICENSE](LICENSE)).

## How it reaches a project

A host project mounts this repository as a pinned git submodule and pastes the router block from [router/ROUTER.md](router/ROUTER.md) into its AGENTS.md. The router is the only always-loaded part and points to [procedures/INDEX.md](procedures/INDEX.md). See [INSTALL.md](INSTALL.md).

## Map

| Path | Holds |
|---|---|
| [router/](router/ROUTER.md) | The block pasted into a host's AGENTS.md |
| [procedures/](procedures/INDEX.md) | Index, debate, plan, execute |
| [contracts/](contracts/state-files.md) | State files, plan template, approval record, subagent brief |
| [rules.md](rules.md) | Seven rules that always apply |
| [checks.md](checks.md) | How to tell the output is right (candidates only) |
| [dependencies.md](dependencies.md) | Every external thing we use, its pin or reviewed version and when it is next checked |
| [decisions/](decisions/INDEX.md) | What was decided and why, one page each, with sources; open points |
| [tests/](tests/INDEX.md) | Records of tests run on the method |

## Folder principles (Linux style)

Proposed on 2026-12-09 ([decisions/d06-ideas-from-other-repos.md](decisions/d06-ideas-from-other-repos.md)).

1. **Read-only method, writable state.** This repository is the method and is never edited by a session of a host project. State lives in the host (like `/usr` against `/var`).
2. **One folder, one job, one entry file.** Each folder gets a short `INDEX.md` that says what is inside, like `ls` plus `man`. An agent lists the folder and reads the index before opening files.
3. **Add-ons go under `modules/`** (like `/opt`). Each module's `INDEX.md` says whether it is on by default (graph) or opt-in (observability). An opt-in module is not read unless the owner said yes.
4. **Everything is a plain file.** No database, no generated code. Whatever is read, written or logged can be opened with `cat`.
5. **Plain names.** Folders are named for their job (`procedures/`, `contracts/`), not with Unix abbreviations.

Extension points that do not exist yet: `roles/`, `methods/`, `modules/plugin/`, `checks/cases/`. (`modules/observability/` exists with the heartbeat; its OpenTelemetry part is not built; the gate hook is.) They are created when something real needs them.
