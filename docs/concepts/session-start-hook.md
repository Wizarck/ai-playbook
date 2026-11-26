---
schema: concept/v1
slug: session-start-hook
title: Session Start Hook
summary: |
  How to wire scripts/inject_context.py into a consumer's Claude Code (or
  equivalent) SessionStart hook so Hindsight memory lands in the agent's
  context at every session.
last_validated: "2026-05-19"
---

# Session Start Hook

How to wire `scripts/inject_context.py` into a consumer's Claude Code (or equivalent) `SessionStart` hook so Hindsight memory lands in the agent's context at every session.

---

## Claude Code — `SessionStart` hook

Add to the consumer's `.claude/settings.json` (project-level) OR the dev's `~/.claude/settings.json` (user-level):

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "sops exec-env \"$CLAUDE_PROJECT_DIR/secrets/secrets.env\" 'for PY in python3 python; do \"$PY\" -c \"import sys; sys.exit(sys.version_info < (3, 11))\" >/dev/null 2>&1 && break; PY=; done; [ -n \"$PY\" ] || { echo \"ai-playbook hook: Python 3.11+ not found (tried python3, python). FIX: install one, put it on PATH, restart Claude Code.\" >&2; exit 2; }; exec \"$PY\" \"$CLAUDE_PROJECT_DIR/.ai-playbook/scripts/inject_context.py\" --consumer-root \"$CLAUDE_PROJECT_DIR\" --bank-id <project-bank>' 2>/dev/null || true",
            "timeout": 60
          }
        ]
      }
    ]
  }
}
```

Notes:

- `sops exec-env secrets/secrets.env '<command>'` decrypts `HINDSIGHT_URL`, `CF_ACCESS_CLIENT_ID`, `CF_ACCESS_CLIENT_SECRET` (and optionally `HINDSIGHT_API_KEY` for non-CF deployments) into the subprocess env. Without SOPS, set the vars in the shell profile instead. See [`../docs/concepts/env-vars.md`](env-vars.md) §HINDSIGHT_* for the full auth contract.
- `2>/dev/null || true` suppresses stderr from the hook so a one-off Hindsight outage doesn't visually block session start. `inject_context.py` writes a `DEGRADED_CONTEXT` banner to `.claude/injected-context.md` instead.
- Pass the command to `sops exec-env` as ONE quoted string. sops 3.10 rejects `exec-env FILE -- cmd args` with `missing file to decrypt`, and `2>/dev/null || true` hides it: the hook looks installed but never runs.
- Anchor every script path with `$CLAUDE_PROJECT_DIR`. A bare relative path resolves against the shell's cwd (the Bash tool's `cd` persists), and a missing script makes `python` exit 2, which blocks the prompt (or every tool call, in `PreToolUse`).
- The command inside the single quotes starts with the interpreter resolver (`HOOK_PYTHON_RESOLVER` in `scripts/_renderers/_settings_merge.py`, copied verbatim into the template): it runs `python3`, then `python`, takes the first that reports 3.11+, and `exec`s the script on it. A bare `python` exits 127 where only `python3` exists (macOS, many Linux), and Claude Code ignores every exit code but 0 and 2, so the recall would silently never run. Here the resolver is quiet when nothing works, as everything else in this command is: its message goes to the `2>/dev/null` and its exit 2 to the `|| true`. The hooks that guard the session (`PreToolUse`, `UserPromptSubmit`) carry the same resolver and are loud; see [claude-settings](../rules/claude-settings.rule.md) §Interpreter resolution. The resolver has no single quote, so it nests in the string `sops exec-env` takes.
- The seeded template (`templates/new-project/.claude/settings.json.tmpl`) reads the secrets path from `$AIPLAYBOOK_SECRETS_ENV`; unset, the hook is a silent no-op: the `[ -n "$AIPLAYBOOK_SECRETS_ENV" ] &&` guard comes first, so neither sops nor the resolver runs. Hard-code the path in your own `.claude/settings.json` if you prefer.
- `timeout: 60` covers cold recall (~30 s on the production deployment) plus sanitisation overhead. The script's internal `DEFAULT_TIMEOUT_SECS` is 45 s; the hook envelope adds 15 s buffer.
- The output file (`.claude/injected-context.md`) is read by Claude Code's own bootstrap and surfaced alongside the project's `AGENTS.md`.
- Replace `<project-bank>` with the project's bank id from [`../docs/concepts/memory-hierarchy.md`](memory-hierarchy.md) §2 (e.g. `project-c`, `project-d`, `project-b`).

## Gemini CLI / Antigravity

No canonical hook-binding surface as of playbook v0.2 — run manually:

```bash
# Once per session, before launching gemini / antigravity:
sops exec-env secrets/secrets.env 'python -m scripts.inject_context'
```

The `.claude/injected-context.md` file is read by the Gemini router (via the dispatcher reference in `~/.gemini/GEMINI.md`). If/when Gemini ships a hook surface, this section gets the same snippet as Claude Code above.

## Cursor

Cursor reads `.cursor/rules/*.mdc` at session start; it does not run arbitrary hooks. Instead, the consumer's `.cursor/rules/00-dispatcher.mdc` (thin router) points at `AGENTS.md`, which in turn points at `.claude/injected-context.md`. The dev must manually run `python -m scripts.inject_context` before opening Cursor when Hindsight content matters for the session.

## Dry-run (validation, no write)

When wiring this up for the first time:

```bash
sops exec-env secrets/secrets.env 'python -m scripts.inject_context --dry-run'
```

Prints the rendered markdown to stdout without touching `.claude/injected-context.md`. Confirms credentials + bank_id + recall shape.

## Break-glass

If SOPS is unavailable or the team dev doesn't have the age key yet:

```bash
python -m scripts.inject_context --force-with-reason="bootstrapping local dev before SOPS age key provisioned"
```

Writes an empty `DEGRADED_CONTEXT` banner and exits 0. Logged to `.ai-playbook/overrides.log` for the monthly lifecycle retro. See `docs/rules/break-glass.rule.md`.

## Cross-references

- `docs/concepts/memory-hierarchy.md` — how the injected content fits in tier 3 (durable/personal).
- `docs/concepts/degradation-modes.md` — how `DEGRADED_CONTEXT` is surfaced in the session.
- `docs/concepts/env-vars.md` — full list of env vars the script reads.
- `scripts/inject_context.py` — the script itself; CLI help via `--help`.
