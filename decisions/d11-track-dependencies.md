# D11. Every outside dependency is tracked and checked

**Status:** decided at the owner's request 2026-12-09; the first check was run the same day.

## Decision

Everything outside this repository that the method uses, borrows from or relies on has a row in [../dependencies.md](../dependencies.md) with a due date. [../procedures/update-check.md](../procedures/update-check.md) re-reads upstream, read-only, and reports. Nothing updates itself, and a pin moves only with the owner's yes.

## Why

Graphify releases about every two days and BMAD and OpenSpec change within weeks. Without a schedule the method would quietly fall behind or drift from the ideas it was built on. The schedule is the Due column, reported at the start of any session that touches ai-playbook.

## What is and is not built

- Built: the registry, the procedure, and the heartbeat's `deps_overdue` count ([../modules/observability/heartbeat.md](../modules/observability/heartbeat.md)).
- Not built: a scheduler outside Claude. A session-only cron job expires after 30 days and does not persist, so it is a convenience, not a schedule. A scheduler would need a script or a remote, which conflicts with the lean rule today.

## Sources

- First run, 2026-12-09: BMAD was found at v7.2.1 and OpenSpec at v2.3.0, both newer than reviewed. Both reviews were done the same day (DEP-002, DEP-003).
