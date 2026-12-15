# State files

The method keeps its state in files of the host project, so any session or any model can resume. This repository holds no state of its own.

| What | Where | Notes |
|---|---|---|
| Goal | The project's `README.md`, section "Goal" | Numbered versions. If it grows large, the README becomes an index and the goal moves to its own file in the project. |
| Plan and step state | `PLAN.md` in the project folder (the gate hook reads the most recently changed one, up to three levels deep) | One file. Holds the plan revisions, the step table with state, and the approval lines. |
| Outside systems and method settings | `PROJECT.md` at the project root | The "Outside systems" table and the answers asked once at install ([outside-systems.md](outside-systems.md)). Listed in the host's AGENTS.md map. |
| Project index | The file `PROJECT.md` names under "Method settings" as the project index (a table with one row per project) | One row per project: ID, title, status, phase, updated, with a link to the project. The project's own README is the source; the row is a pointer and a summary. |
| Decisions and history | `LOG.md` in the project folder | Dated entries. Tier choice, set-aside findings, plan revisions, verdicts. |
| Long working material | `work/` in the project folder | Debate positions verbatim, cold-reader outputs, drafts. |

## Rules

- **The project index.** A host with more than one project names its index in `PROJECT.md`, under "Method settings", as the setting "Project index" (a file, or `none` for a host with a single project). The method updates the project's row, in the same working session, when a project is opened, when its goal is approved, when its phase or status changes, and at close. Editing the index is a change inside the repository, so it is not a gate. If the row and the project README differ, the README wins and the row is corrected. A project missing from the index is a gap: say so and add the row. The method never creates the index without asking: at install it offers to start one.

- A host whose project README has no "Goal" section says in `PROJECT.md`, under "Method settings", which sections hold the goal and how numbered versions are recorded. Entries the method writes in `LOG.md` follow the host's own format for that file.

- A correction or standing preference from the owner is written at once into a committed file of the right place: the host's conventions for a content rule, this method for a process rule. It is never kept only in a chat or in one computer's memory, because it has to apply on the next computer too.
- One fact, one place. The goal is not copied into the plan; the plan links to the goal version.
- The state files follow the host project's own content conventions: language, sensitivity labels, file names and sources. The host owns those; the method owns the process rules in [rules.md](../rules.md). Subagent output inherits the project's sensitivity.
- A host project that has no `PLAN.md` support yet needs its own conventions updated before the method is switched on there. This repository does not change a host project.
