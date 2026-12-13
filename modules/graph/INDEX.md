# Module: graph (graphify)

**State: on by default** in every host that uses ai-playbook ([decisions/d09-graph-default-on.md](../../decisions/d09-graph-default-on.md)). The install step asks once per host whether to switch it off and writes the answer in the "Method settings" of the host's `PROJECT.md`.

Graphify turns code into a queryable graph of files, symbols and calls. An agent asks the graph how things connect and gets a small, precise answer instead of reading many files. It is not a text search: it answers "who calls this" and "what breaks if I change it", not "which paragraph mentions X".

**Status: tested in scratch folders on 2026-12-09** with graphifyy 0.9.129 (results in [tests/graph-test.md](../../tests/graph-test.md)). The first real host was a private knowledge-base repository, set up on 2026-12-13 with the document pass through the Claude session ([setup.md](setup.md), [tests/graph-test.md](../../tests/graph-test.md)). A Markdown-only host gets an empty graph until the document pass is approved.

| File | Holds | Read it when |
|---|---|---|
| [use-graph.md](use-graph.md) | When to query the graph, update after edits, stale-graph rule | Exploring or changing code |
| [setup.md](setup.md) | Prerequisites, pinned install, first build, ignore file | Installing into a host |
| [privacy.md](privacy.md) | What stays local, what needs a yes | Before any document, PDF or image goes into the graph |

**Do not load** `graphify-out/` files whole. The graph can be several megabytes; query it instead.
