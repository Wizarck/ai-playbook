# D18. Working rules from the first real run

**Status:** decided by the owner on 2026-12-14, in the conversation. Written, not tested.

## Decision

- Doubts are put to the owner with a selection prompt, with pros, cons and a recommendation, before a plan is submitted.
- The same holds for any decision in any procedure, for example a premise-level finding in a debate: one question at a time, with pros, cons and a recommendation, never a list in a reply (added 2026-12-15, after a debate in a host project ended with a "Decisions for the owner" list).
- The author reviews the draft plan and researches better ways, with dated upstream checks, before anyone else reads it.
- Subagents use the cheapest model that can do the job, and a stronger model reviews.
- Installing software is asked first, with the reason and the way back, and the versions are logged.
- A correction from the owner is written into a committed file at once, so it travels to another computer.

## Why

- The owner said they do not want to repeat the same instruction, and that rules kept on one computer are lost on the next.
- A cheap writer with a strong reviewer lowers cost, and the review catches the errors the cheap writer makes. This is an inference. The first real test is the pilot batch of the host project that raised it, and the result is not known yet.

## Sources

- Owner instructions, 2026-12-14, in the conversation.
- Inference, unverified: that the cheap-writer, strong-reviewer split keeps the error rate acceptable. To be tested by the pilot in the host project.
