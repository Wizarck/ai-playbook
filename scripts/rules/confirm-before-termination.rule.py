"""L1 hardrule: confirm-before-termination (paired with docs/rules/confirm-before-termination.rule.md).

Blocks an agent from ending in-flight work without explicit user confirmation:
process/job kills issued through Bash (kill, pkill, docker stop, systemctl stop,
...) AND background-task/shell stops issued through the harness stop tools
(TaskStop / KillShell / BashOutputKill). The only way through is the audited
break-glass env ``AIPLAYBOOK_CONFIRM_BEFORE_TERMINATION_OVERRIDE``, which the
agent may set ONLY after the user has said yes — it records a confirmation, it
does not skip one.

A kill verb that is only TEXT does not block: a bare verb glued to another word
(``oom-kill``) is not a verb, and a match lying only in a commit message, a PR
body, a search pattern or a heredoc written by cat/tee -- in a line whose every
command never executes its input -- is data, not a termination. Nor is
``docker [container] stop|kill|rm`` of containers the agent labelled
``aiplaybook.ephemeral=true`` when it created them, which ``docker inspect``
confirms at hook time. Whatever this module cannot prove still blocks.

CLI:
    python scripts/rules/confirm-before-termination.rule.py validate

Exit codes:
    0 — nothing to flag (validate is a no-op; enforcement is at PreToolUse).
    2 — schema break / fatal.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess

OVERRIDE_ENV = "AIPLAYBOOK_CONFIRM_BEFORE_TERMINATION_OVERRIDE"
EPHEMERAL_LABEL = "aiplaybook.ephemeral"

# THE REMEDY MUST BE PERFORMABLE FROM THE GATED TOOL. Measured 2026-08-17: an
# agent with the user's explicit yes wrote `export OVERRIDE=...; Stop-Process`
# and was blocked AGAIN -- the hook evaluates BEFORE the shell runs, so an
# inline export can never reach the hook's os.environ. A gate whose documented
# remedy cannot be performed is the impossible-remedy shape of #166. Two
# performable channels, both leaving an audited reason:
#
#   1. Bash: the override ASSIGNMENT written inline in the gated command
#      itself (the transcript then carries the reason next to the kill).
#   2. Harness stop tools (no command string to carry anything): a ONE-SHOT
#      receipt file written by a prior command and consumed on use, so one
#      confirmation authorises exactly one stop.
#
# The hook-env path still works where a wrapper genuinely exports first.
#
# A quoted reason may hold spaces. Observed in use: with the user's yes, an
# agent wrote OVERRIDE="user said yes" docker stop x and was refused, because
# the reason pattern excluded whitespace even inside quotes. Blank still counts
# for nothing (_inline_override strips it).
_INLINE_OVERRIDE_RE = re.compile(
    re.escape(OVERRIDE_ENV) + r"""=(?:"([^"]*)"|'([^']*)'|([^"'\s;|&]+))"""
)

# Harness tools that stop/kill a running background task or shell.
_STOP_TOOLS = {"TaskStop", "KillShell", "BashOutputKill"}

# A bare verb is a verb only as a word of its own. Glued to a word character or
# to '-' on either side it is part of another word: `\bkill\b` matched inside
# `oom-kill` ('-' is a regex word boundary) and blocked a read-only
# `journalctl -k | grep oom-kill:`. `/bin/kill`, `sudo kill`, `xargs kill`,
# `$(kill 1)`, `os.kill(` and a trailing `kill;` / `kill)` still match.
_BARE_VERBS = r"(?<![\w-])(?:kill|killall|pkill|taskkill|scancel)(?![\w-])"

