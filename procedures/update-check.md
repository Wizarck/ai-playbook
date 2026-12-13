# Update check: are the outside things we use still current and safe?

Maintenance procedure for the method itself. It covers every row of [dependencies.md](../dependencies.md). It only reads; it never installs, updates or edits a pin on its own.

**Run it when:** the owner asks, or a session starts on ai-playbook (or reaches the graph module in a host) and a row is past its due date. Say which rows are overdue before doing anything else. A check that finds nothing is still recorded.

**Output:** a short report to the owner and updated dates in `dependencies.md`. **Done when:** every due row has a new "Last checked" and "Due", and the owner has seen the report.

## Steps

1. **List what is due.** Read `dependencies.md` and pick the rows whose Due date has passed, plus any the owner names.
2. **Read upstream, read-only.** These public lookups need no token:
   - Repository facts: `gh api repos/<owner>/<repo> --jq '{full_name,license:.license.spdx_id,pushed:.pushed_at,archived}'`
   - Latest releases: `gh api repos/<owner>/<repo>/releases --jq '.[0:3][]|"\(.tag_name) \(.published_at)\n\(.body[0:1400])"'`
   - Python packages: `curl -s https://pypi.org/pypi/<package>/json | jq -r '.info.version, .info.requires_python'`
   - Documentation pages: fetch the page and note its version gate or date.
3. **Check for alarms** (see the table below). Any alarm stops the routine and goes to the owner first.
4. **Read the notes for the span** between "Pinned or reviewed" and "Latest seen", not just the newest release. Say how much of each release note you read; notes are often cut by the tool.
5. **Classify** each row:
   - **Current:** no release, or a release that touches nothing we use.
   - **Review:** a newer release touches something we use or took an idea from.
   - **Alarm:** something in the table below changed.
6. **Report** one table to the owner: row, what moved, class, what you did not read, and a proposed action. Ask which to act on ([rules.md](../rules.md), rule 6).
7. **Record.** Update "Latest seen", "Last checked", "Due" and "Status" for every row you checked.
8. **Act only with a yes.** For an installed tool, test the new version in a scratch folder, then move the pin in `dependencies.md` as its own change. For an ideas-only row, re-read the upstream files our text is based on, edit the affected text and note the review in the Sources of the decision page it affects. Either way, move "Pinned or reviewed" last.

## Alarms

| Signal | Why it matters |
|---|---|
| The repository was renamed or moved owner (graphify moved to a new organisation) | Could be a normal move or a takeover. Confirm from the project's own README and the package page that they point to each other. |
| The licence changed or the licence file differs from the repo metadata | Graphify changed from MIT to Apache-2.0 before. A new licence may not allow our use. |
| The repository is archived, or the last push is older than 6 months | The project may be dead. Our freshness rule dismisses it. |
| The PyPI package name, owner or upstream links changed, or a lookalike appears | Supply-chain risk. The real graphify package is `graphifyy` with a double y. Never run an install to "check". |
| The supported Python range changed so it excludes ours | The tool will stop installing. |
| A release adds a network call, telemetry or a hosted dependency | Breaks the privacy limits in [modules/graph/privacy.md](../modules/graph/privacy.md). |
| The owner's own rules say otherwise (trademark, no-AI-use notices) | The row's note carries it. |

## How it recurs

Nothing runs on its own while no session is open, so the schedule is the **Due column**:

- Every session that touches ai-playbook reports overdue rows first. This needs no machinery and always works.
- The optional heartbeat in the observability module can print "dependencies overdue: N" at session start, computed from the Due column by a small shell command. Built in [modules/observability/heartbeat.sh](../modules/observability/heartbeat.sh) as `deps_overdue`; it reads the pinned copy of `dependencies.md`, so it is only as fresh as the pin.
- A recurring in-session job (`/loop`, or a cron entry) can repeat the check while one long session stays open. These jobs live only in that session and expire after 30 days, so they are a convenience, not a schedule.
- A scheduler outside Claude (launchd, GitHub Actions) would need a script or a remote, which conflicts with the lean rule today. Revisit only if the Due column proves too easy to forget.

## Limits

- Release notes can be long; say what was cut. Absence of a note about a change is not evidence there was none.
- Stars and download counts are not a quality signal and are not used here.
