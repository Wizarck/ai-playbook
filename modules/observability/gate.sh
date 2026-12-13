#!/bin/sh
# ai-playbook gate. POSIX shell only: no Python, no jq.
# Usage (from a Claude Code PreToolUse hook):  gate.sh 'Jira|Confluence'
#   The argument is the system word or words the approval line must name.
#
# It blocks an outward write (exit 2, reason on stderr) unless PLAN.md holds an approval line
# for the CURRENT plan revision with scope "outward write" that names the system. It fails
# closed: anything it cannot read or understand is a block, never a pass. It never blocks
# reads, and it does not decide anything else: with exit 0 the normal permission flow applies.
#
# It logs one line per decision to .ai-playbook-state/events.jsonl: fixed words, the tool
# name and a short fingerprint of the call. Never the call's content.

systems="${1:-}"
root="${CLAUDE_PROJECT_DIR:-$(pwd)}"
state="$root/.ai-playbook-state"
log="$state/events.jsonl"
# The plan in force is the most recently changed PLAN.md at the project root or in a folder
# below it (a host may keep one per project folder, up to three levels deep). Only that one
# counts, so an old approval line in another project's plan never opens the gate.
plan="$(find "$root" -maxdepth 3 -name PLAN.md -type f -not -path '*/.ai-playbook/*' -not -path '*/archive/*' \
  -exec ls -t {} + 2>/dev/null | head -n 1)"

input="$(cat 2>/dev/null)"
tool="$(printf '%s' "$input" | sed -n 's/.*"tool_name" *: *"\([^"]*\)".*/\1/p' | head -n 1)"
sid="$(printf '%s' "$input" | sed -n 's/.*"session_id" *: *"\([^"]*\)".*/\1/p' | head -n 1)"
[ -n "$sid" ] || sid="unknown"
fp="$(printf '%s' "$input" | { shasum 2>/dev/null || cksum; } | cut -c1-12 | tr -d ' ')"

record() { # decision code
  mkdir -p "$state" 2>/dev/null &&
    printf '{"t":"%s","event":"gate","session":"%s","tool":"%s","decision":"%s","code":"%s","fp":"%s"}\n' \
      "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$sid" "$tool" "$1" "$2" "$fp" >> "$log" 2>/dev/null
  return 0
}
block() { # code message
  record block "$1"
  printf 'ai-playbook gate: blocked. %s\n' "$2" >&2
  exit 2
}

[ -n "$systems" ] || block misconfigured "The hook has no system name argument. Fix the hook entry; do not retry."
[ -n "$tool" ] || block unreadable-input "Could not read the tool name from the hook input."

# Read-only tools of the Atlassian connector pass untouched. Anything not on this list is
# treated as a write, so a new write tool is gated by default.
name="${tool##*__}"
case "$name" in
  get*|search*|list*|atlassian*|discover|executeRead|resolve*) record allow read; exit 0 ;;
esac

[ -n "$plan" ] && [ -s "$plan" ] || block no-plan "There is no PLAN.md in this project, so there is no approval for this write. Show a draft and ask the human for approval first."
rev="$(sed -n 's/^Plan revision: *\([0-9][0-9]*\).*/\1/p' "$plan" | head -n 1)"
[ -n "$rev" ] || block no-revision "PLAN.md has no 'Plan revision: N' line."

# The system the line must name: taken from the tool name when it says so, else the argument.
case "$tool" in
  *[Jj]ira*) want="Jira" ;;
  *[Cc]onfluence*) want="Confluence" ;;
  *) want="$systems" ;;
esac

approved="$(awk '/^## Approval record/{p=1;next} /^## /{p=0} p' "$plan" \
  | grep -iE "^[0-9]{4}-[0-9]{2}-[0-9]{2} \| plan revision $rev \| scope: outward write:.*($want)" | head -n 1)"

if [ -n "$approved" ]; then
  record allow approved
  exit 0
fi
block no-approval "PLAN.md (revision $rev) has no approval line with scope 'outward write' naming $want. Show the draft, ask the human with a selection prompt, record the line, then try again."