# Process/job-control + irreversible verbs issued through Bash.
_KILL_PATTERNS = [
    _BARE_VERBS,
    r"\bStop-Process\b",
    # `docker container stop|kill|rm` and a verb behind global flags
    # (`docker --context prod stop web`) were never matched. A flag's value may
    # not start with '-', which keeps the flag group free of runaway backtracking.
    r"\bdocker\s+(?:-{1,2}[\w-]+(?:[=\s]+[^\s-]\S*)?\s+)*(?:container\s+)?(stop|kill|rm)\b",
    # Compose: both spellings, and the verb may sit behind global flags
    # (`-p proj`, `-f a.yml`). v2 is `docker compose` (space) — the hyphenated
    # v1 pattern never matched it, so `docker compose down -v`, which destroys
    # volumes, walked straight through the gate.
    r"\bdocker[-\s]+compose\s+(?:-{1,2}[\w-]+(?:[=\s]+[^\s]+)?\s+)*(down|stop|kill|rm)\b",
    # Deleting a live k8s workload is the cluster-native equivalent of
    # `docker rm`, and was ungated entirely.
    r"\bkubectl\s+delete\b",
    r"\bsystemctl\s+stop\b", r"\bservice\s+\S+\s+stop\b",
    r"\bsupervisorctl\s+stop\b", r"\bpm2\s+(stop|kill|delete)\b",
]
# Scanned one pattern at a time: a single alternation reports non-overlapping
# matches only, so one match could hide another starting inside it, and every
# match has to be accounted for before a line may pass.
_KILL_RES = [re.compile(p, re.IGNORECASE) for p in _KILL_PATTERNS]


def _kill_spans(cmd: str) -> list[tuple[int, int]]:
    return [m.span() for rx in _KILL_RES for m in rx.finditer(cmd)]


# --- A verb that is only data -------------------------------------------------
#
# The hook searched the WHOLE command string, so it blocked commands that end
# nothing: commit messages and PR bodies naming `kubectl delete`, runbooks
# written through a heredoc, searches for the word "kill". A match is now
# ignored when it lies entirely inside a region the line provably never runs:
#
#   - the message of `git commit|tag -m/--message`, the title/body of
#     `gh pr|issue create|edit|comment`;
#   - the pattern of a read-only search: grep/egrep/fgrep/rg/ag/ack,
#     `git grep`, `git log --grep`, `journalctl -g/--grep`;
#   - a heredoc body read by `cat`, `tee`, `git commit -F -`,
#     `gh ... --body-file -`;
#
# and only when EVERY command in the line is one that never executes its
# arguments or its input (_PLAIN and the dispatch in _inert_spans), so nothing
# in the line can turn the data back into code. A pipe, heredoc or script into
# sh, bash, ssh, xargs, python, `kubectl exec`, `docker exec` ... is off that
# list and blocks. The parser is deliberately small: whatever it does not model
# -- $(...), backticks, $VAR, eval, (subshells), {groups}, env prefixes,
# unbalanced quotes -- raises _Ambiguous, and an ambiguous line blocks as before.


class _Ambiguous(Exception):
    """The line uses something this parser does not model: block it."""


class _Word:
    __slots__ = ("start", "end", "value", "plain", "glob")

    def __init__(self, start: int, end: int, value: str, plain: bool, glob: bool):
        self.start, self.end, self.value, self.plain, self.glob = start, end, value, plain, glob


class _Cmd:
    """One simple command: its words and its heredoc bodies (start, end, literal)."""

    __slots__ = ("words", "heredocs")

    def __init__(self) -> None:
        self.words: list[_Word] = []
        self.heredocs: list[tuple[int, int, bool]] = []


_OPERATORS = (
    "<<<", "<<-", "&>>", "&&", "||", ";;", ";&", "|&", ">>", ">|", ">&", "<&", "<>", "&>", "<<",
    "<(", ">(", "|", "&", ";", "<", ">", "(", ")",
)
_SEPARATORS = {"&&", "||", "|", "|&", "&", ";"}
_REDIRECTS = {"<", ">", ">>", ">|", ">&", "<&", "<>", "&>", "&>>", "<<<", "<<", "<<-"}
_WORD_END = frozenset(" \t\n|&;<>()")
_ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(\[[^\]]*\])?\+?=")


def _expands(cmd: str, i: int) -> bool:
    """True when the `$` at cmd[i] starts an expansion: $(...), ${...}, $name, $1, $@ ..."""
    nxt = cmd[i + 1:i + 2]
    return bool(nxt) and (nxt in "({_@*#?$!-" or nxt.isalnum())


