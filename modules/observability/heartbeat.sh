#!/bin/sh
# ai-playbook heartbeat. POSIX shell only: no Python, no jq.
# Usage (from a Claude Code SessionStart hook):  heartbeat.sh session-start
#
# It does three things and always exits 0, so it can never block a session:
#   1. checks that the method, the router and the state folder are in place;
#   2. appends one line to .ai-playbook-state/events.jsonl in the host project;
#   3. prints one health line on stdout, which Claude Code adds to the session context.
#
# It never logs prompt text, file contents or paths outside the project.

cmd="${1:-}"
[ "$cmd" = "session-start" ] || { echo "ai-playbook heartbeat: unknown command '$cmd'"; exit 0; }

root="${CLAUDE_PROJECT_DIR:-$(pwd)}"
method="$root/.ai-playbook"
state="$root/.ai-playbook-state"
log="$state/events.jsonl"

# Hook input arrives as JSON on stdin; read it only when it is piped in.
input=""
[ -t 0 ] || input="$(cat 2>/dev/null)"
sid="$(printf '%s' "$input" | sed -n 's/.*"session_id" *: *"\([^"]*\)".*/\1/p' | head -n 1)"
src="$(printf '%s' "$input" | sed -n 's/.*"source" *: *"\([^"]*\)".*/\1/p' | head -n 1)"
[ -n "$sid" ] || sid="unknown"
[ -n "$src" ] || src="unknown"

# 1. Checks.
if [ -s "$method/procedures/INDEX.md" ]; then m="ok"; else m="MISSING"; fi
if grep -qs '<!-- ai-playbook:begin -->' "$root/AGENTS.md"; then r="ok"; else r="MISSING"; fi

pin="none"
if [ -e "$method/.git" ]; then
  pin="$(git -C "$method" rev-parse --short HEAD 2>/dev/null || echo none)"
fi

# Dependencies overdue: rows of dependencies.md whose Due column (10th) is before today.
overdue="n/a"
deps="$method/dependencies.md"
if [ -s "$deps" ]; then
  today="$(date +%Y-%m-%d)"
  overdue="$(awk -F'|' -v t="$today" '
    $2 ~ /^ *DEP-[0-9]+ *$/ { d=$10; gsub(/ /,"",d); if (d ~ /^[0-9]{4}-[0-9]{2}-[0-9]{2}$/ && d < t) n++ }
    END { print n+0 }' "$deps")"
fi

# Upstream check: does the source repository of the submodule hold a different commit than the
# pin? At most once a day (the result is cached), and the git call is bounded so a slow or
# absent network cannot hold the session. It only reports; it never fetches or updates.
upd="n/a"
if [ -e "$method/.git" ] && [ "$pin" != "none" ]; then
  upd="unknown"
  today_d="$(date +%Y-%m-%d)"
  cache="$state/upstream-check"
  if [ -s "$cache" ] && [ "$(cut -d' ' -f1 "$cache" 2>/dev/null)" = "$today_d" ] \
     && [ "$(cut -d' ' -f2 "$cache" 2>/dev/null)" = "$pin" ]; then
    upd="$(cut -d' ' -f3 "$cache" 2>/dev/null)"
  else
    full="$(git -C "$method" rev-parse HEAD 2>/dev/null)"
    up="$(GIT_TERMINAL_PROMPT=0 GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=3" \
      git -C "$method" -c http.lowSpeedLimit=1000 -c http.lowSpeedTime=3 ls-remote origin HEAD 2>/dev/null \
      | cut -f1 | head -n 1)"
    if [ -n "$full" ] && [ -n "$up" ]; then
      if [ "$full" = "$up" ]; then upd="same"; else upd="differs-$(printf '%s' "$up" | cut -c1-7)"; fi
    fi
    mkdir -p "$state" 2>/dev/null && printf '%s %s %s\n' "$today_d" "$pin" "$upd" > "$cache" 2>/dev/null
  fi
fi

# 2. Log line. Fixed words and ids only.
l="ok"
if mkdir -p "$state" 2>/dev/null; then
  printf '{"t":"%s","event":"session-start","session":"%s","source":"%s","method":"%s","router":"%s","pin":"%s","deps_overdue":"%s","update":"%s"}\n' \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$sid" "$src" "$m" "$r" "$pin" "$overdue" "$upd" >> "$log" 2>/dev/null || l="FAILED"
else
  l="FAILED"
fi

# 3. Health line. The first words are stable so an agent can look for them.
if [ "$m" = "ok" ] && [ "$r" = "ok" ] && [ "$l" = "ok" ]; then head="ok"; else head="PROBLEM"; fi
echo "ai-playbook health: $head (method=$m router=$r log=$l pin=$pin deps_overdue=$overdue update=$upd)"
case "$upd" in
  differs-*) echo "ai-playbook health: the source repository of ai-playbook is at ${upd#differs-} and this project is pinned at $pin. Tell the owner once in the first reply and offer to review what changed; do not update by yourself (INSTALL.md, Update)." ;;
esac
if [ "$m" = "MISSING" ]; then
  echo "ai-playbook health: the method folder is empty or missing; run 'git submodule update --init' and tell the owner."
fi
exit 0
