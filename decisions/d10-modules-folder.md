# D10. Add-ons live under `modules/`

**Status:** decided 2026-12-09.

## Decision

Add-ons go under `modules/`, not `optional/`. Each module's `INDEX.md` says whether it is on by default (graph) or opt-in (observability), and an opt-in module is not read unless the owner said yes.

## Why

"Optional" was wrong for graph, which is on by default. A neutral folder name lets each module say its own state. It follows the Linux-style folder principles in [../README.md](../README.md): add-ons sit apart from the core, like `/opt`.

## Sources

- Owner's decisions of 2026-12-09 on graph and the folder style.
