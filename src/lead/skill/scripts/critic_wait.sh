#!/usr/bin/env bash
# critic_wait.sh NAME YYYY-MM-DDTHH:MM [MIN]     run in the background as a critic's last call; its end wakes the session
# Ends when the lead wrote into critic/NEWS.md since this critic's last wait (also while it was working), when somebody writes into critic/NAME.md,
# after MIN minutes (default 45), or at the given time, the end of the watch. The folder is $LEAD_DIR/critic, else .lead/critic of the main checkout.
set -u; name="${1:?critic_wait.sh NAME YYYY-MM-DDTHH:MM [MIN]}"; end="${2:?the end of the watch, YYYY-MM-DDTHH:MM}"; min="${3:-45}"
[[ "$name" =~ ^[A-Za-z0-9_-]+$ && "$end" =~ ^20[0-9][0-9]-[0-1][0-9]-[0-3][0-9]T[0-2][0-9]:[0-5][0-9]$ && "$min" =~ ^[0-9]+$ ]] || { echo "critic_wait: NAME YYYY-MM-DDTHH:MM [MIN]"; exit 2; }
if [[ -n "${LEAD_DIR:-}" ]]; then dir="$LEAD_DIR/critic"
else common="$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" || { echo "critic_wait: not in a repository; set LEAD_DIR"; exit 2; }; dir="$(dirname "$common")/.lead/critic"; fi
news="$dir/NEWS.md"; page="$dir/$name.md"; min=$((10#$min)); start=$(date +%s)
mkdir -p "$dir/.read" && touch "$news" || exit 2                          # a guard refuses the folder: say so instead of waiting in the dark
size() { cat "$1" 2>/dev/null | wc -c | tr -d ' '; }                      # follows a link; the page may lie elsewhere
seen=$(cat "$dir/.read/$name" 2>/dev/null || echo 0); [[ "$seen" =~ ^[0-9]+$ && "$seen" -le "$(size "$news")" ]] || seen=0
p=$(size "$page")
while :; do
  n=$(size "$news")
  [[ "$n" -gt "$seen" ]] && { echo "news:"; tail -c +$((seen + 1)) "$news"; echo "$n" > "$dir/.read/$name"; exit 0; }
  [[ "$(size "$page")" != "$p" ]] && { echo "somebody wrote into $page"; exit 0; }
  [[ ! "$(date +%Y-%m-%dT%H:%M)" < "$end" ]] && { echo "$end: the watch is over, finish your page and stop"; exit 0; }
  [[ $(($(date +%s) - start)) -ge $((min * 60)) ]] && { echo "$min minutes: next round"; exit 0; }
  sleep "${CRITIC_POLL:-20}"
done
