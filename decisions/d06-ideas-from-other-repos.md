# D06. Ideas from other repositories are candidates

**Status:** accepted in principle by the owner on 2026-12-09. Each idea is designed before it is built.

## Decision

The owner accepted introducing the useful ideas from icm-architect and mcpfs, wants the best way to implement each, and does not mind how young a repository is. Nothing is adopted into a procedure until a real failure gives it a reason. The owner also asked for folders organised in the Linux style, which became the folder principles in [../README.md](../README.md).

## Why

Repository age says little about whether an idea is useful. The lean rule says to add a check only after something went wrong, so ideas wait as candidates.

## Candidates

- **icm-architect:** a short entry file (under about 60 lines), stage contracts with a Check line, a stage context budget (about 8,000 tokens), "Do NOT load" lists, the walk test (see [../checks.md](../checks.md)), and a restructure routine of migration map, copy, verify, remove. Its scripts conflict with the lean rule unless kept optional.
- **BMAD v7.2 (reviewed 2026-12-09, not adopted):** EARS requirement wording, ASD-STE100 clarity rules, `spec_lint.py` and `tickets.py trace`. They are written for software requirements, and BMAD keeps narrative documents in plain voice. The scripts need `uv`, Python and BMAD's ticket-tree folders, which conflicts with the lean rule, and we already trace criteria to steps by hand in the plan table. The idea of stable IDs carried unchanged to the end was taken ([D05](d05-debate-default.md)). Revisit if plans start to contain real requirement statements.
- **OpenSpec v2.3.0 (reviewed 2026-12-09, not adopted):** lifecycle actions (reusable instructions at six checkpoints around create, apply and archive, set in `openspec/config.yaml`, run `auto` or `suggest`). They need the OpenSpec CLI and its change folders, and upstream states they are not enforced. We already ask opt-ins each time (rule 6) and gate with approval lines in the plan, so they add nothing we lack. Two sentences of its guidance are worth remembering when a plan step touches an outside system: say what to do when an input is missing or a tool is unavailable, and make the step safe to repeat. Not added to the template because no plan has needed it yet. Also seen in v2.2.0: skills may ship a `references/` folder opened only when a task needs it, the same disclosure pattern as our indexes.
- **mcpfs:** files as progressive disclosure, tool catalogs as browsable files instead of loaded schemas, and skills delivered over MCP as a later channel. Its warning applies here: whoever can run a mounted tool acts with the backend's credentials, which matters for Jira and Confluence writes.

## Sources

- github.com/Fission-AI/OpenSpec, release notes v2.2.0 and v2.3.0 (read in full), lifecycle guide and `skills/openspec-verify-change/SKILL.md` on main, and the commit list since v2.3.0, read 2026-12-09. Not read: the configuration reference and the CLI source. Tracked as DEP-003.
- github.com/bmad-code-org/BMAD-METHOD, release notes v7.2.0 and v7.2.1 (read in full) and the skill files at tag v7.2.1, read 2026-12-09. The tags v7.1.0 and v7.2.1 share no history, so no diff was possible. Not read: the source of the two scripts, `tools/ticket-tree-rules.md`, and anything on main after the release. Tracked as DEP-002.
- github.com/RinDig/icm-architect (MIT, last push 2026-10-24), read 2026-12-09. Its paper (arXiv 2603.16021, March 2026) is outside the window and its results are unconfirmed.
- github.com/openai/mcpfs (Apache-2.0, created 2026-12-01), read 2026-12-09. A Linux-only developer demo, "not production ready".
- Both are tracked in [../dependencies.md](../dependencies.md) (DEP-004, DEP-005).
