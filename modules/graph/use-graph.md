# Using the graph

Stub. Applies only when `graphify-out/graph.json` exists in the host. If it does not exist, say so once and use normal search.

## Query first

For orientation and structure questions, ask the graph before grepping or reading many files:

- `graphify query "<question>"` for a scoped answer to a natural-language question.
- `graphify explain "<concept>"` for one concept.
- `graphify path "<A>" "<B>"` for the chain between two things.
- Terse lookups when you know the name: `graphify def NAME`, `callers NAME`, `callees NAME`, `importers FILE`, `tests NAME`, `outline FILE`.

Exit codes of the lookups: `0` an answer, `3` the name matched several nodes (pick one from the list, never guess), `4` no match.

## Keep it fresh

- After editing code and before committing, update the graph (`graphify update .`, no LLM) so the next question is answered from the current code.
- If the host has the git hook installed ([setup.md](setup.md)), the graph rebuilds in the background after each commit, checkout and merge. Edits not yet committed still need the manual update.
- Without the hook, update it after a `git pull` or branch change too.

## Do not trust it blindly

- The graph is a map, not the territory. Before stating a fact about code, open the file and check it.
- A stale graph misleads. If the working tree changed since the last build, update first or fall back to normal search.
- Go straight to the file when you already know where to edit; the graph adds nothing there.

## In briefs

Any subagent brief that asks for code exploration includes the query-first instruction in words ([contracts/subagent-brief.md](../../contracts/subagent-brief.md), step 4).
