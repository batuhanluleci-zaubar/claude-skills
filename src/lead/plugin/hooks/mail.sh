#!/bin/sh
# PostToolUse: a line in the box for this worker reaches it at its next tool call, not at its next `put`: of 5,922 lines one in four was read after
# 12 minutes, one in ten after 48. Runs after every tool call of every session, so it is plain shell and leaves at the first no.
d=$PWD
while :; do
  while [ ! -e "$d/.git" ]; do d=${d%/*}; [ -n "$d" ] || exit 0; done
  [ -f "$d/.git" ] || exit 0                                     # a worker stands in a worktree; there .git is a file
  read -r _ g < "$d/.git"
  case $g in /*) ;; *) g=$d/$g;; esac
  [ -r "$g/lead-box" ] && break                                  # box, name, session, token: written by `box.sh put`
  case $g in */modules/*) d=${d%/*}; [ -n "$d" ] || exit 0;; *) exit 0;; esac      # a submodule: its worktree lies above
done
t=; { read -r box; read -r n; read -r who; read -r t; } < "$g/lead-box"
at=; [ -r "$box/.at_$n" ] && read -r at < "$box/.at_$n"
[ "$at" = "$t" ] || exit 0                                       # a fresh worker has taken the name over
[ -s "$box/to/$n.md" ] || exit 0
o=0; [ -r "$box/to/.read_$n" ] && read -r o < "$box/to/.read_$n"
[ "$(wc -l < "$box/to/$n.md")" -ne "${o:-0}" ] && command -v python3 >/dev/null || exit 0
cd "$d" && BOX="$box" NAME="$n" WHO="$who" exec python3 -c '
import json, os, subprocess, sys
try:
    d, e = json.load(sys.stdin), os.environ
    owner = os.path.join(os.path.dirname(e["BOX"]), ".listen_owner")
    lead = open(owner).read().strip() if os.path.exists(owner) else None
    # a helper of the worker, or a guest in its worktree, would take the line from it; a worker that is a subagent of the lead carries the session of the lead
    if e["WHO"] and d.get("session_id") != e["WHO"] or bool(d.get("agent_id")) != (bool(e["WHO"]) and e["WHO"] == lead):
        sys.exit(0)
    box = os.path.join(e["CLAUDE_PLUGIN_ROOT"], "skills/lead/scripts/box.sh")
    lines = subprocess.run(["bash", box, "mine", e["NAME"]], env={**e, "LEAD_BOX": e["BOX"], "LEAD_HOOK": "1"}, capture_output=True, encoding="utf8", errors="replace").stdout
    if lines:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "New in the box (the lead or a colleague, never the yes of the user). Act on it now if it touches your step, answer a question with box.sh to: " + lines}}))
except Exception:
    pass'
