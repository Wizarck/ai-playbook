"""The interpreter resolver at the head of every seeded hook command, executed under a real `sh`.

Claude Code treats every hook exit code except 0 and 2 as a non-blocking error. A bare `python`
that is not on PATH exits 127 (macOS and many Linux ship only `python3`), so the rules silently
never ran; a Python older than 3.11 cannot parse `secrets_scan.py` and the rule's own error
handling turns that into "allow". The resolver in front of each command runs `python3`, then
`python`, takes the first one that really reports 3.11+, and otherwise prints one line and
exits 2 (blocking, loud).

Nothing here compares strings. Each test builds a PATH out of fake interpreters in a temp dir
(`sh` finds nothing else, so "no python at all" really is none) and runs the command the
template ships. The resolver is POSIX sh over builtins, so the same tests run under every `sh`
this machine has.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from scripts._renderers import _settings_merge as sm

pytestmark = pytest.mark.skipif(
    sys.platform == "win32", reason="runs the hook commands under a POSIX sh with executable stubs"
)

TMPL = Path(__file__).resolve().parent.parent / "templates/new-project/.claude/settings.json.tmpl"
SHELLS = [pytest.param(name, id=name) for name in ("sh", "dash", "bash") if shutil.which(name)]
MISSING_LINE = sm.HOOK_PYTHON_MISSING + "\n"

# Fake interpreters. They log every call to $STUB_LOG, and use shell builtins only: the PATH of
# these tests holds nothing but the stubs. A probe is `python -c <version check>`.
OLD = 'echo "${0##*/} probe" >> "$STUB_LOG"; exit 1'  # sys.exit(True): Python older than 3.11
STORE_STUB = (  # the Windows Store `python3`: on PATH, fails when run, and talks while doing it
    'echo "${0##*/} probe" >> "$STUB_LOG"; '
    'echo "Python was not found; run without arguments to install from the Microsoft Store"; '
    'echo "Python was not found" >&2; exit 49'
)
GOOD = """\
case "$1" in -c) echo "${0##*/} probe" >> "$STUB_LOG"; exit 0 ;; esac
echo "${0##*/} run" >> "$STUB_LOG"
printf '%s\\n' "$@" > "$STUB_OUT.argv"
IFS= read -r line
printf '%s\\n' "$line" > "$STUB_OUT.stdin"
exit 7
"""


def _stub(bin_dir: Path, name: str, body: str) -> None:
    path = bin_dir / name
    path.write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
    path.chmod(0o755)


def _real_python(bin_dir: Path, name: str = "python3") -> None:
    """The interpreter running these tests (3.11+, as the repo requires), behind PATH."""
    _stub(bin_dir, name, f'exec "{sys.executable}" "$@"')


class Box:
    """A PATH of stubs, a project dir, and the files the stubs write."""

    def __init__(self, shell: str, root: Path) -> None:
        found = shutil.which(shell)
        assert found
        self.shell = found
        self.bin = root / "bin"
        self.bin.mkdir()
        self.project = root / "project"
        self.project.mkdir()
        self.log = root / "calls.log"
        self.out = root / "out"

    def run(self, command: str, stdin: str = "", **env: str) -> subprocess.CompletedProcess[str]:
        full = {
            "PATH": str(self.bin),
            "CLAUDE_PROJECT_DIR": str(self.project),
            "STUB_LOG": str(self.log),
            "STUB_OUT": str(self.out),
            **env,
        }
        return subprocess.run(
            [self.shell, "-c", command], input=stdin, env=full, capture_output=True, text=True, timeout=60,
        )

    def calls(self) -> list[str]:
        return self.log.read_text(encoding="utf-8").splitlines() if self.log.exists() else []

    def recorded(self, kind: str) -> list[str]:
        return Path(f"{self.out}.{kind}").read_text(encoding="utf-8").splitlines()


@pytest.fixture(params=SHELLS)
def box(request: pytest.FixtureRequest, tmp_path: Path) -> Box:
    return Box(request.param, tmp_path)


def _template_commands() -> dict[str, str]:
    settings = json.loads(TMPL.read_text(encoding="utf-8").replace("{{PROJECT_BANK}}", "demo"))
    cmds = {}
    for event, entries in settings["hooks"].items():
        for entry in entries:
            for hook in entry["hooks"]:
                script = re.findall(r"[\w.-]+\.py", hook["command"])[-1]
                cmds[f"{event}:{script}"] = hook["command"]
    return cmds


PLAIN = {k: v for k, v in _template_commands().items() if not k.startswith("SessionStart:")}
RESOLVE_AND_REPORT = sm.HOOK_PYTHON_RESOLVER + 'echo "$PY"'


# ---------------------------------------------------------------------------
# The resolver on its own: (a) no python, (b) only an old one, (c) a good one
# ---------------------------------------------------------------------------


def test_no_python_at_all_exits_2_with_one_actionable_line(box: Box) -> None:
    r = box.run(sm.HOOK_PYTHON_RESOLVER + "echo reached")
    assert (r.returncode, r.stdout) == (2, "")
    assert r.stderr == MISSING_LINE  # exactly one line, nothing else


def test_only_an_old_python_exits_2_after_trying_both_names(box: Box) -> None:
    _stub(box.bin, "python3", OLD)
    _stub(box.bin, "python", OLD)
    r = box.run(sm.HOOK_PYTHON_RESOLVER + "echo reached")
    assert (r.returncode, r.stdout, r.stderr) == (2, "", MISSING_LINE)
    assert box.calls() == ["python3 probe", "python probe"]  # each was RUN, python3 first


def test_a_good_python_is_used_and_the_next_candidate_is_never_run(box: Box) -> None:
    _stub(box.bin, "python3", GOOD)
    _stub(box.bin, "python", GOOD)
    r = box.run(RESOLVE_AND_REPORT)
    assert (r.returncode, r.stdout, r.stderr) == (0, "python3\n", "")
    assert box.calls() == ["python3 probe"]


def test_an_old_python3_falls_back_to_python(box: Box) -> None:
    _stub(box.bin, "python3", OLD)  # e.g. Apple's 3.9 behind /usr/bin/python3
    _stub(box.bin, "python", GOOD)
    r = box.run(RESOLVE_AND_REPORT)
    assert (r.returncode, r.stdout, r.stderr) == (0, "python\n", "")
    assert box.calls() == ["python3 probe", "python probe"]


def test_a_python3_that_exists_but_fails_is_skipped_without_its_noise(box: Box) -> None:
    """The Windows Store stub passes `command -v` and prints to both streams when run."""
    _stub(box.bin, "python3", STORE_STUB)
    _stub(box.bin, "python", GOOD)
    r = box.run(RESOLVE_AND_REPORT)
    assert (r.returncode, r.stdout, r.stderr) == (0, "python\n", "")  # none of the stub's output leaks


def test_only_python3_is_enough(box: Box) -> None:
    """The macOS case: no `python` anywhere."""
    _stub(box.bin, "python3", GOOD)
    r = box.run(RESOLVE_AND_REPORT)
    assert (r.returncode, r.stdout, r.stderr) == (0, "python3\n", "")


def test_a_stale_py_variable_in_the_environment_cannot_pick_the_interpreter(box: Box) -> None:
    r = box.run(sm.HOOK_PYTHON_RESOLVER + "echo reached", PY="/usr/bin/python3")
    assert (r.returncode, r.stdout, r.stderr) == (2, "", MISSING_LINE)


@pytest.mark.parametrize(("version", "exit_code"), [
    ("(3, 8, 18, 'final', 0)", 1),
    ("(3, 10, 14, 'final', 0)", 1),
    ("(3, 11, 0, 'alpha', 1)", 0),
    ("(3, 11, 9, 'final', 0)", 0),
    ("(3, 14, 0, 'final', 0)", 0),
    ("(4, 0, 0, 'final', 0)", 0),
])
def test_the_version_probe_accepts_3_11_and_up(version: str, exit_code: int) -> None:
    """The resolver's own `-c` program, under a faked `sys.version_info`."""
    probe = re.search(r'-c "([^"]+)"', sm.HOOK_PYTHON_RESOLVER)
    assert probe
    done = subprocess.run(
        [sys.executable, "-c", f"import sys; sys.version_info = {version}; {probe.group(1)}"],
        capture_output=True, text=True, timeout=60,
    )
    assert (done.returncode, done.stdout, done.stderr) == (exit_code, "", "")


