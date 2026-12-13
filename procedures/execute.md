# Execute: carry out an approved plan and verify it against the goal

Stub. It holds the agreed structure; the working text is written when the first approved plan exists.

**Input:** an approved `PLAN.md` revision. **Output:** completed steps with evidence, updated step state in `PLAN.md`, an acceptance verdict. **Done when:** the verdict is recorded and the owner has seen it.

## Before starting

- Check the approval line names the plan version in front of you. If the plan changed since, stop: approval is per version.
- Re-verify the facts the plan cites that the steps depend on. One or two drifts: note them and continue. Three or more: stop and return to [plan.md](plan.md).

- Before a step reads or writes an outside system, read its row in `PROJECT.md` and use the way it names. If that way is not available, say so and ask; do not look for another.

## For each step

1. Hand the step to a subagent with a brief ([contracts/subagent-brief.md](../contracts/subagent-brief.md)) that states the rules and has a mandatory Deviations section.
2. Treat the output as a proposal. Only the owner changes the goal or the plan.
3. Verify with fresh evidence: run the check and quote the result. After writing a file or an outward record, read it back; acceptance by a tool is not proof it was stored.
4. At a gate, stop and show the draft. Record the step state in `PLAN.md`.
5. Stop after two reworks of the same step and ask one concrete question.

## Verification honesty

- Say "not applicable" when a check does not apply and "not verified" when it was not run. Never write "clean" for a check that did not happen.
- Every subagent returns what it did not read or verify; the orchestrator passes that on.

## Acceptance verdict

Write one of: **Accepted**, **Accepted with open items** (list them), **Rejected** (say which goal criterion failed). The verdict is judged against the goal's success criteria, not only against the steps.

- **Results first, by ID.** Before the verdict, fill the "Result at close" column of the plan's criteria table: for each criterion ID, **met**, **not met** or **not verified**, with the evidence. Then write the verdict in `LOG.md` and cite the criteria by the same IDs, unchanged from the goal.
- **Unfinished work cannot be Accepted.** If any step of the approved plan is not done, the verdict is **Rejected**, unless a new approved plan revision removed that step.
- **Update the project index.** After the verdict, set the project's status and phase in the host's project index ([contracts/state-files.md](../contracts/state-files.md)). The same applies whenever the phase or status changes during execution.
- **A check that did not run is not a result.** Mark the criterion **not verified**, say the check was unavailable, and do not infer a verdict from the missing data. A criterion left not verified is listed as an open item and is never counted as met.
