"""The seeded settings template must survive a drifted shell cwd, a real sops and a machine
whose Python is not called `python`.

A hook command runs from wherever the shell last `cd`ed, so a bare relative script path
makes `python` exit 2 (blocking the prompt). And sops 3.10 rejects `exec-env FILE -- cmd args`
with "missing file to decrypt" — hidden by the template's `2>/dev/null || true`.

Where only `python3` exists (macOS, many Linux) a bare `python` exits 127, which Claude Code
treats as a non-blocking error: the rules silently never run. Each command therefore resolves
its own interpreter; `_settings_merge` builds the commands and this file pins the template to it.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from scripts._renderers._settings_merge import (
    DISPATCHER_PRE_TOOL_USE_COMMAND,
    HOOK_PYTHON_RESOLVER,
    REQUIRED_PRE_TOOL_USE_COMMAND,
    command_identity,
    python_hook_command,
    session_start_command,
)

TMPL = Path(__file__).resolve().parent.parent / "templates/new-project/.claude/settings.json.tmpl"


def _commands() -> list[str]:
    settings = json.loads(TMPL.read_text(encoding="utf-8").replace("{{PROJECT_BANK}}", "demo"))
    return [h["command"] for entries in settings["hooks"].values() for e in entries for h in e["hooks"]]


# In the template's order: SessionStart, PreToolUse (enforce, dispatcher), UserPromptSubmit.
EXPECTED_COMMANDS = [
    session_start_command("demo"),
    REQUIRED_PRE_TOOL_USE_COMMAND,
    DISPATCHER_PRE_TOOL_USE_COMMAND,
    python_hook_command('"$CLAUDE_PROJECT_DIR/.ai-playbook/scripts/rules/caveman-reinforce.rule.py"'),
    python_hook_command('"$CLAUDE_PROJECT_DIR/.ai-playbook/scripts/rules/ponytail-reinforce.rule.py"'),
]


def test_template_commands_are_the_ones_settings_merge_builds():
    assert _commands() == EXPECTED_COMMANDS


def test_every_template_command_resolves_its_interpreter():
    for cmd in _commands():
        assert HOOK_PYTHON_RESOLVER in cmd, cmd
        # no script path is ever handed to a literal `python`; only to the resolved "$PY"
        assert not re.search(r"(?<![\w$-])python3?\s+\"", cmd), cmd
        assert 'exec "$PY" "$CLAUDE_PROJECT_DIR/' in cmd, cmd


def test_template_scripts_keep_their_identity_behind_the_resolver():
    assert [command_identity(c) for c in _commands()] == [
        "inject_context.py",
        "openspec-apply-enforce.py",
        "hook_dispatcher.py",
        "caveman-reinforce.rule.py",
        "ponytail-reinforce.rule.py",
    ]


def test_session_start_stays_a_silent_no_op_without_the_secrets_env():
    session_start = _commands()[0]
    assert session_start.startswith('[ -n "$AIPLAYBOOK_SECRETS_ENV" ] && ')
    # the resolver lives inside the sops string, behind the guard and the quiet tail
    assert session_start.index(HOOK_PYTHON_RESOLVER) > session_start.index("sops exec-env")
    assert session_start.endswith(" 2>/dev/null || true")


def test_hook_scripts_are_not_cwd_relative():
    for cmd in _commands():
        assert not re.search(r"\bpython3?\s+\.", cmd), f"cwd-relative script path: {cmd}"


def test_sops_exec_env_takes_one_string():
    for cmd in _commands():
        assert not re.search(r"sops exec-env\s+\S+\s+--", cmd), f"unsupported sops form: {cmd}"


def test_identity_ignores_quotes():
    anchored = 'python "$CLAUDE_PROJECT_DIR/.claude/hooks/openspec-apply-enforce.py"'
    assert command_identity(anchored) == "openspec-apply-enforce.py"
    assert command_identity("python .claude/hooks/openspec-apply-enforce.py") == "openspec-apply-enforce.py"