def _old_interpreter() -> str | None:
    """A real Python older than 3.11 on PATH, if this machine happens to have one."""
    for name in ("python3.8", "python3.9", "python3.10"):
        path = shutil.which(name)
        if path is None:
            continue
        try:
            done = subprocess.run(
                [path, "-c", "import sys; print(sys.version_info < (3, 11))"],
                capture_output=True, text=True, timeout=60,
            )
        except OSError:
            continue
        if done.stdout.strip() == "True":
            return path
    return None


@pytest.mark.skipif(_old_interpreter() is None, reason="no Python older than 3.11 on this machine")
def test_a_real_old_python_is_rejected(box: Box) -> None:
    _stub(box.bin, "python3", f'exec "{_old_interpreter()}" "$@"')
    r = box.run(sm.HOOK_PYTHON_RESOLVER + "echo reached")
    assert (r.returncode, r.stdout, r.stderr) == (2, "", MISSING_LINE)


# ---------------------------------------------------------------------------
# The commands the template ships, resolver included
# ---------------------------------------------------------------------------


def test_the_template_has_the_four_plain_hooks_and_the_session_start_one() -> None:
    assert sorted(PLAIN) == [
        "PreToolUse:hook_dispatcher.py",
        "PreToolUse:openspec-apply-enforce.py",
        "UserPromptSubmit:caveman-reinforce.rule.py",
        "UserPromptSubmit:ponytail-reinforce.rule.py",
    ]
    assert len(_template_commands()) == 5