def _word(cmd: str, i: int) -> tuple[_Word, int]:
    start, n, out, glob = i, len(cmd), [], False
    while i < n and cmd[i] not in _WORD_END:
        c = cmd[i]
        if c == "'":
            j = cmd.find("'", i + 1)
            if j < 0:
                raise _Ambiguous
            out.append(cmd[i + 1:j])
            i = j + 1
        elif c == '"':
            i += 1
            while True:
                if i >= n:
                    raise _Ambiguous
                c = cmd[i]
                if c == '"':
                    i += 1
                    break
                if c == "`" or (c == "$" and _expands(cmd, i)):
                    raise _Ambiguous
                if c == "\\" and cmd[i + 1:i + 2] in ("$", "`", '"', "\\", "\n"):
                    out.append(cmd[i + 1] if cmd[i + 1] != "\n" else "")
                    i += 2
                else:
                    out.append(c)
                    i += 1
        elif c == "\\":
            if i + 1 >= n:
                raise _Ambiguous
            out.append(cmd[i + 1] if cmd[i + 1] != "\n" else "")
            i += 2
        elif c in "`{}" or (c == "$" and (_expands(cmd, i) or cmd[i + 1:i + 2] in ("'", '"'))):
            raise _Ambiguous  # substitution, $'..'/$".." quoting, brace expansion or a group
        else:
            glob = glob or c in "*?["
            out.append(c)
            i += 1
    value = "".join(out)
    return _Word(start, i, value, cmd[start:i] == value, glob), i


def _heredoc_bodies(cmd: str, i: int, pending: list) -> int:
    """Read the bodies of the heredocs opened on the line that just ended."""
    n = len(cmd)
    for owner, delim, quoted, strip_tabs in pending:
        start = i
        while True:
            if i >= n:
                raise _Ambiguous  # no closing delimiter
            j = cmd.find("\n", i)
            end = n if j < 0 else j
            line = cmd[i:end]
            if (line.lstrip("\t") if strip_tabs else line) == delim:
                break
            i = end + 1
        body = cmd[start:i]
        if not quoted and "\\\n" in body:
            raise _Ambiguous  # the shell joins the lines and may see the delimiter elsewhere
        # An unquoted delimiter expands $... and `...` in the body: data only without them.
        owner.heredocs.append((start, i, quoted or not any(ch in body for ch in "$`\\")))
        i = end + 1
    pending.clear()
    return min(i, n)


def _parse(cmd: str) -> list[_Cmd]:
    """Split a POSIX shell line into simple commands; raise _Ambiguous on anything unmodelled."""
    cmds, cur, pending = [], _Cmd(), []
    i, n = 0, len(cmd)
    while i < n:
        c = cmd[i]
        if c in " \t":
            i += 1
        elif cmd.startswith("\\\n", i):
            i += 2
        elif c == "\n":
            cmds.append(cur)
            cur = _Cmd()
            i = _heredoc_bodies(cmd, i + 1, pending)
        elif c == "#":
            j = cmd.find("\n", i)
            i = n if j < 0 else j
        else:
            op = next((o for o in _OPERATORS if cmd.startswith(o, i)), None)
            if op is None:
                w, i = _word(cmd, i)
                if not (w.plain and w.value.isascii() and w.value.isdigit() and cmd[i:i + 1] in ("<", ">")):
                    cur.words.append(w)  # (an IO number such as the `2` of `2>&1` is not a word)
            elif op in _SEPARATORS:
                cmds.append(cur)
                cur = _Cmd()
                i += len(op)
            elif op in _REDIRECTS:
                i += len(op)
                while i < n and cmd[i] in " \t":
                    i += 1
                if i >= n or cmd[i] in _WORD_END:
                    raise _Ambiguous
                w, i = _word(cmd, i)
                if op in ("<<", "<<-"):
                    pending.append((cur, w.value, not w.plain, op == "<<-"))
            else:
                raise _Ambiguous  # ( ) <( >( ;; ;& -- subshells, process substitution, case
    cmds.append(cur)
    if pending:
        raise _Ambiguous  # a heredoc whose body never came
    return [c for c in cmds if c.words or c.heredocs]


