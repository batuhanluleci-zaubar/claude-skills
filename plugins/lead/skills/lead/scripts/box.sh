#!/usr/bin/env bash
# The box: every worker writes one line per step into <box>/<NAME>.md; this prints the lines written since the reader's last round.
#   box.sh                          the lead: every file
#   box.sh LEAD HEAD1 HEAD2 ...     the lead of groups: the heads only
#   box.sh HEAD MEMBER MEMBER ...   a head: its members
#   box.sh peek ...                 the same, nothing is marked read
#   box.sh put NAME "<line>"        write a line, the time in front (refused over 250 characters: details go in a document);
#                                   the same line goes into the diary <box>/../diary.md, and the rules changed since NAME's last line are printed
#                                   it begins with START, DONE, BLOCKED, FREE or FAULT. "until=HH:MM" in it: the worker waits for a job until then, listen.py does not call it silent
#   box.sh news "<rule, one line>"  a rule for everybody changed: each worker sees it at its next put, nobody sends a message
#   box.sh to NAME ME "<line>"      a line for a colleague (or the lead's answer): NAME gets it at its next tool call (the plugin's mail.sh), else at its next put.
#                                   NAME = LEAD: it stands among ME's lines as "to you: ..."; a question wakes the lead at once
#   box.sh mine NAME                NAME's unread lines, for a turn in which it writes none
#   box.sh add GROUP "<piece> | <mark>"      a free piece at the end of the group's list, <box>/../lists/GROUP.md
#   box.sh next GROUP NAME ["<what is finished>"]   takes the first free piece (the group's list, then ANY's) and prints it; with the
#                                   text it first closes the piece NAME took last and reports it (without: that piece waits and stays NAME's)
#   box.sh wait NAME [MIN]          in the background before a turn ends on somebody's word: returns with the first line for NAME, or after
#                                   MIN minutes (default 15, at most 25: the app closes an idle session after 30): then the default counts
# <box> is $LEAD_BOX, else $LEAD_DIR/inbox, else .lead/inbox of the main checkout.
set -u; self="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
if [[ -n "${LEAD_BOX:-}" ]]; then box="$LEAD_BOX"
elif [[ -n "${LEAD_DIR:-}" ]]; then box="$LEAD_DIR/inbox"
else
  common="$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" || { echo "box: not in a repository; set LEAD_BOX"; exit 2; }
  box="$(dirname "$common")/.lead/inbox"
