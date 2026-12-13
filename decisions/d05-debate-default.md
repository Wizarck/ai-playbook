# D05. Debate: one session plus cold readers

**Status:** decided 2026-12-09. The procedure is written but has not been run on a real goal.

## Decision

The default debate is a conversation in one session with a contrarian cast, followed by cold-reader passes: readers who get only the draft and a brief, never the earlier findings. Independent subagents are an opt-in. Every opt-in is asked each time it is possible (rule 6, [../rules.md](../rules.md)).

## Why

- BMAD, the method we borrowed the idea from, made a single model voicing all personas its default because its own blind tests favoured it over real subagents. Independence moved to the critique step.
- Studies in the window say most of a debate's gain comes in the first exchange, that later rounds drift and herd, and that matched compute removes most multi-agent gains.
- So a cheap single-session debate with cold readers is the safer default, and keeping subagents as an opt-in costs one paragraph and lets the owner test it on a real goal.
- **This is inference.** None of these studies is about goal-setting for internal business services.

## Sources

- BMAD PR #3234 (2026-11-19) and release v7.1.0 (2026-11-30). BMAD is the vendor of its own method. Reviewed again 2026-12-09 at v7.2.1 ([../dependencies.md](../dependencies.md), DEP-002): party mode still defaults to `session` ("subagent" is described as slower, costlier and usually a weaker conversation); cold-reader pushes still default to three, with findings kept out of the next briefs; the Quick, Standard and Thorough tiers exist upstream only for the depth of the final review, so our tiers across debate, plan and execute are an extension; the verdict wording is unchanged. Two ideas from the v7.2 verdict rules were taken in our own words: unfinished work cannot be Accepted, and a check that did not run is not a result ([../procedures/execute.md](../procedures/execute.md)).
- BMAD's TRADEMARK.md (first 1,500 characters read, 2026-12-09) allows referring to BMad to describe compatibility or integration and forbids using the name as a product, service or company name. We name it only as a source and use our own names. GitHub's licence detector shows "NOASSERTION" because a trademark notice is appended to the LICENSE file; the text is still MIT.
- PACE, arXiv 2611.17610 (2026-11-13): matched compute removes most gains. Paper confirmed, figure not.
- arXiv 2609.35875: about 90% of the gain comes in the first exchange; personas cost 2 to 7 points.
- arXiv 2610.30769: later rounds drift and herd.
- arXiv 2611.19652: an LLM facilitator raised correct consensus from 32.6% to 56.5% (N=414).
- arXiv 2610.08875: the same skills helped some configurations and hurt others on 36.78% of tasks.
- Recheck all by 2027-03-09. Dismissed as older than the window: the 2023 to 2025 debate studies.