def _walk(args: list[_Word], short_val: str, long_val: tuple[str, ...]):
    """Getopt-style walk: yield (option, value, value word) for each option and
    (None, None, word) for each operand. A value attached to its option
    (`-mmsg`, `--message=msg`) is reported with the option's own word."""
    i, n = 0, len(args)
    while i < n:
        w, v = args[i], args[i].value
        i += 1
        if v == "--":
            for rest in args[i:]:
                yield None, None, rest
            return
        if len(v) < 2 or not v.startswith("-"):
            yield None, None, w
        elif v.startswith("--"):
            name, eq, val = v.partition("=")
            if eq:
                yield name, val, w
            elif name in long_val and i < n:
                yield name, args[i].value, args[i]
                i += 1
            else:
                yield name, None, None
        else:
            for k in range(1, len(v)):
                opt = "-" + v[k]
                if v[k] not in short_val:
                    yield opt, None, None
                    continue
                if k + 1 < len(v):
                    yield opt, v[k + 1:], w
                elif i < n:
                    yield opt, args[i].value, args[i]
                    i += 1
                else:
                    yield opt, None, None
                break


def _options(args, short="", long=(), inert=(), files=(), positional=False, deny=(), stdin=()):
    """Spans that the given options (and, for a search, the first operand) take
    as data, and whether an option in `stdin` reads its value from `-`. An
    option in `deny` makes the tool run a program: _Ambiguous (so does an
    unquoted glob, which could expand to such an option)."""
    if deny and any(w.glob for w in args):
        raise _Ambiguous
    spans, operands, has_pattern, reads_stdin = [], [], False, False
    for opt, val, word in _walk(args, short, long):
        if opt is None:
            operands.append(word)
            continue
        if any(opt == d or (opt.startswith("--") and d.startswith(opt)) for d in deny):
            raise _Ambiguous  # (getopt_long and git take an unambiguous prefix as the option itself)
        has_pattern = has_pattern or opt in inert or opt in files
        if word is not None and opt in inert:
            spans.append((word.start, word.end))
        reads_stdin = reads_stdin or (opt in stdin and val == "-")
    if positional and not has_pattern and operands:
        spans.append((operands[0].start, operands[0].end))
    return spans, reads_stdin


# Commands that never execute their arguments or their input. Only these may
# make up a line that passes as data; sh, bash, ssh, xargs, python, eval, sudo,
# find, awk, sed (its `e` command), sort (--compress-program), a script path...
# are absent on purpose.
_PLAIN = frozenset({
    "cat", "tee", "head", "tail", "wc", "uniq", "cut", "tr", "ls", "pwd", "cd", "echo", "true",
    "mkdir", "ps", "dmesg",
})
_READ_ONLY_SUBCOMMANDS = {"docker": {"logs", "ps"}, "kubectl": {"logs", "get", "describe"}}
_GIT_SUBCOMMANDS = {"add", "commit", "diff", "fetch", "grep", "log", "push", "show", "status", "tag"}
_GH_SUBCOMMANDS = {"create", "edit", "comment", "view", "list", "status", "checks", "diff"}

