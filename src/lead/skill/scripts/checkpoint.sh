#!/usr/bin/env bash
# One checkpoint over running workers in one call (SKILL.md "Wake"). Thin wrapper around `lead.py tick`:
#   checkpoint.sh                          every active row of .lead/state.json
#   checkpoint.sh [--repo PATH] <branch>[@base][=worktree] ...   ad-hoc branches, no state file
# Per worker one line: commits since base, minutes since the newest, +/- lines, largest file, uncommitted files and
# their age, watched log tail and job liveness, desktop session state and a question in its last message; flags first.
# Exit 0 = nothing flagged, 1 = something to act on.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
if [[ "${1:-}" == "--repo" ]]; then cd "$2" || exit 2; shift 2; fi
exec python3 "$here/lead.py" tick "$@"
