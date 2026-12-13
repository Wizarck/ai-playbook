# D16. The host keeps one project index, and the method updates its row

**Status:** decided by the owner on 2026-12-13. Written, not yet tested in a session.

## Decision

- A host with several projects has one project index: a table with one row per project (ID, title, status, phase, updated, link). `PROJECT.md` names where it is, under "Method settings".
- The method updates the project's row when a project is opened, when its goal is approved, when its phase or status changes, and at close. This is an edit inside the repository, so it is not a gate.
- The project's README is the source. If a row differs from it, the README wins and the row is corrected.
- The method does not create the index silently. At install it offers to start one and creates it only after a yes. A host with one project records `none`.
- It is a rule in the procedures and a setting in `PROJECT.md`. It is not part of the heartbeat. A heartbeat check that compares the project folders with the rows is possible later, and is built only if rows are seen going stale ([D04](d04-observability-optional.md)).

## Why

- With many projects, an agent or a person must not read project by project to learn which exist. One table answers it.
- A table kept by hand drifts. The first host had one with no rule saying who updates it.
- A memory layer would infer the list from conversations and could miss or invent a project. A file is exact and can be read.

## Sources

- Owner decision, 2026-12-13, in the conversation.
- The first host's project table, conventions and project template, read 2026-12-13: a portfolio table of two rows and no rule on who maintains it.
- Text: [../contracts/state-files.md](../contracts/state-files.md), [../procedures/debate.md](../procedures/debate.md), [../procedures/execute.md](../procedures/execute.md), [../INSTALL.md](../INSTALL.md) step 3.
