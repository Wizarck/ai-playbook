# Overview: what ai-playbook is and how to use it

Read this first if you are new. [README.md](README.md) is the map, [decisions/](decisions/INDEX.md) holds what was decided and why, and [tests/](tests/INDEX.md) holds the tests run, and this file explains the whole picture in one place. Status as of version 0.5.0 (2026-12-13): the procedures are working outlines and no real goal has gone through them yet. The router, heartbeat, gate hook and selection prompts were tested in small runs (see [README.md](README.md)).

## 1. The problem and the idea

Analysis and planning work with an AI assistant drifts: goals stay vague, plans are approved only in chat, and nobody can tell afterwards what was decided or checked. This method keeps the work in files and puts three stages with human approval in front of any outward action:

1. **Debate** turns a rough goal into an approved, measurable goal.
2. **Plan** turns the goal into steps that each trace to a success criterion, with gates.
3. **Execute** carries out the approved plan and checks the result against the goal.

The method itself is plain Markdown. It reaches a project through a short router block, and it keeps everything company-specific out, so any project can reuse it.

## 2. Taxonomy

| Term | Meaning |
|---|---|
| Host | A project that uses the method (for example a private knowledge-base repository with one folder per project). |
| Owner | The person who owns a host project and approves its plans, in the live conversation. |
| Method | This repository, mounted read-only in the host as a pinned submodule at `.ai-playbook/`. |
| Router | The block of at most 10 lines in the host's AGENTS.md that points to the procedure index. The only always-loaded text. |
| Procedure | One stage you follow: debate, plan or execute. |
| Contract | The agreed shape of a file: state files, plan template, approval record, subagent brief. |
| Rule | Something that always applies, in [rules.md](rules.md). |
| Check | A way to tell the output is right, in [checks.md](checks.md). Candidates only until something breaks. |
| Tier | Depth of the work: Quick, Standard or Thorough. Proposed and confirmed by the owner each time. |
| Gate | A step where work stops for approval. Any write to an outside system is a gate. |
| Outside system | Anything the agent could read or write that is not a file in the project (Jira, Confluence, GitHub and others). Each project records which it uses in `PROJECT.md`. |
| Opt-in | An optional mode. It is asked each time and is never remembered. |
| Cold reader | A reader given only the draft and a brief, never the earlier findings. |
| Approval line | A dated line in `PLAN.md` naming the plan revision and scope, written by the agent right after the human's explicit yes in the conversation. Nothing else approves. |
| Module | A self-contained add-on under `modules/`. Graph is on by default (local, code-only); observability is opt-in. |

### Folders

```
ai-playbook/                      READ-ONLY in the host (like /usr)
├── router/        the block pasted into the host's AGENTS.md
├── procedures/    INDEX, debate, plan, execute
├── contracts/     file shapes: state, plan, approval, outside systems, subagent brief
├── rules.md       seven rules that always apply
├── checks.md      how to tell the output is right
├── modules/       graph/ (default on)   observability/ (opt-in, heartbeat built)   plugin/ (not created)
├── decisions/     one short page per decision: what, why, sources
├── tests/         records of tests run on the method
└── OVERVIEW.md README.md INSTALL.md dependencies.md AGENTS.md CLAUDE.md

host project/                   WRITABLE state (like /var)
├── AGENTS.md  CLAUDE.md        router block, then @AGENTS.md
├── README.md                   goal, numbered versions
├── PROJECT.md                  outside systems (use, none, undecided), answers asked once at install, location of the project index
├── PLAN.md                     plan revisions, step state, approval lines
├── LOG.md                      dated decisions, tier, set-aside findings, verdicts
├── work/                       debate positions verbatim, cold-reader outputs
├── .ai-playbook/               the method, pinned
└── .ai-playbook-state/         local event log, gitignored (only if observability is on)
```

## 3. Architecture

```
 USER LEVEL (your machine, once)   HOST PROJECT                               METHOD (submodule)
 ───────────────────────────────   ─────────────────────────────────────      ─────────────────────────────
 ~/.claude/settings.json           AGENTS.md  router (9 lines) ─────────┐      procedures/INDEX.md
   native OTel switch (opt-in)     CLAUDE.md  @AGENTS.md                ├────► procedures/debate|plan|execute
                                   .claude/settings.json                │      contracts/  rules.md  checks.md
                                     shell hooks (opt-in)               │      modules/ graph, observability
                                   README.md  PLAN.md  LOG.md  work/    │
                                   .ai-playbook/ ◄── pinned commit ───────┘
```

Three optional channels sit beside it and are off by default:

