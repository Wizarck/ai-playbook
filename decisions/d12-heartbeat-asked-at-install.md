# D12. The heartbeat is asked once at install

**Status:** decided by the owner 2026-12-09. The default question stays open and now has an answer from the research below.

## Decision

- Rule 6 says opt-ins are asked every time. A hook cannot ask, so for a hook the question is asked once during installation, and the answer is visible as the hook entry in the host's `.claude/settings.json`. Removing the entry turns it off.
- As built, the heartbeat works **only in Claude Code**. The script is plain POSIX shell and portable, but what starts it is Claude Code's `SessionStart` hook.
- It stays optional and is asked at install. The owner wants it on by default if an equivalent works across assistants. The research says it does not work the same way everywhere, so no default for all.
- The owner uses only Claude Code today. An adapter for another assistant is built when that assistant is actually used. The design for Gemini CLI and Antigravity CLI is in [../modules/observability/other-assistants.md](../modules/observability/other-assistants.md).

## Why

An optional check that the owner can see and remove fits the lean rule. A default would be right only if it worked for every assistant a host might use; otherwise it would quietly do nothing for some of them.

## What other assistants offer (checked 2026-12-09)

| Group | Assistants |
|---|---|
| Plain stdout becomes context, so the same script works | Codex, Kiro |
| A session-start hook exists but needs a small JSON wrapper | Gemini CLI, Antigravity CLI, GitHub Copilot, Devin CLI |
| A hook runs but cannot add context | JetBrains Junie |
| Only code plugins, no shell hook | Cline, opencode, Amp |
| Not found | Roo Code, Aider |
| Unknown (documentation redirected and was not read) | Cursor, Windsurf |

Almost every assistant reads AGENTS.md, so the router is portable. Gemini CLI and Aider need a config line to read it. Hooks are not portable. A GitHub Copilot `preToolUse` hook that crashes fails closed and blocks the write, which matters for the gate hook ([D07](d07-narrow-hooks.md)).

## Sources (recheck by 2027-02-07, tracked as DEP-008 in [../dependencies.md](../dependencies.md))

- Codex: learn.chatgpt.com/docs/hooks and /agent-configuration/agents-md (opened, undated).
- Gemini CLI: geminicli.com/docs/hooks (opened, April 2026, so possibly outdated) and the repository's `docs/cli/gemini-md.md` (last changed 2026-06-18).
- Antigravity CLI: antigravity.google/docs/hooks.md and /rules.md (opened, undated); a Google forum bug report from November 2026 for the output shape (secondary).
- Announcement: developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/ (2026-05-19).
- GitHub Copilot: docs.github.com hooks reference pages (opened, undated).
- Kiro: kiro.dev hooks, steering and types pages (October to December 2026).
- Junie: junie.jetbrains.com guidelines and hooks pages (2026-12-09).
- Cline, opencode, Amp, Roo Code, Aider: each project's own documentation (opened, undated). Aider's AGENTS.md and analytics claims were snippets only.
- Cursor and Windsurf pages redirected to other products and were not read, so their rows are unknown. Whether Gemini CLI or Antigravity applies to a given person depends on how their access is licensed.
- Tests: none yet for any assistant but Claude Code ([../tests/heartbeat-test.md](../tests/heartbeat-test.md)).
