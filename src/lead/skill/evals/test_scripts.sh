#!/usr/bin/env bash
# Script tests of the lead skill: the box, who stands still, drift, and what a lead loads. test_order.sh holds the card, preflight, claims and look.
#   bash evals/test_scripts.sh      exit 0 = all passed. It passes on the installed copy too (the publisher adds a version to SKILL.md).
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"; S="$here/scripts"; T="$(mktemp -d)"; trap 'wait 2>/dev/null; rm -rf "$T"' EXIT
fail=0; n=0; ok() { n=$((n+1)); echo "ok   $1"; }; bad() { n=$((n+1)); echo "FAIL $1"; fail=1; }
check() { if grep -qE -- "$2" <<<"$3"; then ok "$1"; else bad "$1"; echo "$3" | sed 's/^/     /'; fi; }
nocheck() { if grep -qE -- "$2" <<<"$3"; then bad "$1"; echo "$3" | sed 's/^/     /'; else ok "$1"; fi; }
unset CLAUDE_CODE_SESSION_ID LEAD_DIR; export PYTHONDONTWRITEBYTECODE=1
bash "$here/evals/test_order.sh" > "$T/order.out" 2>&1 & order=$!     # beside the rest: it is the slow half

# the box: one line per step, read once per reader
export LEAD_BOX="$T/box"; B="$S/box.sh"
"$B" put CLOTHES "sleeves fit 5 of 6 | hem | needs: nothing"; "$B" put HAIR "ON IT"
out=$("$B"); check "the lead reads every new line" "^CLOTHES: [0-9:]{5} \\| sleeves fit 5 of 6 \\| hem \\| needs: nothing$" "$out"; check "of every worker" "^HAIR: .*ON IT$" "$out"
[[ -z "$("$B")" ]] && ok "a line is read once" || bad "a line was printed twice"
check "a head reads its member on its own" "^HAIR: .*ON IT$" "$("$B" BODY HAIR)"
nocheck "and nobody else's lines" "CLOTHES" "$("$B" peek HEAD2 HAIR)"
"$B" put HAIR "second"; check "peek shows it" "second" "$("$B" peek)"; check "and does not mark it" "second" "$("$B")"
nocheck "the lead of groups reads the heads only" "HAIR" "$("$B" put HAIR third; "$B" LEAD CLOTHES)"; check "a member's line is not lost" "third" "$("$B")"
"$B" put HAIR "$(printf 'x%.0s' $(seq 1 251))" >/dev/null; [[ $? == 2 ]] && ok "a line over 250 characters is refused" || bad "a long line was taken"
"$B" put ../x "y" >/dev/null; [[ $? == 2 ]] && ok "a name with a path is refused" || bad "a path was taken as a name"
echo "09:00 | new file" > "$T/box/HAIR.md"; check "a file written anew is read from its start" "new file" "$("$B")"
# 77: a put is the diary line and brings the news; nobody writes a diary by hand or sends a rule to every worker
out=$(bash "$B" put NEWS1 "ON IT"); check "a put lands in the diary with date and name (scenario 77)" "^[0-9-]+ [0-9:]+ NEWS1 \| ON IT$" "$(tail -1 "$T/diary.md")"
nocheck "a put without news is silent" "." "$out"
bash "$B" news "disk floor is 100 GB, machines.md"; out=$(bash "$B" put NEWS1 "step 1 done")
check "the next put prints the changed rule (scenario 77)" "disk floor is 100 GB" "$out"
nocheck "news is told once" "disk floor" "$(bash "$B" put NEWS1 "step 2 done")"
nocheck "a new worker is not told what it has just read" "disk floor" "$(bash "$B" put NEWS2 "ON IT")"
nocheck "diary and news are no worker's lines" "diary|news\.md" "$(bash "$B" peek)"
out=$(BOX_POLL=0.1 bash "$B" wait WAITER 0); check "a wait ends in the worker's own default" "^no answer in 0 minutes: do your own default now" "$out"
(sleep 0.5; bash "$B" to WAITER LEAD "yes to X") & out=$(BOX_POLL=0.1 bash "$B" wait WAITER 1); check "or in the answer" "LEAD \| yes to X" "$out"
# the list: two takers at once never get one piece, a lock left by a killed job does not break that, a held one is respected
for i in 1 2 3 4 5 6; do "$B" add Q "piece$i | m"; done
p_=(); for w in W1 W2 W3 W4; do ("$B" next Q $w > "$T/got.$w") & p_[${#p_[@]}]=$!; done; wait "${p_[@]}"
[[ "$(cat "$T"/got.W? | grep -o 'piece[0-9]' | sort -u | wc -l | tr -d ' ')" == 4 ]] && ok "four takers at once get four pieces" || { bad "a piece was given twice"; cat "$T"/got.W?; }
mkdir "$T/lists/.lock"; touch -t 202001010000 "$T/lists/.lock"; p_=()
for w in W5 W6; do ("$B" next Q $w > "$T/got.$w") & p_[${#p_[@]}]=$!; done; wait "${p_[@]}"
[[ "$(cat "$T"/got.W[56] | grep -o 'piece[0-9]' | sort -u | wc -l | tr -d ' ')" == 2 ]] && ok "a dead lock is cleared, two takers get two pieces" || { bad "dead lock"; cat "$T"/got.W[56]; }
"$B" add Q "piece7 | m"; mkdir "$T/lists/.lock"; out=$("$B" next Q W7 2>&1); [[ $? == 3 ]] && ok "a lock that is held is not walked over" || bad "took a piece under another's lock: $out"
rm -rf "$T/lists/.lock"; check "and the piece is still there" "yours: piece7" "$("$B" next Q W7)"; unset LEAD_BOX

# 82: who stands still is read from the transcripts' last step, not from the file's time (an app restart touches every file)
I="$T/idle"; mkdir -p "$I/repo/.lead" "$I/cfg/projects"; ( cd "$I/repo" && git init -q . && git -c user.name=t -c user.email=t@t commit -q --allow-empty -m x
  for w in busy lazy closed; do git worktree add -q "$I/$w"; done )
step() { local w; w=$(cd "$I/$1" && pwd -P); w="$I/cfg/projects/$(sed 's/[^A-Za-z0-9]/-/g' <<<"$w")"; mkdir -p "$w/sub"
  python3 -c 'import sys,time; print("{\"timestamp\":\"%s.000Z\"}" % time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time()-60*int(sys.argv[1]))))' "$2" > "$w/sub/a.jsonl"; }
step busy 1; step lazy 30; step closed 40; echo closed > "$I/repo/.lead/idle-ignore"
out=$(cd "$I/repo" && env -u LEAD_DIR CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/idle.py")
check "an idle worker is named with its minutes (scenario 82)" "^! IDLE (29|30|31)m lazy" "$out"; nocheck "a busy one and a closed one are not" "busy|closed" "$out"
check "and counted" "^workers: 2, still: 1$" "$out"
check "no free pieces for two workers is said (scenario 83)" "^! LIST 0 free pieces for 2 workers" "$out"
mkdir -p "$I/repo/.lead/lists"; echo "- [ ] a piece" > "$I/repo/.lead/lists/ANY.md"
# 88: a session that carries too much is named; its subagents' calls do not count
nocheck "no FULL without a large context" "! FULL" "$out"; L1="$I/cfg/projects/$(cd "$I/busy" && pwd -P | sed 's/[^A-Za-z0-9]/-/g')"
echo '{"message":{"usage":{"cache_creation_input_tokens":4000,"cache_read_input_tokens":262000}}}' > "$L1/m.jsonl"; echo '{"message":{"usage":{"cache_creation_input_tokens":0,"cache_read_input_tokens":900000}}}' >> "$L1/sub/a.jsonl"
idle_() { (cd "$I/repo" && env -u LEAD_DIR CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/idle.py"); }
check "a full session is named with its size (scenario 88)" "^! FULL 1: busy 266k: at the end" "$(idle_)"
nocheck "two workers are never too many (scenario 88)" "! MANY" "$(idle_)"; for w in m1 m2 m3 m4; do git -C "$I/repo" worktree add -q "$I/$w"; step $w 30; done
check "a third of six standing still is (scenario 88)" "^! MANY 5 of 6 stand still" "$(idle_)"
nocheck "a filled list: no line" "! LIST 0" "$(idle_)"

# 28: the listener ends, and so wakes the lead, at an event, at a worker who ended its turn without one, at its deadline
listen_() { (cd "$I/repo" && env -u LEAD_DIR -u LEAD_BOX LISTEN_POLL=0.1 CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/listen.py" "$@"); }
turn() { python3 -c 'import sys,time; print("{\"type\":\"assistant\",\"message\":{\"stop_reason\":\"%s\"},\"timestamp\":\"%s.000Z\"}" % (sys.argv[1], time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time()-1800))))' "$1" > "$L2/m.jsonl"; }
out=$(listen_ 99 0); check "a session over the limit wakes the lead (scenario 88)" "^! FULL 266k busy" "$out"; nocheck "and is told once" "FULL" "$(listen_ 99 0)"
L2="$I/cfg/projects/$(cd "$I/lazy" && pwd -P | sed 's/[^A-Za-z0-9]/-/g')"; turn tool_use
check "a worker with a tool running is not silent (scenario 28)" "^no event and nobody silent" "$(listen_ 8 0)"; turn end_turn
out=$(listen_ 8 0); check "one who ended its turn without an event is" "^! SILENT (29|30|31)m lazy" "$out"; check "and the lead is told to listen again" "^NOW: start listen.py again" "$out"
nocheck "a silence is told once" "SILENT" "$(listen_ 8 0)"
(sleep 0.5; cd "$I/repo" && env -u LEAD_DIR bash "$B" put HEM "DONE | hem fits") & out=$(listen_ 8 1); check "an event wakes the lead" "^HEM: .*DONE \| hem fits" "$out"
(listen_ 99 0.02 >/dev/null) & sleep 0.6; check "a second listener ends at once" "^already listening" "$(listen_ 99 0.02 2>&1)"; wait $!
nocheck "and is read with it" "HEM" "$(cd "$I/repo" && env -u LEAD_DIR bash "$B" peek)"

# drift: a file outside the brief, a file two branches change
D="$T/drift"; mkdir -p "$D"; g() { git -C "$D" -c user.name=t -c user.email=t@t "$@" >/dev/null 2>&1; }
g init -b main; echo x > "$D/a.py"; g add a.py; g commit -m a; base=$(git -C "$D" rev-parse HEAD)
for b in one two; do g switch -c $b "$base"; echo $b > "$D/a.py"; echo $b > "$D/$b.py"; g add a.py $b.py; g commit -m $b; done
printf '{"tasks":[{"id":"A","branch":"one","base":"%s","paths":["a.py"]},{"id":"B","branch":"two","base":"%s","paths":["a.py","two.py"]}]}' "$base" "$base" > "$T/d.json"
out=$(cd "$D" && python3 "$S/drift.py" "$T/d.json" 2>&1); check "a file outside the brief is named" "one\.py" "$out"; check "a file two branches change is named" "a\.py" "$out"

# critics (scenarios 18 to 22): a critic waits for news, for a line on its page, for the next round, for the end of the watch
W="$S/critic_wait.sh"; export LEAD_DIR="$T/lead" CRITIC_POLL=0.1; mkdir -p "$LEAD_DIR/critic"; N="$LEAD_DIR/critic/NEWS.md"; echo "old line" > "$N"; late=2099-01-01T00:00
check "what was written before its first wait is told" "old line" "$(bash "$W" WAY $late)"
(sleep 0.5; echo "film is there" >> "$N") & out=$(bash "$W" WAY $late); check "news wakes a critic" "film is there" "$out"; nocheck "with what is new only" "old line" "$out"
echo "while it worked" >> "$N"; check "news written during a round is not lost" "while it worked" "$(bash "$W" WAY $late 1)"
(sleep 0.5; echo "from CODE: x" >> "$LEAD_DIR/critic/WAY.md") & check "a line on its page wakes it" "somebody wrote into .*WAY\.md" "$(bash "$W" WAY $late)"
check "the next round comes by itself" "^0 minutes: next round" "$(bash "$W" WAY $late 00)"; check "08 minutes is a number" "the watch is over" "$(bash "$W" WAY 2020-01-01T00:00 08 2>&1)"
bash "$W" ../x $late >/dev/null; [[ $? == 2 ]] && ok "a name with a path is refused here too" || bad "critic_wait took a path as a name"; unset LEAD_DIR

# what a lead loads stays small. The publisher adds about 40 bytes, so the limits are checked with that room.
size() { local b; b=$(wc -c < "$here/$1" | tr -d ' '); [[ $b -le $2 ]] && ok "$1 is $b of $2 bytes" || bad "$1 is $b bytes, over $2: shorten it"; }
size SKILL.md 7000; for f in "$here"/references/*.md; do size "references/$(basename "$f")" 5500; done
all=$(cat "$here/SKILL.md" "$here"/references/*.md | wc -c | tr -d ' '); [[ $all -le 43500 ]] && ok "all rule files together are $all of 43500 bytes" || bad "all rule files are $all bytes, over 43500"
gone=; for f in $(grep -ohE '`(references/|scripts/)?[a-z_-]+\.(md|py|sh)[ `]' "$here/SKILL.md" "$here"/references/*.md | tr -d '` ' | sort -u); do b=$(basename "$f")
  [[ -e "$here/references/$b" || -e "$here/scripts/$b" || "$b" == learnings.md ]] || gone+=" $f"; done
[[ -z "$gone" ]] && ok "every page and script that is named is there" || bad "named but gone:$gone"

wait $order; rc=$?; grep -A4 '^FAIL' "$T/order.out"; [[ $rc == 0 ]] && ok "test_order.sh: $(grep -E '^[0-9]+ checks' "$T/order.out")" || bad "test_order.sh"
echo "$n checks"; [[ $fail == 0 ]] && echo "all script tests passed"; exit $fail