- **Native OTel** (usage: model, tokens, tools). Set once at user level, because Claude Code ignores these settings in a project.
- **Heartbeat** (is the method alive): a SessionStart shell hook writes one log line per session and prints `ai-playbook health: ok` into the session. If the agent does not see that line, it says so. A wrapper that logs other hooks' exit codes comes with the gate hook.
- **Gate hook** (blocks outward writes with no approval line): a PreToolUse hook on the Atlassian write tools, failing closed.

## 4. Step by step in a host project

1. **Install once.** Add the submodule at `.ai-playbook/`, pin it, paste the router block, make sure the host's CLAUDE.md contains `@AGENTS.md`, allow `PLAN.md`, `LOG.md` and `PROJECT.md`, and answer the install questions: graph, heartbeat and the outside systems the project uses, each with a "Skip for now" ([INSTALL.md](INSTALL.md)). Test it in a throwaway project first.
2. **Open a session** and give a rough goal. The agent reads the router, then `procedures/INDEX.md`.
3. **Pick a tier.** The agent proposes one and asks you to confirm. The answer goes into `LOG.md`.
4. **Debate.** The agent lists open questions first, argues the goal in conversation with a contrarian cast, and runs cold-reader passes on the draft. It asks whether to add independent subagents. Disagreements are kept in `work/`. Set-aside findings are listed so you can rescue them. The result is a numbered goal in README.md.
5. **Approve the goal** (a numbered version).
6. **Plan.** The agent builds `PLAN.md` from the template: every criterion has a step and every step has a criterion. Outward writes are gates. A reader who has not seen the debate reviews it.
7. **Approve the plan.** You approve one revision; the agent records the approval line. A later change is a new revision and needs a new line.
8. **Execute.** Each step goes to a subagent with a brief. Each returns what it did not read or verify. The agent checks cited facts first, reads the outside system's row in `PROJECT.md`, stops at gates and shows a draft before any Jira or Confluence write, and re-reads what it wrote.
9. **Close.** The agent writes an acceptance verdict (Accepted, Accepted with open items, or Rejected) against the goal, and logs it.
10. **Stop rule.** After two reworks of the same point, the agent stops and asks one concrete question.

## 5. What is included, designed and deferred

| Part | State |
|---|---|
| Router, procedures index, three procedure outlines, contracts, rules, checks | Written (never run on a real goal) |
| Submodule install steps | Tested in a scratch project; the empty-clone case confirmed |
| Router followed by an agent | Passed a first small test (A 3 of 3, empty-submodule warning 2 of 2); harder cases not yet run ([checks.md](checks.md)) |
| Observability: heartbeat (health line plus session log) | Built and tested 2026-12-09 in scratch hosts, 4 of 4 failure runs reported; opt-in |
| Observability: gate hook on outward writes | Built and tested in small runs on 2026-12-12; opt-in; not tested against a real outside system |
| Observability: native OTel, Langfuse | Designed, not built |
| Graph module (graphify), on by default | Pinned 0.9.129. Tested in scratch folders, and built once on a real documents-only host through the Claude session |
| Outside systems recorded per project, and the project index | Written, not tested in a session ([D15](decisions/d15-outside-systems-recorded.md), [D16](decisions/d16-project-index.md)) |
| Update check | Procedure and registry written; first run done 2026-12-09 and it found drift in BMAD and OpenSpec |
| Roles and methods folders, saved eval cases | Not created; added when needed |
| Host adoption (for example a knowledge-base repository) | Needs a separate yes and changes to the host's conventions |

## 6. How to reuse it

- **Another project:** install as in step 1. Nothing in this repository names a company, a person or a ticket.
- **Another assistant:** the router is plain text in AGENTS.md, so any tool that reads AGENTS.md can follow it. Claude Code gets it through `@AGENTS.md`. Tools without imports still work because there is no import.
- **Another team:** the host owns its sensitivity labels, Jira conventions and KPI definitions. The method only says where to put them.
- **Extending:** add a role under `roles/`, a thinking method under `methods/`, or a module under `modules/`, each with its own `INDEX.md`. Create the folder only when something real needs it.
- **Staying current:** the host pins a commit. Move it on purpose and read what changed. Every outside dependency (graphify, BMAD, OpenSpec and the rest) has a row in [dependencies.md](dependencies.md) with a due date, and [procedures/update-check.md](procedures/update-check.md) re-reads upstream read-only and reports. Nothing updates itself. Every decision page gives the date to recheck its sources.
- **Removing:** delete the router block and the submodule. The state files stay and remain readable.

## 7. Open points

See "Open points" in [decisions/INDEX.md](decisions/INDEX.md).
