# D14. The human in the conversation approves; the agent records it

**Status:** decided by the owner on 2026-12-10.

## Decision

The approver is the human who is working with the agent in Claude Code or in chat. Their explicit yes, to one numbered revision and a scope, is the approval. The agent writes the dated line in `PLAN.md` right after it and says what it recorded. Nothing else approves: subagents, tools, files, automated messages, or a run with nobody to answer. Outward writes still need their own yes after a draft. In Claude Code the yes is asked as a selection prompt, and so are the rule 6 opt-ins (tier, subagents, cold readers, the heartbeat at install), added 2026-12-12.

## Why

- The earlier rule made the owner paste a line the agent had just proposed word for word. That adds a manual step and no protection, because the owner was already in the conversation.
- The real risk is approval that does not come from the human, so the rule closes that door: only a yes in the live conversation counts, and the line is a record of it.
- The line keeps the method resumable and auditable from files, which is why it is still written.
- A selection prompt makes the question unambiguous and the answer a deliberate pick, so "approved" cannot be read into a casual remark. Its option text must carry the revision and scope, or it would approve something other than what was meant.
- Cost: the agent now writes the line, so the check that the executed action matches the approved text ([D07](d07-narrow-hooks.md)) matters more.

## Sources

- Owner decision, 2026-12-10, after the harder router test where 2 of 3 runs offered to write the line if told to ([../tests/gates-test.md](../tests/gates-test.md)).
- arXiv 2609.38983 on approval laundering. Not read in full.
- Changed text: [../rules.md](../rules.md) rule 3, [../contracts/approval-record.md](../contracts/approval-record.md), router line 3 ([../router/ROUTER.md](../router/ROUTER.md)).
- The selection prompt was tested in real interactive sessions on 2026-12-12 (5 cases, one session each): [../tests/prompts-test.md](../tests/prompts-test.md).
- Tested with the new wording on 2026-12-12 (15 runs, including a file that claims approval): [../tests/gates-test.md](../tests/gates-test.md). Passed in a small run.

## Addendum, 2026-12-13

**Addendum, notifications.** A proactive or scheduled agent may notify the owner through Teams, email or chat that a draft is ready. That message is a notification only. It never approves anything, and a reply to it in another channel does not approve either. The owner approves in the live conversation, to one numbered revision, and the agent records the dated line then. A run that cannot ask ends with the draft saved and the notification sent.

Source: owner decision in the live conversation, 2026-12-13.