# Per tool: short and long options that take a separate value, the options
# whose value is data ("inert"), options naming a pattern file, whether the
# first operand is the pattern, options that make the tool run a program
# ("deny"), and options that read their value from stdin when it is `-`.
# Missing a value-taking option here only costs a false block: none of these
# tools executes an operand, and the deny options are matched by prefix too.
_GREP = {
    "short": "ABCDdefm", "inert": ("-e", "--regexp"), "files": ("-f", "--file"), "positional": True,
    "long": ("--regexp", "--file", "--include", "--exclude", "--exclude-dir", "--max-count", "--context"),
}
_SEARCH = {
    "grep": _GREP, "egrep": _GREP, "fgrep": _GREP,
    "rg": {
        "short": "ABCEdefgjMmrTt", "inert": ("-e", "--regexp"), "files": ("-f", "--file"), "positional": True,
        "long": ("--regexp", "--file", "--glob", "--iglob", "--type", "--type-not", "--max-count", "--max-depth"),
        "deny": ("--pre", "--hostname-bin"),
    },
    "ag": {"short": "ABCGgmp", "long": ("--ignore", "--ignore-dir", "--depth"), "positional": True,
           "deny": ("--pager",)},
    "ack": {"short": "ABCgm", "long": ("--match", "--type", "--ignore-dir"), "inert": ("--match",),
            "positional": True, "deny": ("--pager", "--output", "--ackrc")},
    "journalctl": {
        "short": "cDFgiMopStTUu", "inert": ("-g", "--grep"),
        "long": ("--grep", "--unit", "--user-unit", "--since", "--until", "--priority", "--identifier"),
    },
}
_GIT = {
    "commit": {"short": "cCFmt", "long": ("--message", "--file"), "inert": ("-m", "--message"),
               "stdin": ("-F", "--file")},
    "tag": {"short": "mFu", "long": ("--message", "--file"), "inert": ("-m", "--message")},
    "grep": {"short": "ABCefm", "long": ("--max-depth", "--context"), "inert": ("-e",), "files": ("-f",),
             "positional": True, "deny": ("-O", "--open-files-in-pager")},
    "log": {"long": ("--grep",), "inert": ("--grep",)},
}
_GH_TEXT = {"short": "aBbFHlmprRTt", "long": ("--title", "--body", "--body-file"),
            "inert": ("-t", "--title", "-b", "--body"), "stdin": ("-F", "--body-file")}


def _inert_spans(c: _Cmd) -> list[tuple[int, int]]:
    """Spans of one simple command that it provably never executes. Raises
    _Ambiguous unless the command is one that never executes its input."""
    if not c.words:
        raise _Ambiguous  # a heredoc or redirection with no command to read it
    name, args = c.words[0].value, c.words[1:]
    if not c.words[0].plain or _ASSIGNMENT.match(name):
        raise _Ambiguous  # a quoted command name, or an env prefix (GIT_PAGER=sh ...)
    spans, reads_body = [], name in ("cat", "tee")
    if name == "git":
        i = 0
        while i < len(args) and args[i].value.startswith("-"):
            if args[i].value not in ("-C", "--no-pager", "-P"):
                raise _Ambiguous  # -c, --exec-path ... can make git run code
            i += 2 if args[i].value == "-C" else 1
        if i >= len(args) or not args[i].plain or args[i].value not in _GIT_SUBCOMMANDS:
            raise _Ambiguous
        if args[i].value in _GIT:
            spans, reads_body = _options(args[i + 1:], **_GIT[args[i].value])
    elif name == "gh":
        if len(args) < 2 or args[0].value not in ("pr", "issue") or args[1].value not in _GH_SUBCOMMANDS:
            raise _Ambiguous
        if args[1].value in ("create", "edit", "comment"):
            spans, reads_body = _options(args[2:], **_GH_TEXT)
    elif name in _SEARCH:
        spans, _ = _options(args, **_SEARCH[name])
    elif name in _READ_ONLY_SUBCOMMANDS:
        if not args or args[0].value not in _READ_ONLY_SUBCOMMANDS[name]:
            raise _Ambiguous
    elif name not in _PLAIN:
        raise _Ambiguous
    spans += [(s, e) for s, e, literal in c.heredocs if reads_body and literal]
    return spans


# --- Throwaway containers ------------------------------------------------------
#
# Agents could not clean up containers they had started for their own task
# (`docker run --rm -d --name sghf-pg ... postgres:18-alpine`): `docker stop
# sghf-pg` was refused, and the containers ran on for hours until the user
# came back. The convention: an agent labels a throwaway container AT CREATION,
# `--label aiplaybook.ephemeral=true`. Docker cannot add a label to an existing
# container, so the label proves the container was made throwaway; the hook
# checks it with `docker inspect` when the stop is issued. Anything else blocks:
# an error, a timeout, an unknown target, a missing label, a target that is not
# a literal name, and an env prefix, global flag or other docker command in the
# line that could point docker at another daemon or rename a container.

