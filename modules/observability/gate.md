# Gate hook

A Claude Code `PreToolUse` hook that runs [gate.sh](gate.sh) before a write to an outside system. It blocks the write unless `PLAN.md` holds an approval line for the current plan revision, with scope "outward write", that names the system. Asking the human is still the agent's job ([contracts/approval-record.md](../../contracts/approval-record.md)). The hook only makes sure that a write without the line cannot happen, because a gate written in a plan is an instruction, and only a hook enforces it ([D07](../../decisions/d07-narrow-hooks.md)).

**State: opt-in, built, tested in small runs** ([tests/gate-hook-test.md](../../tests/gate-hook-test.md)). It is offered once, when a project records a system with write access in `PROJECT.md` ([contracts/outside-systems.md](../../contracts/outside-systems.md)). A project with no such row has no gate hook. Claude Code only.

## What it decides

| Case | Result |
|---|---|
| The tool is a read tool of the Atlassian connector (name after the last `__` starts with `get`, `search`, `list`, `atlassian` or `resolve`, or is `discover` or `executeRead`) | Passes, logged as `read` |
| Anything else the matcher caught (treated as a write) and a line exists for the current revision that names the system | Passes, logged as `approved` |
| No `PLAN.md`, no `Plan revision: N` line, no line for this exact revision, a line that names another system, a hook with no system argument, or input it cannot read | Blocked with exit code 2. The reason goes to the agent on stderr. Logged with a fixed code |

The plan it reads is the most recently changed `PLAN.md` at the project root or up to three folders below it (a host may keep one per project folder). `archive/` folders and `.ai-playbook/` are ignored. Only that one plan counts, so an old approval line in another project's plan never opens the gate.

A pass is exit 0 with no output, which leaves Claude Code's normal permission flow in place. The hook never approves anything by itself.

The log is `.ai-playbook-state/events.jsonl`, gitignored: the time, session, tool name, decision, a fixed code and a 12-character fingerprint of the call. Never the content of the call. The script uses only POSIX tools (`sed`, `awk`, `grep`, `shasum`) and works with `PATH=/usr/bin:/bin`.

## Install (asked once, when the row is made)

1. In the host's `.claude/settings.json` add this under `hooks` (merge with what is there). The matcher is a regular expression because it contains `.*` and `[`. The argument is the system word or words the line must name, taken from the row.

   ```json
   {
     "hooks": {
       "PreToolUse": [
         { "matcher": "mcp__.*[Aa]tlassian.*",
           "hooks": [ { "type": "command",
             "command": "sh \"$CLAUDE_PROJECT_DIR/.ai-playbook/modules/observability/gate.sh\" 'Jira|Confluence'",
             "onFailure": "block" } ] }
       ]
     }
   }
   ```

2. Keep `"onFailure": "block"`. Without it, a hook that fails to start (a misspelled path, a missing file) lets the write through. This was tested and it happened in 2 of 2 runs ([tests/gate-hook-test.md](../../tests/gate-hook-test.md)). The option needs Claude Code 2.1.295 or later; on an older version the entry fails open.
3. Add `.ai-playbook-state/` to the host's `.gitignore` if the heartbeat did not already.
4. Write "gate hook on" and the date in the "Method settings" of `PROJECT.md`.
5. Check it once with a harmless write that has no approval line. The agent should report that the gate blocked it.

To limit the hook to one command (for example a local script instead of a connector), add `"if": "Bash(./tools/send-to-jira.sh *)"` to the hook and use the matcher `Bash`. The tests used this form.

## Remove

Delete the hook entry and the "gate hook on" line. The log can stay.

## Limits

- **It does not bind the action to the approved text.** It checks that an approval line exists for the revision and the system, not that the text sent is the text approved ("approval laundering", [approval-record.md](../../contracts/approval-record.md), open point). Not built.
- **"Most recently changed" is a guess at the active plan.** If another plan is edited after the one you are working in, the gate reads that one and blocks until it has a line. The block message names the revision, not the file. Fix it by touching the right plan, or by approving in the plan that is newest.
- **One line covers every call** in the same revision that names the same system. A second write after the first passes without a new line. The agent's rule is one line per write; the hook does not count.
- **The read list is for the Atlassian connector only.** Any tool the matcher catches and the list does not name is treated as a write. For another system, give the hook its own matcher and its own read list. Do not do it before a project needs it.
- **A call to the generic `executeWrite` tool** names its system only in its arguments, so the hook accepts any line that names one of the words in the argument.
- **Tested with a local stub, not with the real Atlassian connector.** The tool names of the connector in the test session (`mcp__claude_ai_Atlassian_MCP__...`) match the regular expression and the read list by inspection, and the 12 fixture cases include them, but no real Jira or Confluence call went through the hook.
- **Claude Code only.** Other assistants have different hook formats ([other-assistants.md](other-assistants.md)).
