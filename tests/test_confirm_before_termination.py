"""Tests for scripts/rules/confirm-before-termination.rule.py.

Loads the hyphenated rule module by path (the dispatcher does the same) and
exercises the PreToolUse veto + the break-glass override.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

RULE_PATH = (
    Path(__file__).resolve().parent.parent
    / "scripts" / "rules" / "confirm-before-termination.rule.py"
)


def _load():
    spec = importlib.util.spec_from_file_location("confirm_before_termination_rule", RULE_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rule = _load()


@pytest.fixture(autouse=True)
def _no_override(monkeypatch):
    monkeypatch.delenv(rule.OVERRIDE_ENV, raising=False)


# --- blocks -----------------------------------------------------------------

@pytest.mark.parametrize("cmd", [
    "kill 1234",
    "kill -9 4321",
    "pkill -f gtm",
    "docker stop web",
    "docker-compose down",
    # Compose v2 spelling — the hyphenated pattern above never matched it.
    "docker compose down",
    "docker compose down -v",
    "docker compose -p proj -f a.yml stop",
    "kubectl delete pod netprobe -n tenant",
    "kubectl delete -f manifest.yaml",
    "systemctl stop nginx",
    "pm2 delete all",
])
def test_blocks_bash_termination_verbs(cmd: str) -> None:
    v = rule.pretooluse({"tool_name": "Bash", "tool_input": {"command": cmd}})
    assert v.blocked, f"expected block on: {cmd!r}"


@pytest.mark.parametrize("tool", ["TaskStop", "KillShell", "BashOutputKill"])
def test_blocks_harness_stop_tools(tool: str) -> None:
    v = rule.pretooluse({"tool_name": tool, "tool_input": {}})
    assert v.blocked, f"expected block on tool: {tool}"


# --- allows -----------------------------------------------------------------

@pytest.mark.parametrize("cmd", [
    "ls -la && git status",
    "python scripts/run.py",
    "git commit -m 'add feature'",
])
def test_allows_non_termination_bash(cmd: str) -> None:
    v = rule.pretooluse({"tool_name": "Bash", "tool_input": {"command": cmd}})
    assert not v.blocked, f"unexpected block on: {cmd!r}"


def test_allows_edit_event() -> None:
    v = rule.pretooluse({"tool_name": "Edit", "tool_input": {"file_path": "x", "new_string": "y"}})
    assert not v.blocked


# --- break-glass override ---------------------------------------------------

def test_override_allows_bash_kill(monkeypatch) -> None:
    monkeypatch.setenv(rule.OVERRIDE_ENV, "user said yes: stop the stuck run")
    v = rule.pretooluse({"tool_name": "Bash", "tool_input": {"command": "kill 1234"}})
    assert not v.blocked


def test_override_allows_taskstop(monkeypatch) -> None:
    monkeypatch.setenv(rule.OVERRIDE_ENV, "user said yes")
    v = rule.pretooluse({"tool_name": "TaskStop", "tool_input": {}})
    assert not v.blocked


# --- the remedy must be performable from the gated tool ---------------------
#
# Measured 2026-08-17: an agent holding the user's explicit yes wrote
# `export OVERRIDE=...; Stop-Process ...` and was blocked AGAIN -- the hook
# evaluates before the shell runs, so an inline export can never reach the
# hook's os.environ. That is the impossible-remedy shape of #166, inside the
# very rule built to demand confirmation.


def test_inline_override_allows_the_exact_command_that_was_blocked(monkeypatch) -> None:
    """The real command from the incident, with the reason inline."""
    monkeypatch.delenv(rule.OVERRIDE_ENV, raising=False)
    cmd = (
        f'{rule.OVERRIDE_ENV}=user-confirmed-kill-of-orphaned-pytest '
        'powershell -NoProfile -Command "Stop-Process -Id 77560 -Force"'
    )
    v = rule.pretooluse({"tool_name": "Bash", "tool_input": {"command": cmd}})
    assert not v.blocked


def test_inline_override_with_empty_reason_still_blocks(monkeypatch) -> None:
    """NEGATIVE CONTROL: the assignment alone is not a reason."""
    monkeypatch.delenv(rule.OVERRIDE_ENV, raising=False)
    cmd = f'{rule.OVERRIDE_ENV}= kill 1234'
    v = rule.pretooluse({"tool_name": "Bash", "tool_input": {"command": cmd}})
    assert v.blocked


def test_a_kill_without_any_override_still_blocks_and_names_the_inline_remedy(monkeypatch) -> None:
    """The refusal must teach the remedy that actually works."""
    monkeypatch.delenv(rule.OVERRIDE_ENV, raising=False)
    v = rule.pretooluse({"tool_name": "Bash", "tool_input": {"command": "pkill -f pytest"}})
    assert v.blocked
    assert "INLINE" in v.message
    assert "export" in v.message  # ...and says why export cannot work


def test_receipt_allows_exactly_one_stop(monkeypatch, tmp_path) -> None:
    """One confirmation, one stop -- the receipt is consumed on use."""
    monkeypatch.delenv(rule.OVERRIDE_ENV, raising=False)
    receipt = tmp_path / "receipt"
    monkeypatch.setattr(rule, "_receipt_path", lambda: receipt)

    receipt.write_text("user said yes: stop the stuck waiter", encoding="utf-8")
    first = rule.pretooluse({"tool_name": "TaskStop", "tool_input": {}})
    second = rule.pretooluse({"tool_name": "TaskStop", "tool_input": {}})
    assert not first.blocked
    assert second.blocked, "the receipt authorised more than one stop"
    assert not receipt.exists()


def test_a_blank_receipt_does_not_authorise(monkeypatch, tmp_path) -> None:
    """NEGATIVE CONTROL: whitespace is not a reason."""
    monkeypatch.delenv(rule.OVERRIDE_ENV, raising=False)
    receipt = tmp_path / "receipt"
    monkeypatch.setattr(rule, "_receipt_path", lambda: receipt)
    receipt.write_text("   \n", encoding="utf-8")
    v = rule.pretooluse({"tool_name": "TaskStop", "tool_input": {}})
    assert v.blocked


def test_an_undecodable_receipt_blocks_and_is_consumed(monkeypatch, tmp_path) -> None:
    """An undecodable receipt used to raise UnicodeDecodeError: the dispatcher
    failed open AND the file survived as a standing override."""
    monkeypatch.delenv(rule.OVERRIDE_ENV, raising=False)
    receipt = tmp_path / "receipt"
    monkeypatch.setattr(rule, "_receipt_path", lambda: receipt)
    receipt.write_bytes(b"\xff\xfeu\x00s\x00e")  # UTF-16 BOM, truncated (odd length)
    v = rule.pretooluse({"tool_name": "TaskStop", "tool_input": {}})
    assert v.blocked
    assert not receipt.exists(), "an unreadable receipt must still be single-use"


@pytest.mark.parametrize("raw", [
    "el usuario dijo sí \r\n".encode("cp850"),  # cmd `echo ... > <path>` (OEM code page)
    "el usuario dijo sí\r\n".encode("cp1252"),  # PS 5.1 `Set-Content` without -Encoding
    b"\x80\x81user said yes",
])
def test_a_legacy_code_page_receipt_authorises_exactly_one_stop(monkeypatch, tmp_path, raw) -> None:
    """Only blankness is judged: a non-ASCII reason written in the console's code
    page used to be refused again and again, with nothing saying why."""
    monkeypatch.delenv(rule.OVERRIDE_ENV, raising=False)
    receipt = tmp_path / "receipt"
    monkeypatch.setattr(rule, "_receipt_path", lambda: receipt)
    receipt.write_bytes(raw)
    assert not rule.pretooluse({"tool_name": "TaskStop", "tool_input": {}}).blocked
    assert not receipt.exists()
    assert rule.pretooluse({"tool_name": "TaskStop", "tool_input": {}}).blocked


@pytest.mark.parametrize("raw", [
    b"\xff\xfe" + "user said yes\r\n".encode("utf-16-le"),  # PowerShell 5.1 `>`
    b"\xfe\xff" + "user said yes\r\n".encode("utf-16-be"),
    b"\xef\xbb\xbf" + b"user said yes\r\n",                  # Set-Content -Encoding utf8
])
def test_a_bom_marked_receipt_authorises_exactly_one_stop(monkeypatch, tmp_path, raw) -> None:
    """The documented `echo <reason> > <path>` must work from the shell the agent
    has. In Windows PowerShell 5.1 that writes UTF-16LE with a BOM."""
    monkeypatch.delenv(rule.OVERRIDE_ENV, raising=False)
    receipt = tmp_path / "receipt"
    monkeypatch.setattr(rule, "_receipt_path", lambda: receipt)
    receipt.write_bytes(raw)
    assert not rule.pretooluse({"tool_name": "TaskStop", "tool_input": {}}).blocked
    assert not receipt.exists()
    assert rule.pretooluse({"tool_name": "TaskStop", "tool_input": {}}).blocked


@pytest.mark.parametrize("raw", [
    b"\xef\xbb\xbf",                                # UTF-8 BOM alone
    b"\xff\xfe" + " \r\n".encode("utf-16-le"),      # UTF-16 BOM + whitespace
    b"\xff\xfe\x00\x00",                            # UTF-32 BOM alone
])
def test_a_bom_with_no_reason_does_not_authorise(monkeypatch, tmp_path, raw) -> None:
    """NEGATIVE CONTROL: a BOM is not a reason."""
    monkeypatch.delenv(rule.OVERRIDE_ENV, raising=False)
    receipt = tmp_path / "receipt"
    monkeypatch.setattr(rule, "_receipt_path", lambda: receipt)
    receipt.write_bytes(raw)
    assert rule.pretooluse({"tool_name": "TaskStop", "tool_input": {}}).blocked
    assert not receipt.exists()


def test_a_blank_receipt_is_consumed_too(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv(rule.OVERRIDE_ENV, raising=False)
    receipt = tmp_path / "receipt"
    monkeypatch.setattr(rule, "_receipt_path", lambda: receipt)
    receipt.write_text("   \n", encoding="utf-8")
    assert rule.pretooluse({"tool_name": "TaskStop", "tool_input": {}}).blocked
    assert not receipt.exists()


def test_the_stop_refusal_names_the_receipt_path(monkeypatch, tmp_path) -> None:
    """Quoted, with forward slashes: an unquoted `C:\\Users\\...` loses every
    backslash in Git Bash, so the receipt would land in a junk file in the cwd."""
    monkeypatch.delenv(rule.OVERRIDE_ENV, raising=False)
    receipt = tmp_path / "receipt"
    monkeypatch.setattr(rule, "_receipt_path", lambda: receipt)
    v = rule.pretooluse({"tool_name": "KillShell", "tool_input": {}})
    assert v.blocked
    assert f'> "{receipt.as_posix()}"' in v.message
    assert "\\" not in v.message


# --- a verb is a word of its own --------------------------------------------
#
# Observed: a read-only log search, `ssh root@host 'journalctl -k | grep
# oom-kill:'`, was refused. `\bkill\b` matched inside `oom-kill`, because '-'
# is a regex word boundary.


def _blocked(cmd: str) -> bool:
    return rule.pretooluse({"tool_name": "Bash", "tool_input": {"command": cmd}}).blocked


@pytest.mark.parametrize("cmd", [
    "journalctl -k | grep oom-kill:",
    "ssh root@host 'journalctl -k | grep oom-kill:'",  # the observed command, verbatim
    # ssh runs its argument, so this one passes on the word boundary alone.
    "ssh root@h 'journalctl -k | grep -c oom-kill'",
    "echo kill-switch",
    "timeout --kill-after=5 10 make test",
    "ls ~/skill",
])
def test_a_verb_glued_to_another_word_is_not_a_verb(cmd: str) -> None:
    assert not _blocked(cmd), f"unexpected block on: {cmd!r}"


@pytest.mark.parametrize("cmd", [
    "kill 123",
    "sudo kill -9 1",
    "/bin/kill 1",
    "xargs kill",
    "echo $(kill 1)",
    'python3 -c "import os; os.kill(1, 9)"',
    "pgrep x && kill;",
    "(kill)",
    "pkill -f x",
    "killall x",
    "taskkill /F /PID 4242",
    "scancel 99",
])
def test_a_verb_of_its_own_still_blocks(cmd: str) -> None:
    assert _blocked(cmd), f"expected block on: {cmd!r}"


# --- a verb that is only data -----------------------------------------------
#
# The hook searched the whole command string, so a verb that was only text
# blocked: commit messages, PR bodies and runbook heredocs naming
# `kubectl delete` or `docker stop`, and searches for the word "kill".


@pytest.mark.parametrize("cmd", [
    'grep -rn "kill" docs/',
    'git commit -m "docs: explain kubectl delete"',
    'gh pr create --title t --body "never docker stop prod"',
    "cat > f.md <<'EOF'\nkubectl delete pod x\nEOF",
    # A quoted delimiter keeps markdown code spans and $(...) literal.
    "cat > runbook.md <<'EOF'\nRun `kubectl delete pod x`, never $(docker stop db).\nEOF",
    # The forms the refusal points at for prose, and everyday neighbours.
    "git commit -F - <<'EOF'\ndocs: when to kubectl delete a pod\nEOF",
    "gh pr create --title t --body-file - <<'EOF'\n... docker stop ...\nEOF",
    "git add -A && git commit -am 'fix: kill the zombie reaper' && git push",
    "git tag -a v1 -m 'docs: docker stop is gated'",
    "gh issue comment 7 -b 'please do not kill 1'",
    "journalctl -u app -g kill --since today | tail -20",
    "git log --grep='kubectl delete' --oneline | head",
    "git grep -n -e 'kill' -- scripts/",
    "rg -n 'docker stop' docs | wc -l",
    "kubectl logs pod-1 | grep -i 'kill'",
])
def test_a_verb_that_is_only_data_does_not_block(cmd: str) -> None:
    assert not _blocked(cmd), f"unexpected block on: {cmd!r}"


@pytest.mark.parametrize("cmd", [
    # Remote shells and interpreters run their argument.
    "ssh h 'kill 1'",
    'ssh h "kubectl delete pod x"',
    'sh -c "docker stop x"',
    "bash -c 'kill 1'",
    "kubectl exec p -- sh -c 'kill 1'",
    'python3 -c "import os; os.kill(1,9)"',
    # Real terminations, not data at all.
    "kubectl delete pods --field-selector=status.phase=Failed",
    "docker compose down -v",
    "systemctl stop x",
    "docker stop $(docker ps -q)",
    # A heredoc into something that runs it.
    "bash <<'EOF'\nkill 1\nEOF",
    "cat <<'EOF' | sh\nkill 1\nEOF",
    "cat > x.sh <<'EOF'\nkill 1\nEOF\nbash x.sh",
    "cat <<EOF\n$(kill 1)\nEOF",  # an unquoted delimiter expands the body
    "cat <<EOF\nx\nEO\\\nF\nkill 1\nEOF",  # the continuation ends the body early: `kill 1` runs
    "cat <<'EOF'\nkill 1\n",  # no closing delimiter
    # Data next to a real verb, or "data" the shell executes after all.
    'git commit -m "x" && kill 1',
    'git commit -m "$(kill 1)"',
    'git commit -m "`kill 1`"',
    'git commit -m "unbalanced kill',
    "grep -h 'kill 1' notes | sh",
    "grep -rn kill . | xargs kill",
    "eval \"git commit -m 'kill 1'\"",
    "GIT_PAGER=sh git log --grep='kill 1'",
    "git -c core.pager=sh log --grep='kill 1'",
    "rg --pre=sh 'kill 1' .",
    "git grep -O 'kill 1'",
])
def test_a_verb_the_line_can_execute_still_blocks(cmd: str) -> None:
    assert _blocked(cmd), f"expected block on: {cmd!r}"


def test_a_parser_failure_blocks_it_never_allows(monkeypatch) -> None:
    """The dispatcher fails OPEN on an exception, so the parser must catch its own."""
    def broken(cmd: str):
        raise RuntimeError("parser bug")

    monkeypatch.setattr(rule, "_parse", broken)
    assert _blocked('git commit -m "docs: explain kubectl delete"')


# --- an inline override may quote its reason ---------------------------------
#
# Observed: with the user's yes, `OVERRIDE="user said yes" docker stop x` was
# refused -- the reason pattern excluded whitespace even inside quotes.


@pytest.mark.parametrize("cmd", [
    f'{rule.OVERRIDE_ENV}="user said yes" docker stop x',
    f"{rule.OVERRIDE_ENV}='user said yes' kill 1234",
    f"{rule.OVERRIDE_ENV}=user-said-yes pkill -f pytest",
])
def test_an_inline_override_accepts_a_quoted_reason(cmd: str) -> None:
    assert not _blocked(cmd), f"unexpected block on: {cmd!r}"


@pytest.mark.parametrize("cmd", [
    f'{rule.OVERRIDE_ENV}="" kill 1',
    f"{rule.OVERRIDE_ENV}='   ' kill 1",
    f'{rule.OVERRIDE_ENV}=" \t" docker stop x',
])
def test_a_blank_inline_override_authorises_nothing(cmd: str) -> None:
    assert _blocked(cmd), f"expected block on: {cmd!r}"


def test_the_refusal_shows_the_quoted_override() -> None:
    v = rule.pretooluse({"tool_name": "Bash", "tool_input": {"command": "kill 1"}})
    assert f'{rule.OVERRIDE_ENV}="' in v.message


# --- CLI validate is a no-op ------------------------------------------------

def test_validate_is_noop() -> None:
    assert rule.validate() == 0