_INSPECT_TIMEOUT_S = 3
_CONTAINER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
# verb -> (short options taking a value, long options taking a value, allowed options)
_DOCKER_KILL = {
    "stop": ("st", ("--signal", "--time", "--timeout"), {"-s", "-t", "--signal", "--time", "--timeout"}),
    "kill": ("s", ("--signal",), {"-s", "--signal"}),
    "rm": ("", (), {"-f", "-v", "--force", "--volumes"}),
}


def _docker_kill(c: _Cmd) -> tuple[tuple[int, int], list[str]] | None:
    """(span of `docker [container] <verb>`, targets) for a plain `docker
    [container] stop|kill|rm`; None for any other command. Raises _Ambiguous
    for such a command that it cannot vouch for."""
    w = c.words
    if not w or w[0].value != "docker" or not w[0].plain:
        return None
    i = 2 if len(w) > 2 and w[1].value == "container" else 1
    if i >= len(w) or w[i].value not in _DOCKER_KILL:
        return None  # includes `docker --context prod stop`: a global flag is not modelled
    short, long, allowed = _DOCKER_KILL[w[i].value]
    targets = []
    for opt, _, word in _walk(w[i + 1:], short, long):
        if opt is None:
            if not _CONTAINER.fullmatch(word.value):
                raise _Ambiguous
            targets.append(word.value)
        elif opt not in allowed:
            raise _Ambiguous
    if not targets or c.heredocs:
        raise _Ambiguous
    return (w[0].start, w[i].end), targets


def _all_ephemeral(targets: list[str]) -> bool:
    """True only when docker confirms that every target carries the label."""
    try:
        proc = subprocess.run(
            ["docker", "inspect", "--type", "container", "--format", "{{json .Config.Labels}}", *targets],
            capture_output=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL,
            timeout=_INSPECT_TIMEOUT_S, check=False,
        )
        labels = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    except (OSError, ValueError, subprocess.SubprocessError):
        return False
    return (
        proc.returncode == 0
        and len(labels) == len(targets)
        and all(isinstance(lb, dict) and lb.get(EPHEMERAL_LABEL) == "true" for lb in labels)
    )


def _analyse(cmd: str):
    """(data spans, docker verb spans, docker targets) of a line, or None when
    any part of it cannot be proven."""
    try:
        data, verbs, targets = [], [], []
        for c in _parse(cmd):
            dk = _docker_kill(c)
            if dk is None:
                data += _inert_spans(c)
            else:
                verbs.append(dk[0])
                targets += dk[1]
        return data, verbs, targets
    except Exception:  # noqa: BLE001 -- _Ambiguous, or a bug here: either way it must not allow
        return None


def _inside(span: tuple[int, int], regions: list[tuple[int, int]]) -> bool:
    return any(s <= span[0] and span[1] <= e for s, e in regions)


def _may_pass(cmd: str, spans: list[tuple[int, int]]) -> bool:
    """True when every kill match is data the line never runs, or the verb of a
    `docker stop|kill|rm` whose targets docker confirms are all throwaway."""
    analysis = _analyse(cmd)
    if analysis is None:
        return False
    data, verbs, targets = analysis
    rest = [s for s in spans if not _inside(s, data)]
    return not rest or (all(_inside(s, verbs) for s in rest) and bool(targets) and _all_ephemeral(targets))


def _override_active() -> bool:
    return bool(os.environ.get(OVERRIDE_ENV, "").strip())


def _inline_override(cmd: str) -> bool:
    """True when the gated command itself carries a non-blank override reason."""
    return any(
        "".join(g or "" for g in m.groups()).strip()
        for m in _INLINE_OVERRIDE_RE.finditer(cmd)
    )


def _receipt_path() -> "os.PathLike[str] | str":
    import tempfile
    from pathlib import Path

    return Path(tempfile.gettempdir()) / "aiplaybook-termination-receipt"


