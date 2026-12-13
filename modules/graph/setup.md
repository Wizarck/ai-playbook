# Setting up the graph

Tested on 2026-12-09 in scratch folders with graphifyy 0.9.129 ([tests/graph-test.md](../../tests/graph-test.md)). The document pass was used once on a real documents-only host on 2026-12-13 (see below).

## Prerequisites (per machine, once)

- Python 3.11.5 to 3.14 and `uv`. On the test machine (macOS), `uv` and Python 3.14.10 were present.
- The official package is `graphifyy` (double y). Other `graphify*` packages on PyPI are not the project.

## Install

1. Install a **pinned** version: `uv tool install "graphifyy==<pin>"`. The pin lives in [dependencies.md](../../dependencies.md) (DEP-001) and nowhere else. Releases come about every two days, so never install "latest" in a host. The update check re-reads upstream every 14 days.
2. Check with `graphify --help`. If the command is not found, run `uv tool update-shell` and open a new terminal.
3. Do **not** run `graphify install` or `graphify <platform> install` yet. The upstream README says they write assistant instruction files, and the method already provides the instruction ([use-graph.md](use-graph.md)).

## Per host, once

1. Create a `.graphifyignore` at the host root that excludes confidential paths and anything not meant to be indexed. The tool also honours `.gitignore`.
2. Build the local code-only graph with `GRAPHIFY_BACKEND=none graphify extract . --code-only`, then make the report with `GRAPHIFY_BACKEND=none graphify cluster-only . --no-label --no-viz`. Nothing leaves the machine ([privacy.md](privacy.md)). If the host has no code, the graph is empty and that is expected.
3. Add `graphify-out/` to the host's `.gitignore`. A host that wants a shared graph commits it on purpose and says so in its `LOG.md`.
4. Optional, tested: `graphify hook install` rebuilds the graph in the background after each commit, checkout, merge and rewrite. It writes four git hooks and a local merge-driver entry, plus a `.gitattributes` line that only matters if the graph is committed. Ask the owner once per host. `graphify hook uninstall` removes it.
5. Note the pinned version and the date of the first build in the host's `LOG.md`.

## Document pass through the Claude session (used in the first real host, 2026-12-13)

Only after the owner has said yes for this host (name the files and the backend, see [privacy.md](privacy.md)).

1. Use the `claude-cli` backend: it runs `claude -p` under the user's own subscription, so no API key exists and nothing is written to a file. The headless `claude` backend in `graphify extract --help` needs an Anthropic API key instead, which is a different thing.
2. Start the sub-process with an empty connector list, or it inherits the user's own connectors (Jira, Confluence and others) and could touch them: `GRAPHIFY_CLAUDE_CLI_ARGS="--strict-mcp-config --mcp-config '{\"mcpServers\":{}}'"`.
3. Silence the vendor nudge with `GRAPHIFY_NO_TIPS=1 GRAPHIFY_NO_CTA=1`, and keep the Mac awake with `caffeinate -i`: in the first run the Mac went to sleep mid-response, one of four chunks failed and 37 of 117 files had no nodes. A re-run retries only what failed.
4. Run `graphify extract . --backend claude-cli`, then `graphify cluster-only . --backend=claude-cli --no-viz` to name the communities and write `GRAPH_REPORT.md`.
5. Exclude paths with `.graphifyignore` (the host's parked folders, drop zones, archives, `.ai-playbook/`). The default model for this backend is Opus.
6. The graph holds content derived from the documents, so it takes the host's highest sensitivity: keep `graphify-out/` gitignored.

Do not run `graphify claude install` as a default. It adds a second instruction block to `CLAUDE.md` and writes hooks with an absolute path to one user's machine into `.claude/settings.json`.

## Switching it off

Write "graph module: off" with the date in the "Method settings" of the host's `PROJECT.md`; the agent then skips this module in that host. To remove the tool from the machine, run `uv tool uninstall graphifyy`. Delete `graphify-out/` by hand; it is rebuilt for free.

## Optional extra

`ripgrep` (`rg`) is not installed on the test machine. Without it, `graphify callers` skips its cross-check and warns that it may under-report. Install it if callers matter.

## Still untested

The MCP server, how useful the graph is for answering questions (no query was run against the first real graph), and what the tool's guard hooks do when `graphify` is missing. See [tests/graph-test.md](../../tests/graph-test.md).