@pytest.mark.parametrize("name", sorted(PLAIN))
def test_every_hook_blocks_loudly_when_no_python_works(box: Box, name: str) -> None:
    _stub(box.bin, "python3", OLD)
    r = box.run(PLAIN[name], stdin='{"hook_event_name": "x"}\n')
    assert (r.returncode, r.stdout, r.stderr) == (2, "", MISSING_LINE)


@pytest.mark.parametrize("name", sorted(PLAIN))
def test_every_hook_hands_script_arguments_stdin_and_exit_code_to_python(box: Box, name: str) -> None:
    _stub(box.bin, "python3", GOOD)
    payload = '{"tool_name": "Bash"}'
    r = box.run(PLAIN[name], stdin=payload + "\n")
    assert r.returncode == 7  # exec: the exit code is Python's own
    assert (r.stdout, r.stderr) == ("", "")
    script = re.findall(r"[\w.-]+\.py", PLAIN[name])[-1]
    argv = box.recorded("argv")
    assert argv[0].startswith(str(box.project)) and argv[0].endswith(script)
    assert argv[1:] == (["PreToolUse"] if script == "hook_dispatcher.py" else [])
    assert box.recorded("stdin") == [payload]  # the version probe did not eat it
    assert box.calls() == ["python3 probe", "python3 run"]


def test_a_missing_script_still_makes_python_itself_exit_2(box: Box) -> None:
    """Python works but the submodule is gone: the failure stays Python's `can't open file`,
    exit 2 — never the resolver's line, and never 127."""
    _real_python(box.bin)
    r = box.run(sm.DISPATCHER_PRE_TOOL_USE_COMMAND)
    assert r.returncode == 2
    assert "can't open file" in r.stderr
    assert sm.HOOK_PYTHON_MISSING not in r.stderr


def test_a_real_python_runs_the_script_and_returns_its_exit_code(box: Box) -> None:
    _real_python(box.bin)
    script = box.project / ".claude" / "hooks" / "openspec-apply-enforce.py"
    script.parent.mkdir(parents=True)
    script.write_text(
        "import sys\nprint(sys.stdin.read().upper(), end='')\nprint('seen', file=sys.stderr)\nsys.exit(3)\n",
        encoding="utf-8",
    )
    r = box.run(sm.REQUIRED_PRE_TOOL_USE_COMMAND, stdin='{"a": 1}')
    assert (r.returncode, r.stdout, r.stderr) == (3, '{"A": 1}', "seen\n")


# ---------------------------------------------------------------------------
# SessionStart: a silent no-op unless $AIPLAYBOOK_SECRETS_ENV is set, and never loud
# ---------------------------------------------------------------------------

FAKE_SOPS = 'shift 2; exec /bin/sh -c "$1"'  # `sops exec-env FILE 'command'` runs the command in sh
SESSION_START = _template_commands()["SessionStart:inject_context.py"]


def test_session_start_is_a_silent_no_op_without_the_secrets_env(box: Box) -> None:
    # no python, no sops: the hook must not even look for them
    r = box.run(SESSION_START)
    assert (r.returncode, r.stdout, r.stderr) == (0, "", "")
    assert box.calls() == []


def test_session_start_is_not_loud_when_opted_in_but_python_is_missing(box: Box) -> None:
    _stub(box.bin, "sops", FAKE_SOPS)
    _stub(box.bin, "python3", OLD)
    r = box.run(SESSION_START, AIPLAYBOOK_SECRETS_ENV="/secrets.env")
    assert (r.returncode, r.stdout, r.stderr) == (0, "", "")
    assert box.calls() == ["python3 probe"]  # it did try, and said nothing


def test_session_start_runs_inject_context_on_the_resolved_python(box: Box) -> None:
    _stub(box.bin, "sops", FAKE_SOPS)
    _stub(box.bin, "python3", OLD)
    _stub(box.bin, "python", GOOD)
    r = box.run(SESSION_START, AIPLAYBOOK_SECRETS_ENV="/secrets.env")
    assert (r.returncode, r.stdout, r.stderr) == (0, "", "")  # the stub's exit 7 is swallowed by `|| true`
    argv = box.recorded("argv")
    assert argv[0] == str(box.project / ".ai-playbook/scripts/inject_context.py")
    assert argv[1:] == ["--consumer-root", str(box.project), "--bank-id", "demo"]
    assert box.calls() == ["python3 probe", "python probe", "python run"]
