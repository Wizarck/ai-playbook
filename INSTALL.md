# Install into a host project

The submodule steps were run in a scratch project on 2026-12-09 and worked; the graph steps were tested there too. An agent followed the router in a first small test ([tests/router-test.md](tests/router-test.md)); the harder cases are listed in [checks.md](checks.md). A fresh clone of a host leaves `.ai-playbook/` empty until `git submodule update --init` is run.

## Steps

1. In the host project, add this repository as a submodule at `.ai-playbook/` and pin it to a commit: `git submodule add <repository-url> .ai-playbook`, where the URL is this repository's own address.
2. Paste the block from [router/ROUTER.md](router/ROUTER.md) into the host's AGENTS.md, markers included. If the host uses Claude Code, check that its CLAUDE.md contains the line `@AGENTS.md`.
3. Check that the host's conventions allow `PLAN.md`, `LOG.md` and `PROJECT.md` next to the goal, list `PROJECT.md` in the host's AGENTS.md map, and update the conventions if needed ([contracts/state-files.md](contracts/state-files.md)). Where the host repeats a process rule that is now in [rules.md](rules.md), delete the copy and point to the rule. Name the host's project index in the "Method settings" of `PROJECT.md`: the file that lists its projects, or `none` if it has one project. If the host has several projects and no index, offer to start one (a table with ID, title, status, phase and updated) and create it only after a yes.
4. Set up the graph module, which is on by default: follow [modules/graph/setup.md](modules/graph/setup.md). Ask the owner once whether to switch it off for this host, and write the answer in the "Method settings" of `PROJECT.md`. A host with no code gets an empty graph until the document pass is approved ([modules/graph/privacy.md](modules/graph/privacy.md)).
5. Ask the owner, with a selection prompt (yes or no, local only, Claude Code only), whether to install the heartbeat (opt-in): if yes, follow [modules/observability/heartbeat.md](modules/observability/heartbeat.md). If no, skip it. Write the answer in the "Method settings" of `PROJECT.md`.
6. Ask about the outside systems ([contracts/outside-systems.md](contracts/outside-systems.md)): which systems does the project use (Jira, Confluence, GitHub or others)? For each one, ask with a selection prompt: "Yes, let's configure it", "No, work without it" or "Skip for now", and record the answer in the "Outside systems" table of `PROJECT.md`. If a row gives write access, offer the gate hook once ([modules/observability/gate.md](modules/observability/gate.md)).
7. Open a new session and ask the agent what the first step of the method is. A correct answer names `.ai-playbook/procedures/INDEX.md`. A wrong answer or silence means the router was not read.

## Update

Move the pinned commit deliberately: read what changed, then update the submodule pointer in its own commit.

## Remove

Delete the block between the markers in AGENTS.md and remove the submodule. The state files stay.

## Known unknowns

- The router and the heartbeat were tested only in non-interactive mode on one Claude Code version ([tests/](tests/INDEX.md)).
- A fresh clone of the host needs `git submodule update --init`. If the submodule is empty, the router's rule 5 makes the agent say so.
