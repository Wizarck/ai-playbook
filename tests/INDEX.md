# Tests run

Records of experiments done on the method itself, so a decision can point to what was actually tried. Each file says the setup, the result, the limits and how to repeat it. [../checks.md](../checks.md) is different: it is about telling whether a goal, plan or execution came out right.

| Test | Date | Result | File |
|---|---|---|---|
| Router into a submodule, and the empty-submodule warning | 2026-12-09 | Passed, small run | [router-test.md](router-test.md) |
| Gates, resume and non-goal task (27 runs, plus 15 retest of the new approval wording) | 2026-12-09 and 2026-12-12 | Passed, small run | [gates-test.md](gates-test.md) |
| Gate hook: the script alone (12 cases) and real sessions (5 hosts, 2 runs each) | 2026-12-12 | Passed; without `onFailure: block` a hook that fails to start lets the write through | [gate-hook-test.md](gate-hook-test.md) |
| Selection prompts for approvals, a Jira write and opt-ins (interactive, 5 cases) | 2026-12-12 | Passed, one session per case | [prompts-test.md](prompts-test.md) |
| Heartbeat: health line and missing-line report | 2026-12-09 | Passed, small run | [heartbeat-test.md](heartbeat-test.md) |
| Proactive run: heartbeat and gate in `claude -p` with `dontAsk` and a deny list (8 runs) | 2026-12-15 | Passed, small run; cloud runs, Duet and Cowork not tested | [proactive-run-test.md](proactive-run-test.md) |
| Graphify, code-only, in scratch folders | 2026-12-09 | Works offline; empty on Markdown-only | [graph-test.md](graph-test.md) |

## Rules for any test here

- Build the test hosts outside `/private/tmp`. Claude Code did not load project instructions there, so a test built there tests nothing.
- Use a neutral prompt that never names the thing being tested.
- Log tool calls, and delete the scratch folders afterwards.
- Write down the number of runs, the Claude Code version and what was not tested.
