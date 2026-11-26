---
schema: runbook/v1
slug: upgrade-playbook-pin
description: Bump a consumer repo's .ai-playbook submodule pin to a newer tag and re-activate everything in one pass.
audience: developer
estimated_time: 10-20 min
prerequisite_runbooks: [onboard-new-project]
last_validated: "2026-06-17"
---

# Runbook: upgrade the .ai-playbook pin in a consumer

> **When to use this runbook.** A consumer repo already vendors `.ai-playbook/`
> as a submodule and you want to move it to a newer semver tag *and* re-activate
> the playbook-owned artefacts (skills, managed blocks, MCP render, feature
> toggles) so the working tree matches the new tag. This is the one procedure
> that ties **bump → reconcile → verify** together; doing only the `git checkout`
> leaves skills and auto-managed blocks stale.

## Background

The playbook ships on a **pull model** (v0.19.0+): a new tag is published and
each consumer bumps on its own schedule — nothing reaches into consumer repos.
Two halves must both happen on a bump:

1. **Bump** — advance the submodule pin to the new tag and re-pin `inherits_from`
   in `AGENTS.md` (the schema requires they match — see the
   [update-playbook rule](../rules/update-playbook.rule.md)).
2. **Reconcile** — re-run the single "door" (`bootstrap.py --update`) so skills,
   auto-managed blocks, MCP config and feature toggles are regenerated from the
   new tag. This reuses the same machinery as onboarding; there is no separate
   "upgrade" script to maintain.

## 1. Bump the pin (assisted)

```
python .ai-playbook/scripts/rules/update-playbook.rule.py apply --execute
```

This fetches tags, checks out the latest semver tag, re-pins `inherits_from` in
`AGENTS.md`, and stages both. It deliberately does **not** commit — the
reconcile in step 2 produces more changes that belong in the same commit. Add
`--dry-run` to preview, or drop `--execute` to print the manual plan instead.

Manual equivalent:

```
cd .ai-playbook && git fetch --tags && git checkout vX.Y.Z && cd ..
git add .ai-playbook
# then edit AGENTS.md frontmatter: inherits_from … @vX.Y.Z
```

## 2. Reconcile the working tree

```
python .ai-playbook/scripts/bootstrap.py --update
```

Re-materialises skills into the mirrors, refreshes every `auto-managed` block,
re-renders MCP config, and re-applies the enabled feature toggles. Idempotent —
safe to run repeatedly. New **opt-in** features in the tag (e.g. `graphify`)
are materialised but stay off until you enable them; default-on features
(caveman, ponytail) are reconciled automatically.

> **Machine with only `python3` (macOS, many Linux)?** Type `python3` wherever
> this runbook says `python`.

### Hook interpreter

The reconcile also rewrites the hook commands the playbook seeded into
`.claude/settings.json`: they now resolve their own Python 3.11+ (`python3`,
then `python`) instead of running a bare `python`. Where only `python3` exists
a bare `python` exits 127, which Claude Code ignores, so those hooks silently
never ran. With no usable Python the hooks now refuse the prompt or tool call
with one line (`ai-playbook hook: Python 3.11+ not found …`) until you install
one; see [claude-settings](../rules/claude-settings.rule.md) §Interpreter
resolution. Expect one reformatted `.claude/settings.json` in the diff. Hooks
you wrote, wrapped or pointed at another interpreter are not touched.

The reconcile renders `.claude/settings.json` only when your bundle has a
`settings` key (bootstrap's defaults do; a `migrate_to_bundle` bundle does
not). If the file is unchanged and the rule still reports a bare `python`, apply
the rule directly; it reads and writes only the settings files:

```
python3 .ai-playbook/scripts/rules/claude-settings.rule.py validate   # exit 1 names each bare-python command
python3 .ai-playbook/scripts/rules/claude-settings.rule.py apply      # rewrites them; re-run validate: exit 0
```

## 3. Verify health (and self-heal deps)

```
cd .ai-playbook && python -m scripts.doctor
```

