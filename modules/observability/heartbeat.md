# Heartbeat

A SessionStart hook runs [heartbeat.sh](heartbeat.sh). The script checks that the method is in place, writes one line to a log, and prints one health line that Claude Code adds to the session context.

## What the owner sees and what the agent sees

The agent starts the session with a line like this in its context:

```
ai-playbook health: ok (method=ok router=ok log=ok pin=3f2a9c1 deps_overdue=0 update=same)
```

- `method`: `.ai-playbook/procedures/INDEX.md` exists and is not empty. `MISSING` means the submodule was not initialised.
- `router`: AGENTS.md contains the router markers.
- `log`: the log line could be written.
- `pin`: the short commit of the pinned submodule.
- `update`: whether the source repository of the submodule holds a different commit than the pin. `same`, `differs-<short commit>`, `unknown` (the source could not be reached) or `n/a` (no submodule). On `differs-...` the hook adds a second line and the router line tells the agent to say it once in the first reply and offer to review what changed. It never updates anything: moving the pin is a deliberate step ([INSTALL.md](../../INSTALL.md), Update). The check asks the source with `git ls-remote`, at most once a day (the answer is cached in `.ai-playbook-state/upstream-check`, keyed on the date and the pin), with short timeouts, and a failure is `unknown`, not a problem. So a change upstream can take up to a day to show, and an offline start is not reported as broken.
- `deps_overdue`: rows of `.ai-playbook/dependencies.md` whose Due date has passed. This reads the pinned copy, so it is only as fresh as the pin ([procedures/update-check.md](../../procedures/update-check.md)).

The first words are always `ai-playbook health:`, then `ok` or `PROBLEM`.

## The outside-in check

A hook that never starts leaves no trace of its own. So the check is on the other side: with the heartbeat on, the router carries one extra line ([router-line.md](router-line.md)) that tells the agent to say so in its first reply when the health line is missing or says `PROBLEM`. A silent hook becomes a visible sentence.

## The log

`.ai-playbook-state/events.jsonl`, one JSON line per session start:

```
{"t":"2026-12-09T20:01:02Z","event":"session-start","session":"<id>","source":"startup","method":"ok","router":"ok","pin":"3f2a9c1","deps_overdue":"0","update":"same"}
```

It holds fixed words, the session id and a date. It never holds prompt text, file contents or the user's questions. The session id is what a later OpenTelemetry export would join on.

## Install (asked once during installation; Claude Code only, see D12)

1. In the host's `.claude/settings.json`, add this under `hooks` (merge with what is there):

   ```json
   {
     "hooks": {
       "SessionStart": [
         { "hooks": [ { "type": "command",
           "command": "sh \"$CLAUDE_PROJECT_DIR/.ai-playbook/modules/observability/heartbeat.sh\" session-start", "timeout": 15 } ] }
       ]
     }
   }
   ```

2. Add `.ai-playbook-state/` to the host's `.gitignore`.
3. Add the line from [router-line.md](router-line.md) as item 6 of the router block. The router stays within 10 lines.
4. Write "heartbeat on" and the date in the "Method settings" of the host's `PROJECT.md`.
5. Open a new session and ask the agent to quote the health line. A correct answer starts with `ai-playbook health:`.

## Remove

Delete the hook entry and the router line. The log folder can stay or go.

## Limits

- Once a day it asks the source repository of the submodule for its current commit (`git ls-remote origin HEAD`). That is a network request to that host, with short timeouts, and it sends no data of ours. A host that wants no network call at all can remove the `update` check from the script.
- It proves the method folder and the router exist and that the hook ran. It does not prove the agent followed the method.
- It exits 0 on every path, so a broken script cannot block a session. The price is that a failure shows only as a missing health line, which the router line turns into a sentence.
- The hook reads the project folder from `$CLAUDE_PROJECT_DIR`. A host that opens Claude Code from a sub-folder is covered; one that does not set the variable falls back to the current folder.
- As built, only Claude Code runs this hook; whether other assistants have an equivalent has not been checked ([D12](../../decisions/d12-heartbeat-asked-at-install.md), [other-assistants.md](other-assistants.md)). The method works without it.
- No wrapper that logs the start and exit code of other hooks exists yet. It is added with the first hook that needs it (the gate hook), not before.