fi
top="$(git rev-parse --show-toplevel 2>/dev/null)"; tree="${top##*/}"
mkdir -p "$box" && cd "$box" || exit 2
named() { [[ "$1" =~ ^[A-Za-z0-9_-]+$ ]] || { echo "box: a name is letters, digits, - and _"; exit 2; }; }
short() { [[ ${#1} -le 250 ]] || { echo "box: ${#1} characters, at most 250; details go in your document"; exit 2; }; }
count() {  # FILE MARK: n = lines now, o = lines read. The mark keeps the last line read too: another one there means the file was written anew
  local last=; o=0; { read -r o; IFS= read -r last; } 2>/dev/null < "$2"; o="${o:-0}"; n="$(cat "$1" 2>/dev/null | wc -l | tr -d ' ')"
  [[ "$o" -gt "$n" || -n "$last" && "$(sed -n "${o}p" "$1" 2>/dev/null)" != "$last" ]] && o=0; return 0
}
known() {  # whose worktree this is, in its own git folder: there the plugin's hooks find box, name and session wherever it lies. Not from a hook, which has no session
  [[ -f "$top/.git" && "$1" != LEAD && -z "${LEAD_HOOK:-}" ]] || return 0
  local t="$$-$RANDOM-$(date +%s)"                         # the newest that reports as NAME gets its lines: only its token is the one in the box
  printf '%s\n' "$PWD" "$1" "${CLAUDE_CODE_SESSION_ID:-}" "$t" > "$(git -C "$top" rev-parse --path-format=absolute --git-dir)/lead-box" && echo "$t" > ".at_$1"
}
asks() { [[ -e ".at_$1" ]] || known "$1"; }                # a look at somebody's lines makes nobody that one
mark() { { echo "$n"; sed -n "${n}p" "$1" 2>/dev/null; } > "$2"; }
mine() {   # NAME's unread lines from colleagues and the lead
  local n o got= l="to/.lock_$1"; [[ -s "to/$1.md" ]] || return 0
  for _ in $(seq 50); do                                   # tool calls side by side: each line is handed over once
    mkdir "$l" 2>/dev/null && { got=1; break; }
    [[ -n "$(find "$l" -maxdepth 0 -mmin +1 2>/dev/null)" ]] && rmdir "$l" 2>/dev/null
    sleep 0.1
  done
  [[ -n "$got" ]] || return 0
  count "to/$1.md" "to/.read_$1"
  local more=; [[ $((n - o)) -gt 30 ]] && { more=$((n - o - 30)); n=$((o + 30)); }      # a hook may hand over 10,000 characters
  [[ "$n" -gt "$o" ]] && { echo "for you:"; sed -n "$((o + 1)),${n}p" "to/$1.md"; [[ -n "$more" ]] && echo "($more more: box.sh mine $1)"; mark "to/$1.md" "to/.read_$1"; }; rmdir "$l"; return 0
}
if [[ "${1:-}" == to ]]; then
  to="${2:?box.sh to NAME ME \"<line>\"}"; me="${3:?who writes}"; line="$(printf '%s' "${4:?the line}" | tr '\n' ' ')"; named "$to"; named "$me"; short "$line"; known "$me"
  [[ -n "$tree" && -e ".name_$tree" ]] && touch ".name_$tree"      # a sign of life, as a put is
  if [[ "$to" == LEAD ]]; then
    printf '%s | to you: %s\n' "$(date +%H:%M)" "$line" >> "$me.md"; printf '%s %s | to LEAD: %s\n' "$(date '+%m-%d %H:%M')" "$me" "$line" >> ../diary.md; exit 0
  fi
  mkdir -p to; printf '%s %s | %s\n' "$(date +%H:%M)" "$me" "$line" >> "to/$to.md"; exit 0
fi
if [[ "${1:-}" == mine ]]; then named "${2:?box.sh mine NAME}"; asks "$2"; mine "$2"; exit 0; fi
if [[ "${1:-}" == wait ]]; then
  named "${2:?box.sh wait NAME [MIN]}"; asks "$2"; min="${3:-15}"; [[ "$min" =~ ^[0-9]+$ && "$min" -le 25 ]] || min=25; end=$(($(date +%s) + min * 60))
  was="$(cat "to/$2.md" 2>/dev/null | wc -l | tr -d ' ')"
  while :; do
    out="$(mine "$2")"; [[ -n "$out" ]] && { echo "$out"; exit 0; }
    now="$(cat "to/$2.md" 2>/dev/null | wc -l | tr -d ' ')"; [[ "$now" -gt "$was" ]] && { echo "already handed to you on the way:"; tail -n $((now - was)) "to/$2.md"; exit 0; }
    [[ $(date +%s) -lt $end ]] || break; sleep "${BOX_POLL:-15}"; done
  echo "no answer in $min minutes: do your own default now, else box.sh next. Money, deleting, privacy, a merge, a lock and what is reserved stay open: leave them, do other work"; exit 0
fi
if [[ "${1:-}" == add || "${1:-}" == next ]]; then
  group="${2:?a group}"; named "$group"; mkdir -p ../lists; list="../lists/$group.md"; touch "$list" ../lists/ANY.md
  if [[ "$1" == add ]]; then line="$(printf '%s' "${3:?\"<piece> | <mark>\"}" | tr '\n' ' ')"
  else me="${3:?who takes it}"; named "$me"; short "${4:-}"; fi      # refused before anything is closed or taken
  lock=../lists/.lock; have=                                  # two takers never get one piece; a lock older than a minute was left by a killed job
  for _ in $(seq 100); do
    mkdir "$lock" 2>/dev/null && { have=1; break; }
    [[ -n "$(find "$lock" -maxdepth 0 -mmin +1 2>/dev/null)" ]] && mv "$lock" "$lock.old.$$" 2>/dev/null && rm -rf "$lock.old.$$"
    sleep 0.1
  done
  [[ -n "$have" ]] || { echo "box: the list is locked by another taker; try again"; exit 3; }
  if [[ "$1" == add ]]; then printf -- '- [ ] %s\n' "$line" >> "$list"; rm -rf "$lock"; exit 0; fi
  held="$(head -1 "../lists/.last_$me" 2>/dev/null)"; held="${held:-$group}"; what="$(sed -n 2p "../lists/.last_$me" 2>/dev/null)"; got=
  if [[ -n "${4:-}" && -e "../lists/$held.md" ]]; then
    last="$(ME="- [$me " WHAT="$what" awk 'index($0, ENVIRON["ME"]) == 1 { n = NR; if (substr($0, index($0, "] ") + 2) == ENVIRON["WHAT"]) x = NR } END { print x ? x : n }' "../lists/$held.md")"
    [[ -n "$last" ]] && awk -v l="$last" -v w="- [x $me $(date +%H:%M)]" 'NR == l { sub(/^- \[[^]]*\]/, w) } { print }' "../lists/$held.md" > "$lock/new" && mv "$lock/new" "../lists/$held.md"
  fi
  for g in "$group" ANY; do
    n="$(grep -n '^- \[ \] ' "../lists/$g.md" | head -1 | cut -d: -f1)"; [[ -n "$n" ]] || continue
    got="$(sed -n "${n}s/^- \[ \] //p" "../lists/$g.md")"; printf '%s\n' "$g" "$got" > "../lists/.last_$me"
    awk -v l="$n" -v w="- [$me $(date +%H:%M)]" 'NR == l { sub(/^- \[ \]/, w) } { print }' "../lists/$g.md" > "$lock/new" && mv "$lock/new" "../lists/$g.md"; break
  done
  rm -rf "$lock"
  if [[ -n "$got" ]]; then echo "yours: $got"
  else echo "no free piece: box.sh put $me \"FREE\" and stop; never invent work. Only a step your last result itself asks for, on a goal that may run now, goes on: box.sh add $group, then next"; fi
  [[ -n "${4:-}" ]] && { b="$PWD"; cd "${top:-/}" && LEAD_BOX="$b" bash "$self" put "$me" "$4"; exit $?; }      # from its own worktree: put notes whose it is
  mine "$me"; exit 0
fi
if [[ "${1:-}" == put ]]; then
  name="${2:?box.sh put NAME \"<line>\"}"; line="$(printf '%s' "${3:?box.sh put NAME \"<line>\"}" | tr '\n' ' ')"; named "$name"; short "$line"
  printf '%s | %s\n' "$(date +%H:%M)" "$line" >> "$name.md"
  printf '%s %s | %s\n' "$(date '+%m-%d %H:%M')" "$name" "$line" >> ../diary.md
  known "$name"
  if [[ -n "$tree" ]]; then                                  # seconds since 1970 of the next HH:MM, at most 12 hours away
    echo "$name" > ".name_$tree"; rm -f ".until_$tree"; [[ "$line" =~ until=([01][0-9]|2[0-3]):([0-5][0-9]) ]] && python3 -c 'import sys,time
n=time.time(); t=time.localtime(n); u=time.mktime((t[0],t[1],t[2],int(sys.argv[1]),int(sys.argv[2]),0,0,0,-1)); u+=86400*(u<=n)
if u-n<=43200: print(u)' "${BASH_REMATCH[1]}" "${BASH_REMATCH[2]}" > ".until_$tree"
  fi
  all="$(cat ../news.md 2>/dev/null | wc -l | tr -d ' ')"; seen="$(cat ".news_$name" 2>/dev/null || echo "$all")"
  if [[ ! -e ".news_$name" && -f "$top/.git" ]]; then        # a new worker has read the rules, but perhaps before a change: all since its worktree was made
    seen=$((all - $(awk -v made="$(date -r "$top/.git" +%s)" '$1 >= made' ../.news_at 2>/dev/null | wc -l))); [[ "$seen" -ge 0 ]] || seen=0
  fi
  [[ "$all" -gt "$seen" ]] && { echo "changed since your last line:"; sed -n "$((seen + 1)),${all}p" ../news.md; }
  echo "$all" > ".news_$name"; mine "$name"; exit 0
fi
if [[ "${1:-}" == news ]]; then
  rule="$(printf '%s' "${2:?box.sh news \"<rule, one line>\"}" | tr '\n' ' ')"
  [[ ${#rule} -le 250 ]] || { echo "box: ${#rule} characters, at most 250; name the file that holds the rule"; exit 2; }
  printf '%s | %s\n' "$(date '+%m-%d %H:%M')" "$rule" >> ../news.md; date +%s >> ../.news_at; exit 0
fi
peek=; [[ "${1:-}" == peek ]] && { peek=1; shift; }
who="${1:-LEAD}"; [[ $# -gt 0 ]] && shift
if [[ $# -gt 0 ]]; then files=(); for m in "$@"; do files+=("$m.md"); done; else files=(*.md); fi
for f in "${files[@]}"; do
  [[ -e "$f" ]] || continue
  seen=".seen_${who}@$f"; [[ "$who" == LEAD ]] && seen=".seen_$f"
  count "$f" "$seen"
  [[ "$n" -gt "$o" ]] && sed -n "$((o + 1)),${n}p" "$f" | cut -c1-1100 | sed "s/^/${f%.md}: /"
  [[ -n "$peek" ]] || mark "$f" "$seen"
done
for f in to/*.md; do                                       # lines nobody has read: the reader is idle, a message wakes it
  [[ -e "$f" && $# -eq 0 ]] || continue
  m="$(basename "$f" .md)"; count "$f" "to/.read_$m"
  [[ "$n" -gt "$o" && -n "$(find "$f" -mmin +30)" ]] && echo "! $m has not read $((n - o)) line(s) for 30 minutes: idle? wake it with one message"
done
exit 0
