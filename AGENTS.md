# ai-playbook: instructions for AI agents

This repository is the reusable method for debate, plan and execution work. Read [README.md](README.md) for the map, [decisions/INDEX.md](decisions/INDEX.md) for what was decided and why, and [tests/INDEX.md](tests/INDEX.md) for the tests run. Open one index, then only the page you need.

## Rules

1. English only: files, names, commit messages and chat replies.
2. Nothing company-specific. No real project names, people, tickets or figures from a host project.
3. Every decision page has a Sources section with a dated URL, paper or test, or is marked as inference or unverified. Evidence older than about 3 to 6 months is dismissed. Before using an idea from BMAD or OpenSpec, read the current upstream repository.
4. Keep it lean. No new scripts, validators or hooks, and no new folder, until something has gone wrong in a way someone felt. Ask before adding machinery.
5. The router in `router/ROUTER.md` stays at 10 lines or fewer and holds no policy. Procedures stay near 150 lines.
6. No secrets of any kind.
7. No GitHub remote, push or publish without the owner's explicit yes. Commit only when asked.
8. Do only what is asked. A yes to a decision is not a go-ahead to build.
