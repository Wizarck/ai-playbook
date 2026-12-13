# Graphify test, 2026-12-09

Supports [D09](../decisions/d09-graph-default-on.md). **Works offline for code; empty for Markdown-only.**

## Setup

graphifyy 0.9.129, Python 3.14.10, macOS, installed with `uv tool install`. A tiny synthetic Python project and a copy of this repository's Markdown files, in scratch folders, with the backend off and no network call needed.

## Result

- **Code-only build works offline.** `graphify extract . --code-only` made a graph of 7 nodes and 12 edges from three files. `query`, `callers`, `path` and `def` answered correctly. A name that does not exist exits with code 4.
- **Update works with no LLM.** After adding code, `graphify update .` rebuilt the graph and the new function was found. `GRAPH_REPORT.md` appears after `update` or after `cluster-only . --no-label --no-viz`, not after `extract` alone.
- **A Markdown-only folder gives an empty graph without an LLM.** 24 Markdown files were found and none was indexed, with `--code-only` and with `GRAPHIFY_BACKEND=none`. A knowledge-base host gets nothing by default until the document pass is approved.
- **The git hook works.** `graphify hook install` wrote four git hooks, a `.gitattributes` line and a local merge-driver entry. After a commit the graph rebuilt in the background. `hook uninstall` removed them. The merge-driver entry holds an absolute path, so it is per machine. Uncommitted edits still need a manual update.
- **`graphify claude install` is not suitable as a default.** It adds a `## graphify` section to CLAUDE.md and writes `.claude/settings.json` hooks that call an absolute path under the user's home folder, which would break for a teammate. It was run in a sandboxed home folder, so nothing real changed.
- The query-log override (`GRAPHIFY_QUERY_LOG`) works.
- `ripgrep` is not installed on the test Mac, so `callers` skips its cross-check and warns that it may under-report.

## Not verified

The document pass (it needs an LLM backend and was deliberately not run), the MCP server and hosted graph, what the guard hooks do when `graphify` is missing, and the docs site.

## How to repeat

Install the pinned version in a scratch folder outside `/private/tmp`, build a small code project, and run the commands above. Repeat on every pin change ([../procedures/update-check.md](../procedures/update-check.md)).

## Addendum, 2026-12-13: first real host (a private knowledge-base repository), document pass through the Claude session

Not a test of quality, a record of one real build. 117 Markdown files (about 626 KB, 107 tracked and the rest new, uncommitted pages), `graphify extract . --backend claude-cli` with an empty connector list, then `cluster-only` with the same backend.

- First run: 4 chunks, 3 done. The Mac went to sleep during chunk 3 ("computer went to sleep mid-response"), so 37 files had no nodes. Graph written with 253 nodes, 377 edges, 13 communities. Tokens reported by graphify: 375k in, 93k out.
- Second run with `caffeinate`: only the failed chunk was retried, no warnings. Graph of 338 nodes, 490 edges, 23 communities (131k in, 25k out). Community naming: 45k in, under 1k out.
- The edges are 93% extracted, 6% inferred, 1% ambiguous, as the report says. The community names looked sensible (for example "Repository Instructions and Conventions", "MCP Server vs Skill Ownership"). No query was run against the graph, so its usefulness for answering questions is not tested.
- The graph file is about 236 KB for this corpus. `graphify-out/` is gitignored in the host.
