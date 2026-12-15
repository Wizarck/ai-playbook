# Debate: from a rough goal to an approved goal

Stub. It holds the agreed structure; the working text is written when the first real goal is chosen.

**Input:** a goal in the owner's words and any context files. **Output:** the goal section of the project README with measurable success, non-goals, risks and open questions, plus the decisions in `LOG.md`. **Done when:** the owner approves a numbered version of the goal.

## Default mode: conversation plus cold-reader passes

1. Restate the goal and list the open questions first. Ask one question at a time when the owner is answering.
2. Argue in one session with a contrarian cast: a role that wants the wildcard option, one that tests the level of ambition, one that kills weak points, one that splits the goal. The cast is an aid, not a rule; drop a role that adds nothing.
3. Run cold-reader passes on the draft goal. A cold reader gets only the draft and a brief ([contracts/subagent-brief.md](../contracts/subagent-brief.md)), never the earlier findings. Default is three passes from different directions in the Standard tier.
4. Merge by these rules:
   - A finding is set aside only on a stated ground, and every set-aside finding is listed so the owner can rescue it.
   - A finding that rejects the premise of the goal goes to the owner as a decision, not into the draft. Each such decision is asked on its own, one at a time, with a selection prompt that gives pros, cons and a recommendation ([contracts/approval-record.md](../contracts/approval-record.md)), and is not left as a list in the merged draft.
   - Findings stay out of the next pass's brief so the next reader stays cold.
5. Keep disagreement: positions are saved verbatim in `work/`, not averaged ([rules.md](../rules.md), rule 1).

## Opt-in mode: independent subagents

Ask the owner at the start of every debate whether to use it, in one short selection prompt that states the extra cost ([rules.md](../rules.md), rule 6). It is offered again whenever a debate reaches a point where independent views would help; the answer is never remembered across debates. Each subagent answers alone before seeing the others, with a different role and the same brief shape. This mode costs more and the evidence that it helps on goal work is weak ([decisions/d05-debate-default.md](../decisions/d05-debate-default.md)), so it is never the default.

## When the goal is approved

Update the project's row in the host's project index ([contracts/state-files.md](../contracts/state-files.md), "The project index"). A project that is not in the index yet gets its row now.

## Stop rules

- After two reworks of the same point without progress, stop and ask the owner one concrete question.
- A later round that only restates earlier positions means the debate is finished; say so.