def _decode_receipt(data: bytes) -> str:
    """Receipt text, honouring a BOM; raises UnicodeDecodeError only for
    BOM-marked UTF-16 that does not decode.

    The documented remedy must be performable from the shell the agent has,
    and only blankness is judged. Windows PowerShell 5.1 `echo <reason> >
    <path>` writes UTF-16LE with a BOM; `Set-Content -Encoding utf8` writes
    UTF-8 with one. cmd `echo` and PS 5.1 `Set-Content` without -Encoding write
    the OEM / ANSI code page, which is not UTF-8 once the reason has a
    non-ASCII letter: those bytes become U+FFFD, so the reason still counts,
    and the whitespace a blank receipt holds is ASCII in every one of them.
    """
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    return data.decode("utf-8-sig", errors="replace")


def _consume_receipt() -> bool:
    """One confirmation authorises exactly one stop: read AND delete.

    Fail closed on any surprise -- a receipt that cannot be read or removed
    must not authorise anything, or a stuck file becomes a standing override.
    """
    from pathlib import Path

    p = Path(_receipt_path())
    try:
        if not p.is_file():
            return False
        data = p.read_bytes()
        # Unlink BEFORE judging: whatever the content, a receipt is single-use.
        # Judging first let an undecodable receipt raise, fail the hook open,
        # and survive as a standing override.
        p.unlink()
        return bool(_decode_receipt(data).replace("\x00", "").strip())
    except (OSError, UnicodeDecodeError):
        return False


def pretooluse(event: dict):
    """In-process L1 hook: veto a termination tool call lacking user consent."""
    from scripts.rules._hook_contract import allow, bash_command, block, tool_name

    name = tool_name(event)

    # 1) Harness-level stop of a running background task / shell.
    if name in _STOP_TOOLS:
        if _override_active() or _consume_receipt():
            return allow()
        from pathlib import Path

        # Quoted, forward slashes: an unquoted `C:\Users\...` loses every
        # backslash in Git Bash (the receipt lands in a junk file in the cwd);
        # this form works unchanged in bash, PowerShell and cmd.
        receipt = Path(_receipt_path()).as_posix()
        return block(
            f"Refusing to stop a running task/shell ({name}) without explicit user "
            "confirmation. A request to *check/investigate* is NOT authority to "
            "terminate. Report -> recommend -> ask the user; only after a yes, "
            f'write the one-shot receipt: echo <short reason> > "{receipt}" '
            "(it authorises exactly one stop)."
        )

    # 2) Process/job termination issued through Bash.
    if name == "Bash":
        cmd = bash_command(event)
        spans = _kill_spans(cmd) if cmd else []
        if spans and not (_override_active() or _inline_override(cmd) or _may_pass(cmd, spans)):
            return block(
                "Refusing a process/job-termination command without explicit user "
                f"confirmation: {cmd!r}. Ask the user first; only after a yes, "
                f"re-run with the reason INLINE in the same command: "
                f'{OVERRIDE_ENV}="<short reason>" <your command>. An `export` in a '
                "prior or same call cannot work -- this hook runs before the "
                "shell does. A verb that is only text passes when the line carries it "
                "literally (a quoted commit -m / gh --body, a grep pattern, a heredoc "
                "into cat, tee or `git commit -F -`), never through $(...). Start a "
                f"throwaway container of your own with `--label {EPHEMERAL_LABEL}=true`: "
                "`docker stop|kill|rm <name>` of it then passes without asking."
            )

    return allow()


def validate() -> int:
    """No-op: this rule enforces at PreToolUse, not on a static tree."""
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="confirm-before-termination")
    parser.add_argument("subcommand", choices=["validate"])
    args = parser.parse_args(argv)
    if args.subcommand == "validate":
        return validate()
    return 2


if __name__ == "__main__":
    # File-path invocation from a consumer root: put the playbook root on
    # sys.path so `scripts.*` resolves without PYTHONPATH/`-m`.
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))
    from scripts.rules._telemetry import cli_emit
    raise SystemExit(cli_emit("confirm-before-termination", main))
