#!/usr/bin/env bash
# One holder for a thing that only one may use: an editor, a shared project, a folder, a machine before a deadline.
#   claim.sh run THING [wait=MIN] -- COMMAND ...   holds it while the command lives; taken: says by whom, exit 75
#   claim.sh hold THING until=HH:MM "<who, why>"   the lead's hold without a process (a quiet machine); ends by itself
#   claim.sh free THING | claim.sh                 gives a hold back | who holds what
# Folder: $LEAD_DIR/claims, else .lead/claims of the main checkout. On another machine: over ssh, or LEAD_DIR there.
set -u
if [[ -n "${LEAD_DIR:-}" ]]; then d="$LEAD_DIR/claims"; else
  g="$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" || { echo "claim: not in a repository; set LEAD_DIR"; exit 2; }; d="$(dirname "$g")/.lead/claims"; fi
mkdir -p "$d"; me="$(hostname -s)"
born() { LC_ALL=C TZ=UTC ps -o lstart= -p "$1" 2>/dev/null | tr -s ' ' _; }   # a pid alone may be somebody else's by now
held() {   # 0 while the claim holds; one whose process is gone or whose time is over is cleared away
  [[ -d "$d/$1" ]] || return 1
  local host= pid= end= start= c="$d/.clear_$1"
  if ! { read -r host pid end start < "$d/$1/by"; } 2>/dev/null; then       # being taken, or given back in this moment: look again
    sleep 0.3; [[ -d "$d/$1" ]] || return 1
    { read -r host pid end start < "$d/$1/by"; } 2>/dev/null || [[ -n "$(find "$d/$1" -maxdepth 0 -mmin +1 2>/dev/null)" ]] || return 0
  fi
  if [[ -n "${end:-}" && "$end" != 0 ]]; then [[ "$(date +%s)" -lt "$end" ]] && return 0
  elif [[ -n "$host" && "$host" != "$me" ]]; then return 0
  elif [[ -n "$start" ]]; then [[ "$(born "$pid")" == "$start" ]] && return 0
  elif [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then return 0; fi
  mkdir "$c" 2>/dev/null || { find "$c" -maxdepth 0 -mmin +1 -exec rmdir {} \; 2>/dev/null; return 0; }   # one clears, and only what it judged
  [[ "$(cat "$d/$1/by" 2>/dev/null)" == "${host:+$host $pid $end${start:+ $start}}" ]] && rm -rf "${d:?}/$1"
  rmdir "$c"; [[ -d "$d/$1" ]]
}
said() { echo "$1: held by $(cat "$d/$1/what" 2>/dev/null || echo '?')"; }
take() { mkdir "$d/$1" 2>/dev/null || return 1; echo "$2" > "$d/$1/by"; echo "$3" > "$d/$1/what"; }
cmd="${1:-}"; thing="${2:-}"
[[ -z "$cmd" ]] && { for x in "$d"/*/; do [[ -d "$x" ]] && x="$(basename "$x")" && held "$x" && said "$x"; done; exit 0; }
[[ "$thing" =~ ^[A-Za-z0-9_-]+$ ]] || { echo "claim: a thing is letters, digits, - and _"; exit 2; }
case "$cmd" in
  run) shift 2; min=0; [[ "${1:-}" == wait=* ]] && { min="${1#wait=}"; shift; }; [[ "${1:-}" == -- ]] && shift
    [[ $# -gt 0 ]] || { echo "claim: run THING -- COMMAND"; exit 2; }
    [[ "$min" =~ ^[0-9]+$ ]] || { echo "claim: wait=MINUTES"; exit 2; }; stop=$(( $(date +%s) + 10#$min * 60 ))
    until { ! held "$thing"; } && take "$thing" "$me $$ 0 $(born $$)" "$(whoami)@$me since $(date +%H:%M): $*"; do
      [[ "$(date +%s)" -lt "$stop" ]] || { said "$thing"; exit 75; }; sleep 5; done
    exec "$@" ;;   # the command gets the pid of the claim: who kills one kills both; the next look clears it away
  hold) u="${3#until=}"; [[ "$u" =~ ^([01][0-9]|2[0-3]):[0-5][0-9]$ ]] || { echo "claim: hold THING until=HH:MM \"<who, why>\""; exit 2; }
    end="$(date -j -f %H:%M "$u" +%s 2>/dev/null || date -d "$u" +%s)"; [[ "$end" -gt "$(date +%s)" ]] || end=$((end + 86400))
    held "$thing" && { said "$thing"; exit 75; }; take "$thing" "$me 0 $end" "${4:-the lead} until $u" || { said "$thing"; exit 75; } ;;
  free) held "$thing" && read -r _ pid _ < "$d/$thing/by" || { echo "$thing: nobody holds it"; exit 0; }
    [[ "$pid" == 0 ]] || { echo "$thing: a running job holds it, it ends with the job"; exit 75; }; rm -rf "${d:?}/$thing" ;;
  *) echo "claim: run, hold or free"; exit 2 ;;
esac
