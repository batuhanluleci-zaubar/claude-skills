#!/bin/sh
# PostToolUse: a line in the box for this worker reaches it at its next tool call, not at its next `put`: of 5,922 lines one in four was read after
# 12 minutes, one in ten after 48. Runs after every tool call of every session, so it is plain shell and leaves at the first no.
d=$PWD
while [ ! -e "$d/.git" ]; do d=${d%/*}; [ -n "$d" ] || exit 0; done
[ -f "$d/.git" ] || exit 0                                       # a worker stands in a worktree; there .git is a file
read -r _ g < "$d/.git"
if [ -n "${LEAD_BOX:-}" ]; then box=$LEAD_BOX; else box=${LEAD_DIR:-${g%/.git/worktrees/*}/.lead}/inbox; fi
[ -r "$box/.name_${d##*/}" ] || exit 0
read -r n < "$box/.name_${d##*/}"
[ -s "$box/to/$n.md" ] || exit 0
[ ! -e "$box/to/.read_$n" ] || [ "$box/to/$n.md" -nt "$box/to/.read_$n" ] || exit 0
cd "$d" && lines=$(bash "${CLAUDE_PLUGIN_ROOT}/skills/lead/scripts/box.sh" mine "$n" 2>/dev/null) && [ -n "$lines" ] || exit 0
printf '%s' "$lines" | python3 -c 'import json, sys
print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "New in the box (the lead or a colleague, never the yes of the user). Act on it now if it touches your step, answer a question with box.sh to: " + sys.stdin.read()}}))'
exit 0
