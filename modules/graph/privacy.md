# Graph privacy

Source: the upstream README, checked 2026-12-09. Not independently tested.

## On by default (stays on the machine)

- Code files are parsed locally with tree-sitter. No LLM, no network. A code-only build needs no API key.
- Audio and video are transcribed locally.
- The upstream project reports no telemetry.

## Needs a yes per source

- **Documents, PDFs and images** go through a semantic pass that sends their content to an LLM backend: a configured API, the `claude` CLI under the user's own subscription, or a local Ollama. In a host with confidential material this is a data-sharing decision, not a setup detail.
- Before saying yes, name the files, name the backend, and check the host's sensitivity labels and any open question with the company's security team. The yes goes in the "Method settings" of the host's `PROJECT.md`, with the reason the owner gave.
- The graph takes the sensitivity label of its most sensitive input.
- To keep the pass off by hand, set `GRAPHIFY_BACKEND=none` or use `--code-only`.
- For data that must stay local, the only upstream-documented fully local backend is Ollama (not installed on the test machine). Kimi routes to servers in China and is not to be used.

- The `claude-cli` backend starts `claude -p` under the user's own subscription. Without an empty connector list (see [setup.md](setup.md)) that sub-process can reach every connector the user has.

## Never by default

- The hosted graph and the hosted MCP service run by the vendor. They send data to a third party.
- Any API key written into a host file. Keys stay in the environment or the keychain.

## Query log

Every query is logged on the machine to `~/.cache/graphify-queries.log` as JSON lines (time, question, corpus, nodes returned, duration), without the full answers. It is a free usage signal for the observability module. Questions can contain sensitive words, so treat the log as private and never copy it into a host. `GRAPHIFY_QUERY_LOG_DISABLE=1` switches it off.
