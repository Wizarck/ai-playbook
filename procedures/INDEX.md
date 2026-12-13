# Procedure index

Read this first. It says which procedure to follow and how deep to go. Procedures stay near 150 lines each. This file is a stub: it holds the structure and the decisions already taken, nothing more.

## Which procedure

| Situation | Follow |
|---|---|
| A goal is given or still unclear | [debate.md](debate.md) |
| An approved goal needs a plan | [plan.md](plan.md) |
| An approved plan is to be carried out | [execute.md](execute.md) |
| Something found during execution changes the goal or the plan | Stop, record it in `LOG.md`, go back to the matching procedure |

| Any question about how code is structured (callers, dependencies, blast radius) | [modules/graph/INDEX.md](../modules/graph/INDEX.md), on by default |

| A dependency row in `dependencies.md` is past its due date, or the owner asks to check for updates | [update-check.md](update-check.md) (maintenance of the method, read-only) |

Shared material: [rules.md](../rules.md) (the rules that always apply), [contracts/](../contracts/) (file formats), [checks.md](../checks.md) (how to tell the output is right).

## Depth tiers

Propose a tier at the start and ask the owner to confirm it with a selection prompt, one option per tier with its cost ([rules.md](../rules.md), rule 6). Write the answer in the project's `LOG.md`. The owner can change it at any time.

| Tier | Use when | Debate | Plan | Execute |
|---|---|---|---|---|
| Quick | Small, reversible, one person's decision | One conversation, no cold-reader pass | Short list, gates only for outward writes | Verify each step against its criterion |
| Standard | The default | Conversation plus cold-reader passes on the draft goal | Full plan template, one review | Verify against the goal, acceptance verdict |
| Thorough | Wide impact, org change, many teams | As Standard, plus an opt-in independent-subagent round | Plan review by a reader who has not seen the goal debate | As Standard, re-verify cited facts before applying |

If the whole job fits in one saved prompt, say so instead of running the procedure.

## Open points

- The exact content of each tier is a first proposal from the upstream review of 2026-12-02; it is not tested ([decisions/d05-debate-default.md](../decisions/d05-debate-default.md)).
