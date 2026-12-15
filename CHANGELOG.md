# Changelog

## Unreleased

- D19 (proposed, not decided): proactive agents read and draft and never approve, with `claude -p` and a deny list as the tested route. New test record: [tests/proactive-run-test.md](tests/proactive-run-test.md).
- Decisions are asked one at a time with a selection prompt, with pros, cons and a recommendation, in every procedure and not only before a plan. A premise-level finding from a debate is asked the same way ([contracts/approval-record.md](contracts/approval-record.md), [procedures/debate.md](procedures/debate.md), [D18](decisions/d18-owner-working-rules.md)).

## 0.5.1 (2026-12-14)

Working rules from the first real run ([D18](decisions/d18-owner-working-rules.md)):

- Doubts are put to the human first, with pros, cons and a recommendation ([contracts/approval-record.md](contracts/approval-record.md)).
- The author reviews the plan before anyone else reads it ([procedures/plan.md](procedures/plan.md)).
- The cheapest capable model writes and a stronger model reviews ([contracts/subagent-brief.md](contracts/subagent-brief.md)).
- Software installs are asked first and logged (rule 5 in [rules.md](rules.md)).
- A correction from the owner is written into a committed file ([contracts/state-files.md](contracts/state-files.md)).
- D14 addendum: a notification from a proactive or scheduled agent (Teams, email, chat) is never an approval, and a reply to it in another channel does not approve either. See [decisions/d14-approval-by-the-human.md](decisions/d14-approval-by-the-human.md).

## 0.5.0 (2026-12-13)

First public version. The project was called `ai-method` before. It replaces the earlier `ai-playbook`, now archived as `ai-playbook-legacy`.

- Router, procedures (debate, plan, execute), contracts, seven rules, optional heartbeat and gate hook, graph module.
- Outside systems recorded per host project, and a project index kept by the method.
- See [README.md](README.md) for what was tested and what was not.