Expect `0 fail`. The hard deps (`jsonschema`, `pyyaml`) now **self-heal on first
use** (≥ v0.19.25): any playbook script that needs them installs them into the
running interpreter via `uv pip install` → `pip` → `ensurepip`, so a venv that
lacks them no longer dies with `❌ jsonschema is required …`. If you want to
pre-warm them explicitly (or the auto-heal couldn't reach a backend):

```
cd .ai-playbook && python -m scripts.doctor --install-deps
```

That installs the hard deps via `uv` when available (handles pip-less uv venvs),
falling back to an editable `pip install -e` with an `ensurepip` bootstrap.

> File-path invocation also works from the consumer root (≥ v0.19.25) — e.g.
> `python .ai-playbook/scripts/rules/update-playbook.rule.py validate` no longer
> needs `PYTHONPATH` or `cd .ai-playbook && python -m …`.

## 4. (Optional) graphify

If the consumer uses graphify, bootstrap the external CLI + per-clone hooks:

```
python -m scripts.graphify setup
```

See the [graphify setup runbook](graphify-setup.md) for the manual steps.

## 5. Validate the pin and commit

```
python .ai-playbook/scripts/rules/update-playbook.rule.py validate   # expect exit 0
python .ai-playbook/scripts/rules/cleanup-on-bump.rule.py validate    # zombie sweep
git commit -m "chore(playbook): bump ai-playbook <old> → <new>"
```

Commit the submodule pointer, the re-pinned `AGENTS.md`, and the reconciled
managed files together so the pin and its activated state never diverge.

## One-time: untrack rendered MCP configs (≥ v0.19.18)

`.mcp.json` and `.gemini/settings.json` are LOCAL build artifacts (the
base+project+**personal** merge) and are gitignored by the playbook so personal/
tenant servers never land in a committed file. If your repo committed them before
v0.19.18, untrack them once (kept on disk) and re-render:

```bash
git rm --cached --ignore-unmatch .mcp.json .gemini/settings.json
python .ai-playbook/scripts/mcp/render.py        # regenerate locally
git commit -m "chore(mcp): untrack rendered MCP configs (now local build artifacts)"
```

The committed source of truth stays `mcp-servers.project.yaml` (no personal) +
`~/.config/mcp-servers.yaml` (personal, local-only). On a fresh clone, run the
render once to materialise the local configs.

## Troubleshooting

- **A prompt or tool call is refused with `ai-playbook hook: Python 3.11+ not
  found (tried python3, python)`** — the hooks found no Python 3.11+ on the
  `PATH` Claude Code was started with. Install one (`brew install python@3.12`,
  `uv python install 3.12`, `pyenv`, python.org), make sure `python3 --version`
  or `python --version` prints 3.11 or newer in the shell that launches Claude
  Code, and restart Claude Code. A `python3` that is older, or a Windows Store
  stub, is skipped on purpose: the hooks fall through to `python`.
- **`doctor` fails on jsonschema/pyyaml** — run step 3 with `--install-deps`, or
  create a venv that has `pip` (`python -m venv .venv`) first.
- **MCP servers missing after a fresh clone** — `.mcp.json` is gitignored now;
  run `python .ai-playbook/scripts/mcp/render.py` once to regenerate it locally.
- **Skills look stale after the bump** — step 2 was skipped; `bootstrap.py
  --update` is what re-materialises them, not the `git checkout`.
- **A skill the release removed is still in your mirrors** — you crossed the tag
  with a playbook copy older than v0.24.0, which could not recognise a removed
  skill without a manifest. Re-run step 2 on the new pin; it clears them now.
  Delete them by hand if the pin cannot move: see
  [skills-distribution.md §4.1](../concepts/skills-distribution.md).
- **The bump shows a large diff under `skills/`** — that mirror is committed in
  your repo. It is derived state; untrack it once with `git rm -r --cached
  skills/` (§3.2 of the same spec).
- **Submodule shows dirty after enabling a feature** — feature state files
  (`caveman.json`, `graphify.json`, `ponytail.json`) live at the submodule root
  and are gitignored by the playbook; if your checkout predates that, update the
  pin.
