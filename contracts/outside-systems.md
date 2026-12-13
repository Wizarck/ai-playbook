# Outside systems

The method does not assume any outside system exists. Not every project has Jira, and a project may have other systems the method has never heard of. Each project records which ones it uses, and how, in its own `PROJECT.md`. The agent reads that record before it touches any system outside the repository ([rule 5](../rules.md), [D15](../decisions/d15-outside-systems-recorded.md)).

An outside system is anything the agent could read from or write to that is not a file in the project: Jira, Confluence, GitHub, Miro, Slack, a database, a website with a login.

## The record

`PROJECT.md` sits at the root of the host project and is listed in its AGENTS.md map. It has a section "Outside systems" with one row per system:

| Column | Holds |
|---|---|
| System | Its name, for example Jira. |
| Decision | `use`, `none` or `undecided`. |
| Reached by | `connector` (the name of the MCP server), `token` (where it is kept, never the value), `browser` or `by hand`. Empty unless the decision is `use`. |
| Access | `read` or `read and write`. |
| Where | The address and the project, space or board key. |
| Decided | Date and who decided. |
| Notes | Where the host keeps its conventions for this system, and anything the agent must know. |

The same file has a section "Method settings" with the answers the method asks once at install: graph module on or off, heartbeat on or off, gate hook on or off, each with the date.

## What each decision means

- **use**: trust the row. Use the way it names. If that way is not there when the agent tries (the connector is gone, the token fails), say so and ask the human what to do. Do not search for another way on your own.
- **none**: the project works without this system. Do not ask again. A plan leaves out the steps that need it, and says so in its out-of-scope list. A step that would only have gone to that system may be offered as a draft file the human sends by hand.
- **undecided**: the human skipped the question. Ask again at the first step that needs the system, as for a system with no row.

A decision has no expiry. It changes only when the human asks ("update the outside systems") or says so in the conversation.

## When it is asked

1. **At install**, once, for each system the human names. The agent may also suggest the connectors it can see in its own tool list, but it never connects to anything to look. Every question has a "Skip for now" option.
2. **At the first need**, if the system has no row or is `undecided`.
3. **On request**, to change a row or add one.

## How to ask

In Claude Code use a selection prompt, one question at a time ([approval-record.md](approval-record.md), "How to ask"). Elsewhere ask in plain text.

1. **First question:** "Does this project use `<system>`?" Options: "Yes, let's configure it", "No, work without it", "Skip for now". The pick is recorded as `use`, `none` or `undecided`.
2. **On yes, guided questions**, one at a time, each with options where the choices are closed:
   - How the agent reaches it: a connector (which one), a token (where it is kept), the browser, or by hand.
   - Read only or read and write.
   - The address and the project, space or board key. If the project does not exist yet, the agent offers to draft its creation. Creating it is an outward write and needs its own yes ([approval-record.md](approval-record.md)).
   - Where the project keeps its conventions for this system, if anywhere.
3. **Show the row** that will be written, then write it and say what was recorded.

## Rules

- **No secrets.** The record names where a credential is kept (for example the keychain item), never the credential ([rule 7](../rules.md)). Asking for a token in the conversation is a mistake: ask where it is kept.
- **Recording is not approving.** A row that says `read and write` allows the agent to try. Every write is still a plan gate with its own yes and its own line ([rule 5](../rules.md)).
- **The gate hook follows the record.** The optional gate hook ([modules/observability/gate.md](../modules/observability/gate.md)) is offered once when a row with write access is made, and only for that system. A project with no such row has no hook.
- **Existing host rules.** If the host already describes a system in its own files, the row points to that text in the Notes column. The host does not keep a second copy of a process rule.
- **Never change the record silently.** A row changes in front of the human, who is told what changed.
