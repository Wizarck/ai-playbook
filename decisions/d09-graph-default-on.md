# D09. Graphify is on by default, local and code-only

**Status:** decided by the owner 2026-12-09; tested in scratch folders on 2026-12-09, then built once on a real documents-only host on 2026-12-13 ([../tests/graph-test.md](../tests/graph-test.md)).

## Decision

Graphify is the first default module, at `modules/graph/`, in every host that uses ai-playbook. "Default" means the local, code-only graph. The install step asks once per host whether to switch it off and writes the answer in the "Method settings" of the host's `PROJECT.md`. Rule 6 does not apply to a default module.

Two limits keep the default safe, and the owner can lift either:

1. The semantic pass over documents, PDFs and images sends content to an LLM backend, so it is not default. It needs a yes per source, and the graph takes the sensitivity of its most sensitive input.
2. A host with no code gets an empty graph until that pass is approved. Default-on there means installed and checked, not useful.

## Why

- A graph answers "who calls this" and "what breaks if I change it" with a small result, instead of the agent reading many files.
- The owner wants it everywhere the method is used.
- The tool's own installers (`graphify install`, `graphify claude install`) are not run by default: the second adds a block to CLAUDE.md next to our router and writes hooks with absolute paths that break on another machine.
- `graphify-out/` is gitignored by default, because a code-only graph rebuilds for free.

## Sources

- github.com/Graphify-Labs/graphify (Apache-2.0) and PyPI `graphifyy` (double y), read 2026-12-09. Python `>=3.11.5,<3.15`; a release about every two days, so the pin matters ([../dependencies.md](../dependencies.md), DEP-001). A company sells a hosted product on top of it.
- Its README on privacy: code is parsed locally with tree-sitter; documents, PDFs and images go to a configured LLM backend; the hosted graph and hosted MCP send data to the vendor.
- The benchmarks are published by the vendor and were not re-run. Treat them as a signal, not proof.
- Test: [../tests/graph-test.md](../tests/graph-test.md), 2026-12-09.
- Procedures: [../modules/graph/INDEX.md](../modules/graph/INDEX.md).
