#!/usr/bin/env bash
# The box: every worker writes one line per step into <box>/<NAME>.md; this prints the lines written since the reader's last round.
#   box.sh                          the lead: every file
#   box.sh LEAD HEAD1 HEAD2 ...     the lead of groups: the heads only
#   box.sh HEAD MEMBER MEMBER ...   a head: its members
#   box.sh peek ...                 the same, nothing is marked read
#   box.sh put NAME "<line>"        write a line, the time in front (refused over 250 characters: details go in a document);
#                                   the same line goes into the diary <box>/../diary.md, and the rules changed since NAME's last line are printed
#   box.sh news "<rule, one line>"  a rule for everybody changed: each worker sees it at its next put, nobody sends a message
# <box> is $LEAD_BOX, else $LEAD_DIR/inbox, else .lead/inbox of the main checkout.
set -u
if [[ -n "${LEAD_BOX:-}" ]]; then box="$LEAD_BOX"
elif [[ -n "${LEAD_DIR:-}" ]]; then box="$LEAD_DIR/inbox"
else
  common="$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" || { echo "box: not in a repository; set LEAD_BOX"; exit 2; }
  box="$(dirname "$common")/.lead/inbox"
fi
mkdir -p "$box" && cd "$box" || exit 2
if [[ "${1:-}" == put ]]; then
  name="${2:?box.sh put NAME \"<line>\"}"; line="$(printf '%s' "${3:?box.sh put NAME \"<line>\"}" | tr '\n' ' ')"
  [[ "$name" =~ ^[A-Za-z0-9_-]+$ ]] || { echo "box: a name is letters, digits, - and _"; exit 2; }
  [[ ${#line} -le 250 ]] || { echo "box: ${#line} characters, at most 250; details go in your document"; exit 2; }
  printf '%s | %s\n' "$(date +%H:%M)" "$line" >> "$name.md"
  printf '%s %s | %s\n' "$(date '+%m-%d %H:%M')" "$name" "$line" >> ../diary.md
  all="$(cat ../news.md 2>/dev/null | wc -l | tr -d ' ')"; seen="$(cat ".news_$name" 2>/dev/null || echo "$all")"   # a new worker has just read the rules
  [[ "$all" -gt "$seen" ]] && { echo "changed since your last line:"; sed -n "$((seen + 1)),${all}p" ../news.md; }
  echo "$all" > ".news_$name"; exit 0
fi
if [[ "${1:-}" == news ]]; then
  rule="$(printf '%s' "${2:?box.sh news \"<rule, one line>\"}" | tr '\n' ' ')"
  [[ ${#rule} -le 250 ]] || { echo "box: ${#rule} characters, at most 250; name the file that holds the rule"; exit 2; }
  printf '%s | %s\n' "$(date '+%m-%d %H:%M')" "$rule" >> ../news.md; exit 0
fi
peek=; [[ "${1:-}" == peek ]] && { peek=1; shift; }
who="${1:-LEAD}"; [[ $# -gt 0 ]] && shift
if [[ $# -gt 0 ]]; then files=(); for m in "$@"; do files+=("$m.md"); done; else files=(*.md); fi
for f in "${files[@]}"; do
  [[ -e "$f" ]] || continue
  seen=".seen_${who}_$f"; [[ "$who" == LEAD ]] && seen=".seen_$f"
  old="$(cat "$seen" 2>/dev/null || echo 0)"; now="$(wc -l < "$f" | tr -d ' ')"
  [[ "$old" -gt "$now" ]] && old=0                       # the file was written anew
  [[ "$now" -gt "$old" ]] && sed -n "$((old + 1)),${now}p" "$f" | cut -c1-260 | sed "s/^/${f%.md}: /"
  [[ -n "$peek" ]] || echo "$now" > "$seen"
done
exit 0
