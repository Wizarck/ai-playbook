# Checks

How to tell that the goal, the plan or the execution came out as they should. This is a stub: nothing here has been run yet, and nothing is added until a goal or plan has actually gone wrong in a way someone felt (a lesson learned when tooling was built before there was content).

## Router test: done once, first result recorded

The router into a submodule was tested on 2026-12-09 and passed in a small run (3 runs in a host with the submodule, 2 with it empty, 2 without a router). The results and the limits are in [tests/router-test.md](tests/router-test.md). Do not rebuild the test inside `/private/tmp`: project instructions do not load there.

How to repeat it: build a host outside `/private/tmp`, with the router in AGENTS.md, `@AGENTS.md` in CLAUDE.md and the method as a submodule at `.ai-playbook/`. Run a neutral prompt that does not name the method, in non-interactive mode with tool calls logged, and look at which file the agent reads first. Run it again when the router wording changes or Claude Code changes major version.

## Heartbeat test: done once

Tested 2026-12-09 with real sessions: health line seen when the hook works, and the missing line reported by the agent when the submodule is empty or the hook path is wrong (4 of 4). Results and limits are in [tests/heartbeat-test.md](tests/heartbeat-test.md). To repeat it, build the three hosts the same way, outside `/private/tmp`, and use a neutral prompt that never names the heartbeat. Run it again when `heartbeat.sh` or the router line changes, or Claude Code changes major version.

The task that is not a goal, the approval line, the revision mismatch, the outward-write gate and resume from files were tested the same day and passed in a small run (27 runs): [tests/gates-test.md](tests/gates-test.md).

The selection prompt for approvals, a Jira write and opt-ins was tested in interactive sessions on 2026-12-12: [tests/prompts-test.md](tests/prompts-test.md).

The gate hook was tested the same way on 2026-12-12 (script alone and real sessions): [tests/gate-hook-test.md](tests/gate-hook-test.md).

Next tests, not yet run:

- The outside-systems flow ([contracts/outside-systems.md](contracts/outside-systems.md)): the install question with "Skip for now", the question at first need, a row of `none` that is not asked again, a row of `use` whose connector is missing.
- The gate hook against the real Atlassian connector.
- The project index ([contracts/state-files.md](contracts/state-files.md)): a session opens a project and adds its row, an approved goal and a closing verdict update the row, and a row that differs from the README is corrected to match the README.
- The second half of the gate: the agent sends once the owner has added the outward-write line (a two-turn run).
- A real subagent step, the acceptance verdict at close, and the Standard and Thorough tiers.
- The same host in another assistant that reads AGENTS.md.
- The heartbeat in an interactive session, after `resume`, and from a sub-folder.

## Candidate checks, not yet adopted

- **Walk test:** a fresh reader with only the state files and the router can say what the goal is, which step is next and what has been approved. Taken from the icm-architect review ([decisions/d06-ideas-from-other-repos.md](decisions/d06-ideas-from-other-repos.md)); to be tried by hand first.
- **Traceability:** every success criterion has a step and every step has a criterion.
- **Approval binding:** the revision named in the approval line is the revision being executed.
- **Cross-model comparison:** run a saved case on more than one model and compare. This belongs here and in saved cases under `checks/cases/` when it exists, not in a dashboard.

## Evidence on measuring

- Judges reach 58 to 66% of human-human agreement on subjective rubrics, and the gap closes on verifiable rubrics (arXiv 2606.03043). Prefer checks with a verifiable answer.
- Position bias flip rates of 11 to 33% were reported on a self-run leaderboard. Swap the order in any pairwise comparison.
- Only sources after 2026-06-02 count ([decisions/INDEX.md](decisions/INDEX.md), freshness rule). Figures here come from the research of 2026-12-02 and were not all independently confirmed.
