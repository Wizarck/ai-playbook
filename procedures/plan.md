# Plan: from an approved goal to an approved plan

Stub. It holds the agreed structure; the working text is written when the first real goal reaches this step.

**Input:** the approved goal (a numbered version). **Output:** `PLAN.md` built from [contracts/plan-template.md](../contracts/plan-template.md). **Done when:** the owner's approval line is recorded as in [contracts/approval-record.md](../contracts/approval-record.md).

## Steps

1. List the open questions first and get them answered or turned into steps.
2. Trace every step to a success criterion of the goal, and every criterion to at least one step. A criterion with no step is a gap; say so.
3. For each step give: owner or agent, dependencies, deliverable, how it is verified, and whether it is a gate.
4. Mark outward writes (anything that leaves the repository) as gates, with a draft produced before the gate. Check each system the plan touches in the "Outside systems" table of `PROJECT.md` ([contracts/outside-systems.md](../contracts/outside-systems.md)): ask if it is missing or `undecided`, and leave out the steps that need a system recorded as `none`, saying so in the plan.
5. Mark each gate `suggest` (stop and show) or `auto` (proceed and log). Outward writes are never `auto`.
6. Review the draft yourself before anyone else reads it: look for leftovers and contradictions after revisions, for steps that cannot work as written, and for a better way to do the work, checking the current upstream source of every tool or method and dating what you read. Put each doubt that remains to the human as [approval-record.md](../contracts/approval-record.md) says, before step 8.
7. Have the plan read by a reader who has not seen the goal debate, using the cold-reader brief. An empty review layer is never "clean": it means nobody looked.
8. Ask for approval of one numbered version. A change after approval is a new revision and needs a new approval line.

## Rules for this procedure

- Facts cited in the plan carry a source; the ones execution will depend on are re-verified before applying ([execute.md](execute.md)).
- Domain knowledge (how a system is used, KPI definitions) is read from the host project, never copied into this repository.
