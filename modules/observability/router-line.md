# Router line for the heartbeat

Add this as item 6 of the router block in the host's AGENTS.md, only when the heartbeat is installed. It keeps the block at 10 lines.

```
6. The heartbeat is on: the session context should start with `ai-playbook health: ok`. If that line is missing or says PROBLEM, say so in the first reply. If it says `update=differs-...`, say so once and offer to review the update; never apply it.
```
