#!/usr/bin/env bash
# Script tests of the lead skill: the box, who stands still, drift, and what a lead loads. test_order.sh holds the card, preflight, claims and look.
#   bash evals/test_scripts.sh      exit 0 = all passed. It passes on the installed copy too (the publisher adds a version to SKILL.md).
set -uo pipefail; . "$(dirname "$0")/parts.sh"; B="$S/box.sh"

# a crew of its own for each part that needs one: repo, config folder, worktrees
crew() { I="$T/idle"; mkdir -p "$I/repo/.lead" "$I/cfg/projects"; ( cd "$I/repo" && git init -q . && git -c user.name=t -c user.email=t@t commit -q --allow-empty -m x
  for w in busy lazy closed; do git worktree add -q "$I/$w"; done )
  L1="$I/cfg/projects/$(cd "$I/busy" && pwd -P | sed 's/[^A-Za-z0-9]/-/g')"; L2="$I/cfg/projects/$(cd "$I/lazy" && pwd -P | sed 's/[^A-Za-z0-9]/-/g')"
  step busy 1; step lazy 30; step closed 40; echo closed > "$I/repo/.lead/idle-ignore"; mkdir "$I/a" "$I/b"; }
step() { local w; w=$(cd "$I/$1" && pwd -P); w="$I/cfg/projects/$(sed 's/[^A-Za-z0-9]/-/g' <<<"$w")"; mkdir -p "$w/sub"
  python3 -c 'import sys,time; print("{\"timestamp\":\"%s.000Z\"}" % time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time()-60*int(sys.argv[1]))))' "$2" > "$w/sub/a.jsonl"; }
idle_() { (cd "$I/repo" && env -u LEAD_DIR CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/idle.py"); }
listen_() { (cd "$I/repo" && env -u LEAD_DIR -u LEAD_BOX LISTEN_POLL=0.1 LISTEN_BATCH="${BATCH:-0}" LISTEN_HUNG="${LISTEN_HUNG-45}" CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/listen.py" "$@"); }
turn() { python3 -c 'import sys,time; print("{\"type\":\"assistant\",\"message\":{\"stop_reason\":\"%s\"},\"timestamp\":\"%s.000Z\"}" % (sys.argv[1], time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time()-1800))))' "$1" > "$L2/m.jsonl"; }
put_() { (cd "$I/${2:-repo}" && env -u LEAD_DIR -u LEAD_BOX bash "$B" put "$1" "$3"); }
# who counts as silent. row TREE FILE MINUTES STOP_REASON
row() { local w; w="$I/cfg/projects/$(cd "$I/$1" && pwd -P | sed 's/[^A-Za-z0-9]/-/g')"; mkdir -p "$w"
  python3 -c 'import sys,time; print("{\"type\":\"assistant\",\"message\":{\"stop_reason\":\"%s\"},\"timestamp\":\"%s.000Z\"}" % (sys.argv[2], time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time()-60*int(sys.argv[1])))))' "$3" "$4" > "$w/$2.jsonl"; }
tree() { git -C "$I/repo" worktree add -q -b "b$RANDOM$RANDOM" "$I/$1"; }
ci() { git -C "$I/$1" -c user.name=t -c user.email=t@t commit -qm x; }
later() { python3 -c 'import time; print(time.strftime("%H:%M", time.localtime(time.time()+3600)))'; }
own() { (cd "$I/${AT:-repo}" && env -u LEAD_DIR -u LEAD_BOX LISTEN_POLL=0.1 CLAUDE_CODE_SESSION_ID="${WHO:-S1}" CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/listen.py" "$@" 2>&1); }

lines() {
# the box: one line per step, read once per reader
export LEAD_BOX="$T/box"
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
nocheck "a new worker is not told what it has just read" "disk floor" "$(cd "$T" && bash "$B" put NEWS2 "ON IT")"
nocheck "diary and news are no worker's lines" "diary|news\.md" "$(bash "$B" peek)"
out=$(BOX_POLL=0.1 bash "$B" wait WAITER 0); check "a wait ends in the worker's own default" "^no answer in 0 minutes: do your own default now" "$out"
(sleep 0.5; bash "$B" to WAITER LEAD "yes to X") & out=$(BOX_POLL=0.1 bash "$B" wait WAITER 1); check "or in the answer" "LEAD \| yes to X" "$out"
# 1 January 2027
"$B" put SAME "one"; "$B" put SAME "two"; "$B" >/dev/null; printf '09:00 | anew 1\n09:01 | anew 2\n' > "$T/box/SAME.md"; out=$("$B")
check "a file written anew and as long as before is read from its start" "anew 1" "$out"; check "to its end" "anew 2" "$out"; nocheck "and once" "anew" "$("$B")"
"$B" to SAME HAIR "old word"; "$B" mine SAME >/dev/null; echo "09:00 LEAD | new word" > "$T/box/to/SAME.md"; check "a colleague's file too" "new word" "$("$B" mine SAME)"
echo 1 > "$T/box/.seen_SAME.md"; out=$("$B"); check "a mark of the older form still counts" "anew 2" "$out"; nocheck "and hides what was read" "anew 1" "$out"
mkdir "$T/r"; git -C "$T/r" init -q; git -C "$T/r" -c user.name=t -c user.email=t@t commit -q --allow-empty -m x; git -C "$T/r" worktree add -q "$T/fresh"; git -C "$T/r" worktree add -q "$T/young"; touch -t 203001010000 "$T/young/.git"
"$B" news "no sudo anywhere"; check "a rule changed before a worker's first put is told" "no sudo anywhere" "$(cd "$T/fresh" && "$B" put FRESH "ON IT")"; nocheck "and once" "sudo" "$(cd "$T/fresh" && "$B" put FRESH "half")"
nocheck "one from before its worktree was made is not" "sudo" "$(cd "$T/young" && "$B" put YOUNG "ON IT")"
}

locks() { export LEAD_BOX="$T/box"; mkdir -p "$T/box"
# the list: two takers at once never get one piece, a lock left by a killed job does not break that, a held one is respected
for i in 1 2 3 4 5 6; do "$B" add Q "piece$i | m"; done
p_=(); for w in W1 W2 W3 W4; do ("$B" next Q $w > "$T/got.$w") & p_[${#p_[@]}]=$!; done; wait "${p_[@]}"
[[ "$(cat "$T"/got.W? | grep -o 'piece[0-9]' | sort -u | wc -l | tr -d ' ')" == 4 ]] && ok "four takers at once get four pieces" || { bad "a piece was given twice"; cat "$T"/got.W?; }
mkdir "$T/lists/.lock"; touch -t 202001010000 "$T/lists/.lock"; p_=()
for w in W5 W6; do ("$B" next Q $w > "$T/got.$w") & p_[${#p_[@]}]=$!; done; wait "${p_[@]}"
[[ "$(cat "$T"/got.W[56] | grep -o 'piece[0-9]' | sort -u | wc -l | tr -d ' ')" == 2 ]] && ok "a dead lock is cleared, two takers get two pieces" || { bad "dead lock"; cat "$T"/got.W[56]; }
"$B" add Q "piece7 | m"; mkdir "$T/lists/.lock"; out=$("$B" next Q W7 2>&1); [[ $? == 3 ]] && ok "a lock that is held is not walked over" || bad "took a piece under another's lock: $out"
rm -rf "$T/lists/.lock"; check "and the piece is still there" "yours: piece7" "$("$B" next Q W7)"
}

lists() {
# the list again: an add beside a taker, a refused report, a piece put on top by hand
export LEAD_BOX="$T/box2"; L="$T/lists"; mkdir -p "$L"; for i in $(seq 60); do echo "- [ ] old$i | m"; done > "$L/R.md"
(for i in $(seq 40); do "$B" next R A1 >/dev/null; done) & p1=$!; (for i in $(seq 40); do "$B" add R "new$i | m"; done) & wait $p1 $!
check "an add while another takes is not lost" "^40$" "$(grep -c 'new[0-9]' "$L/R.md")"
for i in 1 2 3; do "$B" add P "p$i | m"; done; "$B" next P A2 >/dev/null; "$B" next P A2 "$(printf 'x%.0s' $(seq 251))" >/dev/null; "$B" next P A2 "p1 done" >/dev/null
nocheck "a report too long takes nothing, so the retry closes no piece unseen" "\[x A2 [0-9:]+\] p2" "$(cat "$L/P.md")"
"$B" add K "waits | m"; "$B" next K A3 >/dev/null; printf '%s\n' "- [ ] urgent | m" "$(cat "$L/K.md")" > "$T/k"; mv "$T/k" "$L/K.md"; "$B" next K A3 >/dev/null; "$B" next K A3 "urgent done" >/dev/null
check "the piece taken last is closed, wherever it stands" "\[x A3 [0-9:]+\] urgent" "$(cat "$L/K.md")"
"$B" put HAIR_SKIN "BLOCKED | key"; "$B" put SKIN a; "$B" HAIR SKIN >/dev/null; check "head HAIR reading SKIN does not mark the lead's HAIR_SKIN" "BLOCKED" "$("$B")"
}

still() { crew
# 82: who stands still is read from the transcripts' last step, not from the file's time (an app restart touches every file)
out=$(cd "$I/repo" && env -u LEAD_DIR CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/idle.py")
check "an idle worker is named with its minutes (scenario 82)" "^! IDLE (29|30|31)m lazy" "$out"; nocheck "a busy one and a closed one are not" "busy|closed" "$out"
check "and counted" "^workers: 2, still: 1$" "$out"
check "no free pieces for two workers is said (scenario 83)" "^! LIST 0 free pieces for 2 workers" "$out"
mkdir -p "$I/repo/.lead/lists"; echo "- [ ] a piece" > "$I/repo/.lead/lists/ANY.md"
# 88: a session that carries too much is named; its subagents' calls do not count
nocheck "no FULL without a large context" "! FULL" "$out"
first='{"message":{"usage":{"cache_creation_input_tokens":4000,"cache_read_input_tokens":96000}}}'; printf '%s\n' "$first" '{"message":{"usage":{"cache_creation_input_tokens":0,"cache_read_input_tokens":240000}}}' > "$L1/m.jsonl"; nocheck "one that started at 100k and grew by 140k is not full" "! FULL" "$(idle_)"
printf '%s\n' "$first" '{"message":{"usage":{"cache_creation_input_tokens":4000,"cache_read_input_tokens":262000}}}' '{"message":{"usage":{"cache_creation_input_tokens":0,"cache_read_input_tokens":0}}}' > "$L1/m.jsonl"; echo '{"message":{"usage":{"cache_creation_input_tokens":0,"cache_read_input_tokens":900000}}}' >> "$L1/sub/a.jsonl"
check "a full session is named with its size (scenario 88)" "^! FULL 1: busy 266k: at the end" "$(idle_)"
nocheck "two workers are never too many (scenario 88)" "! MANY" "$(idle_)"; for w in m1 m2 m3 m4; do git -C "$I/repo" worktree add -q "$I/$w"; step $w 30; done
check "a third of six standing still is (scenario 88)" "^! MANY 5 of 6 stand still" "$(idle_)"
nocheck "a filled list: no line" "! LIST 0" "$(idle_)"
check "a word that is no number is said, no traceback (1 January)" "^idle: 'ten' is no number" "$(cd "$I/repo" && python3 "$S/idle.py" ten 2>&1)"
# a transcript is read again when it grew, and only then
out=$(cd "$S" && python3 - "$L1/m.jsonl" <<'PY'
import builtins, sys, time, idle
n, real = 0, open
def counted(*a, **k):
    global n; n += 1; return real(*a, **k)
idle.open = counted; p = sys.argv[1]; line = '{"timestamp":"2026-12-31T10:00:0%d.000Z"}\n'
with real(p, "a") as f: f.write(line % 1)
a = [idle.stamp(p) for _ in range(5)]; print("reads", n)
with real(p, "a") as f: f.write(line % 2)
print("grew", idle.stamp(p) - a[0], "reads", n)
PY
)
check "an unchanged transcript is read once" "^reads 1$" "$out"; check "a grown one again" "^grew 1 reads 2$" "$out"
}

listens() { crew
# 28: the listener ends, and so wakes the lead, at an event, at a worker who ended its turn without one, at its deadline
turn tool_use
check "a worker with a tool running is not silent (scenario 28)" "^no event and nobody silent" "$(listen_ 8 0)"; turn end_turn
out=$(listen_ 8 0); check "one who ended its turn without an event is" "^! SILENT (29|30|31)m lazy" "$out"; check "and the lead is told to listen again" "^NOW: start listen.py again" "$out"
nocheck "a silence is told once" "SILENT" "$(listen_ 8 0)"
(sleep 0.5; cd "$I/repo" && env -u LEAD_DIR bash "$B" put HEM "DONE | hem fits") & out=$(listen_ 8 1); check "an event wakes the lead" "^HEM: .*DONE \| hem fits" "$out"
(listen_ 99 0.02 >/dev/null) & sleep 0.6; check "a second listener ends at once" "^already listening" "$(listen_ 99 0.02 2>&1)"; wait $!
nocheck "and is read with it" "HEM" "$(cd "$I/repo" && env -u LEAD_DIR bash "$B" peek)"
# 1 January 2027: an output nobody takes, a word it does not know, a wait that costs next to nothing
put_ CLAIM repo "DONE | all green"; check "a DONE names the review page" "^DONE is a claim: /.*/references/review-merge.md" "$(listen_ 99 0)"; nocheck "no DONE, no page" "is a claim" "$(listen_ 99 0)"
put_ PIPE repo "DONE | piped"; listen_ 99 0 2>/dev/null | true; out=$(listen_ 99 0); check "listen.py | true loses no event" "PIPE: .*DONE \| piped" "$out"; nocheck "and it is told once" "piped" "$(listen_ 99 0)"
mkdir "$T/slow"; printf '#!/bin/sh\n/bin/bash "$@"\n[ "$2" = peek ] || sleep 9\n' > "$T/slow/bash"; chmod +x "$T/slow/bash"; put_ KILL repo "DONE | before the kill"
(cd "$I/repo" && env -u LEAD_DIR -u LEAD_BOX PATH="$T/slow:$PATH" LISTEN_BATCH=0 CLAUDE_CONFIG_DIR="$I/cfg" python3 -c 'import subprocess,sys
try: subprocess.run([sys.executable, sys.argv[1], "99", "0"], timeout=3)
except subprocess.TimeoutExpired: pass' "$S/listen.py"); check "a listener killed after the box marked its lines loses none" "KILL: .*before the kill" "$(listen_ 99 0)"
for w in "off ." "x" "16 soon"; do out=$(listen_ $w 2>&1); check "listen.py $w is not understood" "^listen: not understood: $w" "$out"; nocheck "and no traceback" "Traceback" "$out"; done
mkdir "$T/bin"; printf '#!/bin/sh\necho x >> "%s"\nexec /bin/bash "$@"\n' "$T/calls" > "$T/bin/bash"; chmod +x "$T/bin/bash"; PATH="$T/bin:$PATH" listen_ 99 0.04 >/dev/null
out=$(wc -l < "$T/calls" | tr -d ' '); [[ $out -le 2 ]] && ok "the box is read when it changed, not at every poll" || bad "$out box.sh runs in an idle wait"
}

wakes() { crew
# an urgent line wakes at once, others come together; a stated wait is no silence; a full session is named once
(sleep 0.3; put_ HEM repo "DONE one"; sleep 0.5; put_ HEM repo "DONE two") & out=$(BATCH=0.02 listen_ 99 1); wait $!
check "two plain lines make one wake" "DONE one.*DONE two" "$(tr '\n' ' ' <<<"$out")"
put_ HEM repo "half done | needs: nothing"; nocheck "a plain line does not wake at once" "no event" "$(BATCH=9 listen_ 99 0.01)"
t0=$SECONDS; (sleep 0.3; put_ HEM repo "BLOCKED no key | wait | needs: nothing") & out=$(BATCH=9 listen_ 99 0.5); wait $!
check "BLOCKED wakes" "BLOCKED no key" "$out"; [[ $((SECONDS - t0)) -lt 15 ]] && ok "and at once, not at the deadline" || bad "BLOCKED waited for the deadline"
turn end_turn; rm -f "$I/repo/.lead/.listen_told.json"; put_ LAZY lazy "render | until=$(later)"
nocheck "a stated wait is no silence" "SILENT .* lazy" "$(listen_ 8 0)"
put_ LAZY lazy "render came"; check "the next put ends it" "SILENT .* lazy" "$(listen_ 8 0)"
rm -f "$I/repo/.lead/.listen_told.json"
python3 -c 'import time; print("{\"message\":{\"usage\":{\"cache_read_input_tokens\":9000}}}\n{\"timestamp\":\"%s.000Z\",\"message\":{\"usage\":{\"cache_creation_input_tokens\":0,\"cache_read_input_tokens\":160000}}}" % time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()))' > "$L1/m.jsonl"
put_ BUSYNAME busy "half"; check "a full session is named at a wake" "^! FULL busy 160k" "$(listen_ 99 0)"; nocheck "and once" "FULL" "$(listen_ 99 0)"
check "and is told itself, under its box name" "LEAD \| FULL" "$(put_ BUSYNAME busy "next step")"
mkdir -p "$I/cfg/projects/lead"; cp "$L1/m.jsonl" "$I/cfg/projects/lead/S1.jsonl"; check "the lead's own session is named too" "^! FULL LEAD 160k: this is you" "$(own 99 0)"; nocheck "once" "FULL LEAD" "$(own 99 0)"
}

silent() { crew
tree err; row err m 30 stop_sequence; check "a worker stopped by an API error is silent" "SILENT (29|30|31)m err" "$(listen_ 8 0)"
tree two; row two new 30 tool_use; row two old 300 end_turn; touch -t 203001010000 "$I"/cfg/projects/*-two/old.jsonl; nocheck "an old transcript touched by a restart is not the session" "m two:" "$(listen_ 8 0)"
tree a/same; tree b/same; row a/same m 30 end_turn; row b/same m 40 end_turn; listen_ 8 0 >/dev/null; nocheck "two worktrees of one name are told once" "SILENT" "$(listen_ 8 0)"
for w in hair hair-2 eye-2; do tree $w; row $w m 30 end_turn; done; echo "hair  # closed 2 Jan" > "$I/repo/.lead/idle-ignore"; out=$(listen_ 8 0)
check "ignoring hair does not hide hair-2" "m hair-2:" "$out"; check "a remark hides nobody" "m eye-2:" "$out"; nocheck "hair itself is hidden" "m hair:" "$out$(idle_)"
tree leadwt; row leadwt m 30 end_turn; nocheck "the lead's own worktree is no worker" "leadwt" "$(cd "$I/leadwt" && env -u LEAD_DIR LISTEN_POLL=0.1 CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/listen.py" 8 0)"
nocheck "LEAD_DIR from outside the repo still sees the workers" "workers: 0" "$(cd "$T" && LEAD_DIR="$I/repo/.lead" CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/idle.py" 2>&1)"
(cd "$I/repo"; env -u LEAD_DIR bash "$B" put HEAD "for the lead"; env -u LEAD_DIR bash "$B" put MEMBER small); nocheck "with heads named, a member does not wake the lead" "MEMBER" "$(listen_ 99 0 HEAD)"; listen_ 99 0 >/dev/null
printf '09:00 | BLOCKED | a%s\n' "$(printf 'ü%.0s' $(seq 200))" > "$I/repo/.lead/inbox/UML.md"; check "a cut umlaut does not kill the listener" "^UML: .*BLOCKED" "$(LC_ALL=C listen_ 99 0 2>&1)"
}

hangs() { crew
# a worker that hangs, two workers in one file
hung() { LISTEN_HUNG="$1" listen_ 8 0; }
tree stuck; row stuck m 60 tool_use; check "a worker whose tool hangs is named" "^! HUNG (59|60|61)m stuck" "$(hung 45)"; nocheck "and once" "HUNG" "$(hung 45)"
tree slow; row slow m 30 tool_use; nocheck "one that works for 30 minutes is not" "m slow" "$(hung 45)"
tree wait; row wait m 60 tool_use; put_ WAIT wait "render | until=$(later)"; nocheck "nor one that said until when" "HUNG .* wait:" "$(hung 45)"
# a limit is no idleness, a job of its own is no silence
says() { python3 -c 'import json,sys,time; s=time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(time.time()-60*int(sys.argv[1]))); [print(json.dumps({**json.loads(r), "timestamp": s}, separators=(",", ":"))) for r in sys.argv[2:]]' "$2" "${@:3}" > "$I/cfg/projects/$(cd "$I/$1" && pwd -P | sed 's/[^A-Za-z0-9]/-/g')/m.jsonl"; }
tree lim; row lim m 3 end_turn; says lim 3 '{"type":"assistant","error":"rate_limit","message":{"stop_reason":"stop_sequence","content":[{"type":"text","text":"limit, resets 10pm"}]}}'; out=$(listen_ 8 0)
check "a worker stopped by the usage limit is told so, at once" "^! LIMIT lim: limit, resets 10pm: .*do not close it" "$out"; nocheck "not as an idle one" "SILENT.* lim" "$out"; nocheck "and once" "LIMIT" "$(listen_ 8 0)"
says_() { rm -f "$I/repo/.lead/.listen_told.json"; says "$1" 33 "${@:2}"; }
tree err; row err m 3 end_turn; says err 3 '{"type":"assistant","error":"server_error","message":{"stop_reason":"stop_sequence","content":[{"type":"text","text":"API Error: 529 overloaded"}]}}'; out=$(listen_ 8 0)
check "another error of the API is told at once by its name" "^! ERROR err: server_error API Error: 529 overloaded: " "$out"; nocheck "and not as the limit" "LIMIT err" "$out"
start='{"type":"user","message":{"content":[{"type":"tool_result","content":"Command running in background with ID: bxy12. Output"}]}}'; done_='{"type":"queue-operation","content":"<task-notification>\n<task-id>bxy12</task-id>\n<status>completed</status>"}'; end_='{"type":"assistant","message":{"stop_reason":"end_turn"}}'
tree jb; row jb m 30 end_turn; says jb 30 "$start" "$end_"; nocheck "one that waits for its own job is not silent at 30 minutes" "SILENT.* jb" "$(listen_ 16 0)"
says jb 50 "$start" "$end_"; check "at 50 the job is asked for" "^! SILENT (49|50|51)m jb: its background job" "$(listen_ 16 0)"; says jb 31 "$start" "$done_" "$end_"; check "once the job has ended it counts" "^! SILENT (30|31|32)m jb: its turn has ended" "$(listen_ 16 0)"
# as real transcripts have them: a start far back, a monitor's event, an agent resumed after its end; TaskStop, which sends no notice
far="{\"type\":\"attachment\",\"x\":\"$(head -c 500000 /dev/zero | tr '\0' x)\"}"; says_ jb "$start" "$far" "$end_"; nocheck "a job started 500 KB ago still counts" "SILENT.* jb" "$(listen_ 16 0)"
mon='{"type":"user","message":{"content":[{"type":"tool_result","content":"Monitor started (task mon12, expires in 30m unless"}]}}'; note() { echo '{"type":"queue-operation","content":"<task-notification>\n<task-id>'"$1"'</task-id>\n'"$2"'\n</task-notification>"}'; }
says_ jb "$mon" "$(note mon12 '<event>half</event>')" "$end_"; nocheck "a monitor that told one event still watches" "SILENT.* jb" "$(listen_ 16 0)"
says_ jb "$mon" "$(note mon12 '<event>[Monitor expired after 30m]</event>')" "$end_"; check "an expired one does not" "^! SILENT 3.m jb: its turn has ended" "$(listen_ 16 0)"
says_ jb "${start/Command running in background with ID: bxy12/internal metadata agentId: a77}" "$(note a77 '<status>completed</status>')" '{"type":"user","message":{"content":[{"type":"tool_result","content":"{\"resumedAgentId\":\"a77\"}"}]}}' "$end_"; nocheck "a resumed agent runs again" "SILENT.* jb" "$(listen_ 16 0)"
says_ jb "$start" '{"type":"user","message":{"content":[{"type":"tool_result","content":"{\"message\":\"Successfully stopped task: bxy12 (sleep)\"}"}]}}' "$end_"; check "a job the worker stopped is over" "^! SILENT 3.m jb: its turn has ended" "$(listen_ 16 0)"
tree past; row past m 50 end_turn; nocheck "an ended turn is never HUNG, also with a long QUIET" "HUNG.* past" "$(listen_ 60 0)"
}

outage() { crew
# measured 21 December to 1 January: an open turn without a step for 12 minutes never went on by itself before 45
by_default() { (cd "$I/repo" && env -u LEAD_DIR -u LEAD_BOX -u LISTEN_HUNG CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/listen.py" 99 0); }
tree late; row late m 25 tool_use; tree calm; row calm m 15 tool_use; out=$(by_default); check "twenty minutes are enough" "^! HUNG (24|25|26)m late" "$out"; nocheck "fifteen are not" "m calm" "$out"
# a session that died in mid-turn is none of the running ones; a list without the lead itself proves nothing
U=0a1b2c3d-0000-4000-8000-00000000000; mkdir "$T/cl"; list_() { printf '#!/bin/sh\necho %s\n' "'$1'" > "$T/cl/claude"; chmod +x "$T/cl/claude"; rm -f "$I/repo/.lead/.listen_told.json"; (cd "$I/repo" && env -u LEAD_DIR -u LEAD_BOX -u LISTEN_HUNG CLAUDE_CODE_SESSION_ID=${U}9 PATH="$T/cl:$PATH" CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/listen.py" 99 0); }
tree dd; row dd ${U}1 30 tool_use; out=$(list_ "[{\"sessionId\":\"${U}9\"}]"); check "a dead session is told as gone" "^! GONE (29|30|31)m dd: " "$out"; nocheck "not as hung" "HUNG.* dd" "$out"
check "one that runs is hung" "^! HUNG .*m dd: no step" "$(list_ "[{\"sessionId\":\"${U}9\"},{\"sessionId\":\"${U}1\"}]")"; out=$(list_ "[{\"sessionId\":\"x\"}]"); check "a list without the lead proves nothing" "^! HUNG .*m dd" "$out"; check "nor does no answer" "^! HUNG .*m dd" "$(list_ "no json")"; rm "$I/cfg/projects/"*-dd/*.jsonl
for w in o1 o2 o3; do tree $w; row $w m 30 tool_use; done; out=$(by_default); check "three at once are an outage, in one line" "^! HUNG 3 at once .*o1.*: an outage" "$out"; nocheck "not one line each" "m o1: " "$out"
}

overlap() { crew
for w in ov1 ov2 ov3; do tree $w; row $w m 1 tool_use; echo $w > "$I/$w/only_$w"; git -C "$I/$w" add .; done
echo 1 > "$I/ov1/same.py"; git -C "$I/ov1" add .; ci ov1; echo 2 > "$I/ov2/same.py"; git -C "$I/ov2" add .; out=$(listen_ 99 0)
check "two workers in one file are named, one of them not committed yet" "^! OVERLAP same\.py: ov1 \+ ov2: " "$out"; nocheck "one with files of its own is not" "OVERLAP.*ov3" "$out"; nocheck "an overlap is told once" "OVERLAP" "$(listen_ 99 0)"
# 1 January 2027: what git said about two commits is asked once; a new commit is seen all the same
mkdir "$T/bin"; printf '#!/bin/sh\necho "$*" >> "%s"\nexec "%s" "$@"\n' "$T/calls" "$(command -v git)" > "$T/bin/git"; chmod +x "$T/bin/git"; PATH="$T/bin:$PATH" listen_ 99 0 >/dev/null
nocheck "a second wake asks nothing about the same commits" "merge-base|log -z|diff -z" "$(cat "$T/calls")"; check "but looks at every worktree" "ov2 status" "$(cat "$T/calls")"
echo 3 > "$I/ov3/same.py"; git -C "$I/ov3" add .; ci ov3; check "a commit after that is seen" "^! OVERLAP same\.py: ov1 \+ ov2 \+ ov3: " "$(listen_ 99 0)"
for w in ov1 ov2 ov3; do echo one > "$I/$w/same.py"; done; for w in ov2 ov3; do git -C "$I/$w" rm -qf --cached same.py 2>/dev/null; rm "$I/$w/same.py"; ci $w; done; listen_ 99 0 >/dev/null; echo 4 > "$I/ov2/same.py"
check "a file shared, settled and shared again is told again" "^! OVERLAP same\.py: ov1 \+ ov2: " "$(listen_ 99 0)"
}

merged() { crew
echo 1 > "$I/repo/same.py"; echo 1 > "$I/repo/late.py"; git -C "$I/repo" add same.py late.py; ci repo; for w in mg mb; do tree $w; row $w m 1 tool_use; done
echo 2 > "$I/mb/late.py"; git -C "$I/mb" commit -q -a -m b --author "t <t@t>" 2>/dev/null || { git -C "$I/mb" add -A; ci mb; }; echo 3 > "$I/repo/late.py"; git -C "$I/repo" add late.py; ci repo
echo 1 > "$I/mg/mine"; git -C "$I/mg" add .; ci mg; git -C "$I/mg" -c user.name=t -c user.email=t@t merge -q -m m "$(git -C "$I/repo" rev-parse HEAD)" >/dev/null; nocheck "a merged default branch is not the worker's change" "OVERLAP.*mg" "$(listen_ 99 0)"
echo 1 > "$I/mg/new.py"; echo 2 > "$I/mb/new.py"; check "two untracked files of one name are" "OVERLAP new\.py: (mg \+ mb|mb \+ mg): " "$(listen_ 99 0)"
}

hook() { crew
# the plugin's hook: the lead's turn does not end unheard, and its page comes back after a compaction
G="$here/../plugin/hooks/lead_guard.py"; [[ -e "$G" ]] || G="$here/../../hooks/lead_guard.py"; mkdir -p "$T/plug/skills"; ln -s "$here" "$T/plug/skills/lead"
guard() { printf '{"session_id":"%s","cwd":"%s","hook_event_name":"%s"%s}' "$1" "$I/${AT:-repo}" "$2" "${3:-}" | (cd / && env -u LEAD_DIR CLAUDE_CONFIG_DIR="$I/cfg" CLAUDE_PLUGIN_ROOT="$T/plug" python3 "$G" 2>&1); echo "exit $?"; }
check "a session that never listened ends freely" "^exit 0$" "$(guard S1 Stop)"; own 99 0 >/dev/null
out=$(guard S1 Stop); check "the lead does not end its turn unheard" "^exit 2$" "$out"; check "and is told the command" "start listen\.py in the background" "$out"
check "another session ends freely" "^exit 0$" "$(guard S2 Stop)"; check "it is asked once, never in a circle" "^exit 0$" "$(guard S1 Stop ',"stop_hook_active":true')"
own 99 0.05 >/dev/null & sleep 0.8; check "with a listener running it ends" "^exit 0$" "$(guard S1 Stop)"; wait $!
echo "GOAL word for word" > "$I/repo/.lead/START-HERE.md"; check "after a compaction the page comes back" "^GOAL word for word$" "$(guard S1 SessionStart)"; nocheck "to the lead only" "GOAL" "$(guard S2 SessionStart)"; nocheck "not to its subagent" "GOAL" "$(guard S1 SessionStart ',"agent_id":"a1"')"
own off; check "listen.py off ends it" "^exit 0$" "$(guard S1 Stop)"; check "broken input stops nobody" "^0$" "$(echo x | python3 "$G" >/dev/null 2>&1; echo $?)"
tree stuck; row stuck m 60 tool_use; own 99 0 >/dev/null; (cd "$I/repo" && put_ STUCK stuck x >/dev/null); out=$(cd "$I/stuck" && env -u LEAD_DIR -u LEAD_BOX CLAUDE_CODE_SESSION_ID=W1 CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/listen.py" 99 0 2>&1)
check "a worker does not take the lead's listener" "only the lead listens" "$out"; check "the lead stays guarded" "^exit 2$" "$(guard S1 Stop)"
python3 -c 'print("x" * 12000)' > "$I/repo/.lead/START-HERE.md"; out=$(guard S1 SessionStart); check "a page over the hook's cap says so" "CUT at 9000 of 12001" "$out"; [[ ${#out} -lt 10000 ]] && ok "and stays under it" || bad "page over the cap"
rm "$I/repo/.lead/START-HERE.md"; check "a missing page is said" "it is missing" "$(guard S1 SessionStart)"
own 99 1 >/dev/null & sleep 0.8; own off; sleep 0.5; kill -0 $! 2>/dev/null && { bad "off leaves the listener running"; kill $!; } || ok "off ends a running listener"
mkdir -p "$T/nofc"; echo 'raise ImportError("no fcntl")' > "$T/nofc/fcntl.py"; out=$(echo '{}' | PYTHONPATH="$T/nofc" python3 -c 'import sys; sys.path.insert(0, sys.argv[2]); exec(open(sys.argv[1]).read())' "$G" "$T/nofc" 2>&1; echo "exit $?"); check "without fcntl (Windows) the hook is silent" "^exit 0$" "$out"
J="$(dirname "$G")/hooks.json"; out=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["hooks"]["Stop"][0]["hooks"][0]["command"])' "$J"); CLAUDE_PLUGIN_ROOT="$T/gone" bash -c "$out" </dev/null >/dev/null 2>&1; [[ $? == 0 ]] && ok "a plugin folder that is gone blocks nobody" || bad "a missing hook file blocks every session"
# 1 January 2027: two leads, LEAD_DIR on the command line only, a lead that stands in a worker's worktree
own 99 0 >/dev/null; own 99 0.1 >/dev/null & sleep 1.5; out=$(WHO=S2 own 99 0); check "a second lead is told whose listener it is" "^already listening: for session S1, not for yours" "$out"
check "and cannot end it" "the listener is session S1's, not yours" "$(WHO=S2 own off)"; wait $!; check "the first stays guarded" "^exit 2$" "$(guard S1 Stop)"
check "one who takes it over is told from whom" "^! LEAD the listener was session S1's" "$(WHO=S2 own 99 0)"; nocheck "once" "! LEAD" "$(WHO=S2 own 99 0)"; WHO=S2 own off
(cd "$I/repo" && LEAD_DIR="$T/else" CLAUDE_CODE_SESSION_ID=S3 CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/listen.py" 99 0 >/dev/null 2>&1); check "LEAD_DIR on the command line only: the lead is guarded" "^exit 2$" "$(guard S3 Stop)"
(cd "$I/repo" && LEAD_DIR="$T/else" CLAUDE_CODE_SESSION_ID=S3 CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/listen.py" off); check "until it says off" "^exit 0$" "$(guard S3 Stop)"
own 99 0 >/dev/null; printf 'busy\nlazy\nclosed\n' > "$I/repo/.lead/idle-ignore"; check "a lead in a worker's worktree still hears that worker" "^! HUNG (59|60|61)m stuck" "$(rm "$I/repo/.lead/.listen_told.json"; AT=stuck own 99 0)"
check "and is guarded there" "^exit 2$" "$(AT=stuck guard S1 Stop)"; row stuck W1 60 tool_use; check "the worker itself is not its own worker" "^workers: 0" "$(cd "$I/stuck" && CLAUDE_CODE_SESSION_ID=W1 CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/idle.py")"
}

guarded() { crew; tree ov1; G="$here/../plugin/hooks/lead_guard.py"; [[ -e "$G" ]] || G="$here/../../hooks/lead_guard.py"
# the crew's guard: no checkout of another is dropped, nothing is sent out whole; it reads the command, it never runs it
git init -q "$T/elsewhere"; gcmd=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["hooks"]["PreToolUse"][0]["hooks"][0]["command"])' "$(dirname "$G")/hooks.json")
asked() { python3 -c 'import json,sys; print(json.dumps({"cwd":sys.argv[1],"tool_input":{"command":sys.argv[2]}}))' "$I/repo" "$1" | env -u LEAD_DIR CLAUDE_PLUGIN_ROOT="$(cd "$(dirname "$G")/.." && pwd)" sh -c "$gcmd" 2>&1; echo "exit $?"; }
echo S1 > "$I/repo/.lead/.listen_owner"
for c in "git worktree remove --force $I/ov1" "cd $I/ov1 && git worktree remove -f ." "git remote add x https://x.y/z" "git push --all origin" "A=1 git -C $I/ov1 push --mirror" "git push https://x.y/z main"; do check "refused while a crew runs: $c" "^exit 2$" "$(asked "$c")"; done
for c in "git worktree remove $I/ov1" "cd $T/elsewhere && git remote add origin ../y" "git push -u origin feature/a" "echo 'git push --all'" "git commit -m 'remote: git push --all'" "git push 'unclosed" "ls"; do check "let through: $c" "^exit 0$" "$(asked "$c")"; done
for c in $'# send it\ngit push --all origin' $'git push \\\n --all origin' $'cat > n <<EOF\nx\nEOF\ngit push --all'; do check "refused behind a comment, a line break, a text: ${c//$'\n'/ / }" "^exit 2$" "$(asked "$c")"; done
for c in 'cd "$T" && git init -q . && git remote add origin https://x.y/z' 'git -C "$T/r" remote add origin ../y' $'cat > notes.md <<\'EOF\'\ngit push --all origin\nEOF'; do check "let through, a place nobody knows or a text: ${c//$'\n'/ / }" "^exit 0$" "$(asked "$c")"; done
agent() { python3 -c 'import json,sys; print(json.dumps({"cwd":sys.argv[1],"tool_name":"Agent","tool_input":json.loads(sys.argv[2])}))' "$I/repo" "$1" | env -u LEAD_DIR python3 "$(dirname "$G")/crew_guard.py" 2>/dev/null; echo "exit $?"; }
check "an agent without a model is refused" "^exit 2$" "$(agent '{"prompt":"x"}')"; for a in '{"prompt":"x","model":"opus"}' '{"prompt":"x","subagent_type":"fork"}' '{"prompt":"x","subagent_type":"Explore"}'; do check "let through: $a" "^exit 0$" "$(agent "$a")"; done
touch -t 202601010000 "$I/repo/.lead/.listen_owner"; check "a lead gone without off refuses nothing" "^exit 0$" "$(asked "git push --all origin")"; own 99 0 >/dev/null; check "one that listens again does" "^exit 2$" "$(asked "git push --all origin")"
rm "$I/repo/.lead/.listen_owner"; check "without a crew everything passes" "^exit 0$" "$(asked "git push --all origin")"
}

# 1 January 2027, seen live: three workers that were subagents of the lead, and the listener saw none
subs() { crew; A=agent-0a1b2c; tree $A; D="$I/cfg/projects/-lead/S1/subagents"; mkdir -p "$D"; row_() { python3 -c 'import json,sys,time; s=time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(time.time()-60*int(sys.argv[1]))); print(json.dumps({"type":"assistant","timestamp":s,"message":{"stop_reason":sys.argv[2]}}, separators=(",", ":")))' "$1" "$2" > "$D/$A.jsonl"; }
row_ 50 tool_use; check "a subagent in its own worktree is seen when it hangs" "^! HUNG (49|50|51)m $A" "$(listen_ 16 0)"
row_ 30 end_turn; check "and when it ended and the lead was not told" "^! SILENT (29|30|31)m $A" "$(listen_ 16 0)"
echo '{"finished":true}' > "$D/$A.meta.json"; rm "$I/repo/.lead/.listen_told.json"; nocheck "not once the app has reported it" "$A" "$(listen_ 16 0)"
(cd "$I/$A" && env -u LEAD_DIR -u LEAD_BOX bash "$B" next G HEM "DONE hem" >/dev/null); check "next notes the worker's worktree" "^HEM$" "$(cat "$I/repo/.lead/inbox/.name_$A")"; [[ -e "$I/repo/.lead/inbox/.name_repo" ]] && bad "next makes the main checkout a worker" || ok "next leaves the main checkout alone"
}

gate() { crew; Y="$S/gate.py"; cd "$I/repo" || return; local was; was=$(git rev-parse HEAD)
pick() { git switch -q -c "$1" "$was"; echo "$3" > "$2"; git add -- "$2"; ci repo; git switch -q -; }
pick ga a.txt one; pick gb b.txt two; pick gc a.txt three; g_() { env -u LEAD_DIR python3 "$Y" "$@" 2>&1; echo "exit $?"; }
out=$(g_ --check "test -e a.txt && echo ran >> $T/ran" ga); check "a good branch is green, by its commit" "^GREEN, .*ga@$(git rev-parse --short=9 ga)" "$out"; check "with exit 0" "^exit 0$" "$out"
check "the same files are not checked twice" "same files and check" "$(g_ --check "test -e a.txt && echo ran >> $T/ran" ga)"; check "one run" "^1$" "$(wc -l < "$T/ran" | tr -d ' ')"
check "green alone, red together" "^RED exit 1" "$(g_ --check "! test -e a.txt || ! test -e b.txt" ga gb)"; check "a clash is named" "^CONFLICT at gc: a.txt" "$(g_ --check true ga gc)"
check "a branch nobody has" "^gate: no such commit: nix" "$(g_ --check true nix)"; out="$(git rev-parse HEAD) $(git worktree list | grep -c gate-)"; check "no branch moved, no worktree left" "^$was 0$" "$out"
# a green that is none
check "a pipe hides no failure" "^RED exit 1" "$(g_ --check "false | tail -5" ga)"; check "no case at all is seen" "^Ran 0 tests" "$(g_ --check "echo Ran 0 tests" ga)"
for c in "cd $PWD && test ! -e a.txt" "cd '$(pwd -P)' && true" "git -C $I/busy status"; do check "another checkout is not the merged files: $c" "^gate: not checked: .*exit 2" "$(g_ --check "$c" ga | tr '\n' ' ')"; done
mkdir -p "$I/repo/.venv"; echo 'exit 0' > "$I/repo/.venv/c.sh"; check "a tool that only lies there is used" "^GREEN" "$(g_ --check "sh $PWD/.venv/c.sh" ga)"
echo 'exit 1' > "$I/repo/.venv/c.sh"; check "a changed script outside is asked again" "^RED" "$(g_ --check "sh $PWD/.venv/c.sh" ga)"
V=1 g_ --check 'test "$V" = 1' ga >/dev/null; check "another environment too" "^RED" "$(V=2 g_ --check 'test "$V" = 1' ga)"
g_ --check "test -e '$T/tool'" ga >/dev/null; touch "$T/tool"; check "a red is tried again" "^GREEN" "$(g_ --check "test -e '$T/tool'" ga)"
pick gs t.sh 'exit 1'; git sparse-checkout set --no-cone none; check "a sparse checkout hides no test" "^RED" "$(g_ --check '[ ! -e t.sh ] || sh t.sh' gs)"; git sparse-checkout disable
git init -q "$T/sub"; git -C "$T/sub" -c user.name=t -c user.email=t@t commit -q --allow-empty -m s; git switch -q -c gm "$was"; git -c protocol.file.allow=always submodule --quiet add "$T/sub" mod; ci repo; git switch -q -
check "an empty submodule is named" "^GREEN but EMPTY submodules, not checked: mod" "$(g_ --check true gm)"
# the repository's own settings and hooks
nohook() { git -c core.hooksPath=/dev/null -c user.name=t -c user.email=t@t "$@"; }
printf '#!/bin/sh\necho fired >> "%s"\nexit 1\n' "$T/fired" | tee .git/hooks/post-checkout .git/hooks/prepare-commit-msg > .git/hooks/post-merge; chmod +x .git/hooks/*; git config merge.ff only; git config merge.verifySignatures true
nohook commit -q --allow-empty -m ahead; rm -f "$T/fired"
check "merge.ff=only, signatures and hooks are no conflict" "^GREEN" "$(g_ --check 'echo hooks' ga)"; [[ -e "$T/fired" ]] && bad "no hook fires" || ok "no hook fires"; rm .git/hooks/{post-checkout,post-merge,prepare-commit-msg}; git config --unset merge.ff; git config --unset merge.verifySignatures
pick gx "a ü.txt" 1; pick gy "a ü.txt" 2; check "a clash in a name with a space" "^CONFLICT at gy: a ü.txt \(" "$(g_ --check true gx gy)"
# nothing stays behind
left() { echo "$(git worktree list | grep -c gate-) $(pgrep -f "^sleep 7$1" | wc -l | tr -d ' ')"; }; up() { for _ in $(seq 100); do pgrep -f "^sleep 7$1" >/dev/null && break; sleep 0.1; done; }
g_ --check "sleep 7$$1 & true" ga >/dev/null; check "what the check left running ends" "^0 0$" "$(left "$$1")"
check "a check that hangs is red" "^RED no end after 0.01 minutes" "$(g_ --minutes 0.01 --check "sleep 7$$2" ga)"; check "and ends" "^0 0$" "$(left "$$2")"
env -u LEAD_DIR python3 "$Y" --check "sleep 7$$3" ga >/dev/null 2>&1 & up "$$3"; kill -TERM $!; wait $! 2>/dev/null; check "a stopped gate takes tree and check along" "^0 0$" "$(left "$$3")"
env -u LEAD_DIR python3 "$Y" --check "sleep 7$$4" ga >/dev/null 2>&1 & up "$$4"; kill -KILL $!; wait $! 2>/dev/null; pkill -f "^sleep 7$$4"; g_ --check true ga >/dev/null; check "the next one clears a killed one's tree" "^0 0$" "$(left "$$4")"
g_ --check "pwd > '$T/where'; mkdir d; touch d/f; chmod 555 d" ga >/dev/null; where=$(cat "$T/where")
if [[ "$where" == */gate-*/tree && ! -e "$where" ]]; then ok "a read-only folder goes too"; else bad "a read-only folder goes too"; fi
check "a slow check is said once" "slow check: run the next gate in the background" "$(GATE_SLOW=0.2 g_ --check "sleep 0.3" ga)"; nocheck "its second, known answer is not slow" "slow check" "$(GATE_SLOW=0.2 g_ --check "sleep 0.3" ga)"
for i in 1 2; do g_ --check "echo twice >> '$T/twice'; sleep 0.5" ga > "$T/two$i" & done; wait; check "two at once run it once" "^1$" "$(wc -l < "$T/twice" | tr -d ' ')"; check "both are green" "^2$" "$(cat "$T"/two? | grep -c '^GREEN')"
# the merge follows the gate: the page names the gated commit, and a base that moved
m=$(sed -n '/^## Merge/,/^## Clean/p' "$here/references/review-merge.md"); check "what is merged is the gated commit" "merge --no-ff <gated sha>" "$m"; check "a pull that brought something: gate again" "pull --ff-only.*gate again" "$m"
cd "$here"
}

drift() {
# drift: a file outside the brief, a file two branches change
D="$T/repo"; mkdir -p "$D"; g() { git -C "$D" -c user.name=t -c user.email=t@t "$@" >/dev/null 2>&1; }
g init -b main; echo x > "$D/a.py"; g add a.py; g commit -m a; base=$(git -C "$D" rev-parse HEAD)
for b in one two; do g switch -c $b "$base"; echo $b > "$D/a.py"; echo $b > "$D/$b.py"; g add a.py $b.py; g commit -m $b; done
printf '{"tasks":[{"id":"A","branch":"one","base":"%s","paths":["a.py"]},{"id":"B","branch":"two","base":"%s","paths":["a.py","two.py"]}]}' "$base" "$base" > "$T/d.json"
out=$(cd "$D" && python3 "$S/drift.py" "$T/d.json" 2>&1); check "a file outside the brief is named" "one\.py" "$out"; check "a file two branches change is named" "a\.py" "$out"

one() { python3 "$S/drift.py" --repo "$D" --base "$base" "$@" 2>&1; }
g switch -c ren "$base"; g mv a.py b.py; g commit -m r; check "a file moved away counts at its old path" "OUTSIDE BRIEF ren: a\.py" "$(one --branch ren --paths b.py)"
g switch -c uml "$base"; mkdir -p "$D/net"; echo x > "$D/net/grün.py"; g add .; g commit -m u; check "a path with an umlaut is inside its folder" "^clean" "$(one --branch uml --paths net)"
g switch -c t0 "$base"; mkdir -p "$D/tests"; echo 1 > "$D/tests/test_a.py"; g add .; g commit -m t; tb=$(git -C "$D" rev-parse HEAD); nocheck "a new test is no changed check" "CHECK CHANGED" "$(one --branch t0 --paths tests)"
g branch nothing; out=$(python3 "$S/drift.py" --repo "$D" --base "$tb" --branch nothing --paths tests 2>&1; echo "exit $?"); check "a branch without a change is not done" "^EMPTY nothing: " "$out"; check "and does not pass" "^exit 1$" "$out"
g switch -c t1; echo 2 > "$D/tests/test_a.py"; g add .; g commit -m t; check "an old test that was edited is named" "^CHECK CHANGED t1: M tests/test_a\.py" "$(python3 "$S/drift.py" --repo "$D" --base "$tb" --branch t1 --paths tests 2>&1)"
g switch -c t2 "$tb"; mkdir -p "$D/src"; for f in tests/grün.json src/a.spec.ts src/AppTests.swift walk_gate.py; do echo 1 > "$D/$f"; done; g add .; g commit -m t; tb=$(git -C "$D" rev-parse HEAD); g switch -c t3; for f in tests/grün.json src/a.spec.ts src/AppTests.swift walk_gate.py; do echo 2 > "$D/$f"; done; g commit -am t
check "non-ASCII names, specs, Swift tests and gates are named too" "M src/AppTests\.swift, M src/a\.spec\.ts, M tests/grün\.json, M walk_gate\.py" "$(python3 "$S/drift.py" --repo "$D" --base "$tb" --branch t3 --paths . 2>&1)"
one --branch one >/dev/null; [[ $? == 2 ]] && ok "a brief without paths is no clean result" || bad "drift says clean without paths"
echo '{}' | python3 "$S/drift.py" >/dev/null 2>&1; [[ $? == 2 ]] && ok "empty input is an input error, not drift" || bad "empty input is not exit 2"
}

states() { crew; P="$here/../plugin/hooks"; [[ -e "$P/lead_guard.py" ]] || P="$here/../../hooks"; mkdir -p "$T/plug/skills"; ln -s "$here" "$T/plug/skills/lead"
# 1 January 2027, evening: the app's own list of what a worker waits for; 196 of 417 sessions set a wake-up, which the transcript reader took for idleness
says() { python3 -c 'import json,sys,time; s=time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(time.time()-60*int(sys.argv[1]))); print(json.dumps({"type":"assistant","message":{"stop_reason":sys.argv[2]},"timestamp":s}, separators=(",", ":")))' "$2" "$3" > "$I/cfg/projects/$(cd "$I/$1" && pwd -P | sed 's/[^A-Za-z0-9]/-/g')/W$1.jsonl"; }
event() { printf '{"session_id":"W%s","cwd":"%s","hook_event_name":"%s"%s}' "$1" "$I/$1" "$2" "${3:-}" | (cd / && env -u LEAD_DIR -u LEAD_BOX CLAUDE_CONFIG_DIR="$I/cfg" CLAUDE_PLUGIN_ROOT="$T/plug" python3 "$P/lead_guard.py" 2>&1); echo "exit $?"; }
quiet() { rm -f "$I/repo/.lead/.listen_told.json"; listen_ 16 0; }
for w in tim job off; do tree $w; row $w x 30 end_turn; rm "$I/cfg/projects/"*-$w/x.jsonl; says $w 30 end_turn; done
event tim Stop ',"session_crons":[]' >/dev/null; [[ -e "$I/repo/.lead/states" ]] && bad "a state is kept without a crew" || ok "without a crew nothing is kept"; own 99 0 >/dev/null
check "a worker's turn ends freely" "^exit 0$" "$(event tim Stop ',"background_tasks":[],"session_crons":[{"id":"c","schedule":"5 9 * * *"}]')"; event job Stop ',"background_tasks":[{"id":"b","type":"shell","status":"running"}],"session_crons":[]' >/dev/null; event off Stop ',"background_tasks":[],"session_crons":[]' >/dev/null
out=$(quiet); nocheck "one that set a wake-up is not silent" "SILENT.* tim" "$out"; nocheck "nor one whose job the app still lists" "SILENT.* job" "$out"; check "one that waits for nothing is" "^! SILENT (29|30|31)m off: its turn has ended" "$out"
says tim 50 end_turn; nocheck "a wake-up may be an hour away" "SILENT.* tim" "$(quiet)"; says job 50 end_turn; check "a job is asked for after 45 minutes" "^! SILENT (49|50|51)m job: its background job" "$(quiet)"
python3 -c 'import json,sys; p=sys.argv[1]; d=json.load(open(p)); d["at"]-=7200; json.dump(d, open(p, "w"))' "$I/repo/.lead/states/Wtim.json"; says tim 30 end_turn; check "a state older than the last step counts no more" "^! SILENT .*m tim" "$(quiet)"
# a card: the hook's word, or the app's list of sessions
tree crd; row crd x 3 tool_use; rm "$I/cfg/projects/"*-crd/x.jsonl; says crd 3 tool_use; nocheck "an open turn of three minutes is no card" "CARD" "$(quiet)"
check "a card stops nobody" "^exit 0$" "$(event crd Notification ',"notification_type":"permission_prompt","message":"Claude needs your permission to use Bash"')"; check "a permission card is told by name" "^! CARD [234]m crd: it asked .Claude needs your permission to use Bash" "$(quiet)"; nocheck "and once" "CARD" "$(listen_ 16 0)"
python3 -c 'import json,sys; p=sys.argv[1]; d=json.load(open(p)); d["at"]-=170; json.dump(d, open(p, "w"))' "$I/repo/.lead/states/Wcrd.json"; says crd 2 tool_use; nocheck "one that went on since is at no card" "CARD" "$(quiet)"; says crd 3 tool_use
rm "$I/repo/.lead/states/Wcrd.json"; mkdir "$T/cl"; printf '#!/bin/sh\necho %s\n' "'[{\"sessionId\":\"Wcrd\",\"status\":\"waiting\",\"waitingFor\":\"permission prompt\"}]'" > "$T/cl/claude"; chmod +x "$T/cl/claude"; check "the app's list tells it too" "^! CARD [234]m crd: it waits at a card .permission prompt" "$(PATH="$T/cl:$PATH" quiet)"
# one that works and brings nothing
tree dr; row dr m 1 tool_use; nocheck "a worker that has just begun is not adrift" "ADRIFT" "$(quiet)"; seen_() { python3 -c 'import json,sys,time; json.dump({"at work " + sys.argv[2]: time.time() - 60 * int(sys.argv[3])}, open(sys.argv[1], "w"))' "$I/repo/.lead/.listen_told.json" "$(cd "$I/dr" && pwd -P)" "$1"; }
touch -t 202601010000 "$I/dr/.git"; nocheck "an old worktree counts from its last commit" "ADRIFT" "$(quiet)"
GIT_COMMITTER_DATE="2026-01-01T00:00:00" git -C "$I/dr" -c user.name=t -c user.email=t@t commit -q --allow-empty -m old; nocheck "one just woken after a long wait is not adrift" "ADRIFT" "$(quiet)"; seen_ 90; out=$(listen_ 16 0); check "an hour of work without commit or line is told" "^! ADRIFT [0-9]+m dr: " "$out"; nocheck "once an hour" "ADRIFT" "$(listen_ 16 0)"
put_ DR dr "half | next" >/dev/null; seen_ 90; nocheck "a box line is a sign of life" "ADRIFT" "$(listen_ 16 0)"
}

talk() { crew; P="$here/../plugin/hooks"; [[ -e "$P/mail.sh" ]] || P="$here/../../hooks"; mkdir -p "$T/plug/skills"; ln -s "$here" "$T/plug/skills/lead"
# of 5,922 lines one in four was read after 12 minutes: a hook hands them over at the next tool call
mail() { (cd "$1" && env -u LEAD_DIR -u LEAD_BOX CLAUDE_PLUGIN_ROOT="$T/plug" sh "$P/mail.sh" 2>&1 <<<"{\"session_id\":\"${SID:-W1}\"${2:-}}"); }
as() { (cd "$I/$2" && env -u LEAD_DIR -u LEAD_BOX CLAUDE_CODE_SESSION_ID="$1" bash "$B" put "$3" "$4" >/dev/null); }
to_() { (cd "$I/repo" && env -u LEAD_DIR -u LEAD_BOX bash "$B" to "$@"); }
nocheck "a worker without a box name gets nothing" "." "$(mail "$I/busy")"; put_ HEM busy "START" >/dev/null; nocheck "one without a line neither" "." "$(mail "$I/busy")"
to_ HEM SLEEVE 'the "size" is now width'; mkdir "$I/busy/deep"; out=$(mail "$I/busy/deep"); check "a colleague's line comes at the next tool call, from a subfolder too" 'SLEEVE \| the "size" is now width' "$(python3 -c 'import json,sys; d=json.load(sys.stdin)["hookSpecificOutput"]; print(d["hookEventName"], d["additionalContext"])' <<<"$out")"
nocheck "once" "." "$(mail "$I/busy")"; nocheck "and the next put does not repeat it" "width" "$(put_ HEM busy "half")"; nocheck "nobody else gets it" "." "$(mail "$I/lazy")"; nocheck "nor the main checkout" "." "$(mail "$I/repo")"; nocheck "outside a repository it is silent" "." "$(mail "$T")"
to_ HEM LEAD "yes to X"; own 99 0 >/dev/null; G="$P/lead_guard.py"; stop() { printf '{"session_id":"W1","cwd":"%s","hook_event_name":"Stop"%s}' "$I/busy" "${1:-}" | (cd / && env -u LEAD_DIR -u LEAD_BOX CLAUDE_CONFIG_DIR="$I/cfg" CLAUDE_PLUGIN_ROOT="$T/plug" python3 "$G" 2>&1); echo "exit $?"; }
out=$(stop); check "a worker does not end its turn over an unread line" "LEAD \| yes to X" "$out"; check "it is held" "^exit 2$" "$out"; check "once" "^exit 0$" "$(stop)"
# seen live: a worker whose first word to the box was no put
tree eve; (cd "$I/eve" && env -u LEAD_DIR -u LEAD_BOX CLAUDE_CODE_SESSION_ID=W9 bash "$B" mine EVE); to_ EVE A "hi eve"; check "one who only asked for its lines is known" "hi eve" "$(SID=W9 mail "$I/eve")"; to_ EVE A "again"; nocheck "the hook does not forget whose it is" "." "$(SID=USER mail "$I/eve")"
# what a fresh reader found the same evening
as W1 busy HEM "on"; to_ HEM LEAD "yes to Y"; nocheck "a helper of the worker does not take its line" "." "$(mail "$I/busy" ',"agent_id":"sub1"')"; nocheck "nor a guest in its worktree" "." "$(SID=USER mail "$I/busy")"; check "the worker still gets it" "yes to Y" "$(mail "$I/busy")"
to_ HEM A "one"; mail "$I/busy" >/dev/null; to_ HEM A "two"; check "a line written in the second of the last reading comes too" "two" "$(mail "$I/busy")"
as S1 lazy SUB "on"; to_ SUB A "hello"; nocheck "the lead standing in its subagent's worktree takes nothing" "." "$(SID=S1 mail "$I/lazy")"; check "the subagent that works there gets it" "hello" "$(SID=S1 mail "$I/lazy" ',"agent_id":"a1"')"
for i in $(seq 40); do to_ HEM A "line$i"; done; out=$(mail "$I/busy"); check "forty lines come in two parts" "line30.*10 more" "$out"; check "none is lost" "line31.*line40" "$(mail "$I/busy")"
to_ HEM A "q"; out=$(printf '{"session_id":"USER","cwd":"%s","hook_event_name":"Stop"}' "$I/busy" | (cd / && env -u LEAD_DIR -u LEAD_BOX CLAUDE_CONFIG_DIR="$I/cfg" CLAUDE_PLUGIN_ROOT="$T/plug" python3 "$G" 2>&1); echo "exit $?"); check "a user's own session in that worktree ends freely" "^exit 0$" "$out"
to_ LEAD HEM "which size?"; own off; t0=$SECONDS; check "a question to the lead wakes it" "^HEM: .*to you: which size\?" "$(BATCH=9 listen_ 99 0.2)"; [[ $((SECONDS - t0)) -lt 6 ]] && ok "at once" || bad "a question waited"
git init -q --bare "$T/b.git"; git -C "$I/repo" push -q "$T/b.git" HEAD:main; git -C "$T/b.git" worktree add -q "$T/bw" main; (cd "$T/bw" && env -u LEAD_DIR -u LEAD_BOX bash "$B" put BW on; cd "$T"; LEAD_BOX="$T/.lead/inbox" bash "$B" to BW A "bare") >/dev/null; check "a bare repository's worktree gets its mail" "bare" "$(mail "$T/bw")"
# what the second reader found
tree nu; as OLD lazy HAIR "FREE"; as NEW nu HAIR "START"; to_ HAIR LEAD "use y"; nocheck "the worker before gets no line of the fresh one" "." "$(SID=OLD mail "$I/lazy")"; check "the fresh worker of that name does" "use y" "$(SID=NEW mail "$I/nu")"
(cd "$I/lazy" && env -u LEAD_DIR -u LEAD_BOX CLAUDE_CODE_SESSION_ID=LOOK bash "$B" mine HAIR); to_ HAIR X "only for HAIR"; nocheck "one who looked at its lines does not become it" "." "$(SID=LOOK mail "$I/lazy")"; for i in 1 2 3 4; do SID=NEW mail "$I/nu" > "$T/par$i" & done; wait; check "four tool calls at once: handed over once" "^1$" "$(cat "$T"/par? | grep -c 'only for HAIR')"
mkdir "$T/modules"; git -C "$I/repo" worktree add -q -b mods "$T/modules/w"; (cd "$T/modules/w" && env -u LEAD_DIR -u LEAD_BOX CLAUDE_CODE_SESSION_ID=W1 bash "$B" put MODS on >/dev/null); to_ MODS A "hi"; check "a folder called modules is no submodule" "hi" "$(mail "$T/modules/w")"
git clone -q "$I/repo" "$T/modules/r"; git -C "$T/modules/r" worktree add -q -b mw "$T/modules/r2"; (cd "$T/modules/r2" && env -u LEAD_DIR -u LEAD_BOX CLAUDE_CODE_SESSION_ID=W1 bash "$B" put MR on >/dev/null); (cd "$T/modules/r" && env -u LEAD_DIR -u LEAD_BOX bash "$B" to MR A "ho"); check "nor a repository that lies in one" "ho" "$(mail "$T/modules/r2")"
(cd "$I/nu" && env -u LEAD_DIR -u LEAD_BOX BOX_POLL=1 bash "$B" wait HAIR 1 > "$T/waited") & sleep 0.4; to_ HAIR LEAD "yes, blue"; SID=NEW mail "$I/nu" >/dev/null; wait $!; check "a wait whose answer the hook handed over says so" "already handed.*yes, blue" "$(tr '\n' ' ' < "$T/waited")"
touch -t 202601010000 "$I/repo/.lead/inbox/.name_nu"; (cd "$I/nu" && env -u LEAD_DIR -u LEAD_BOX bash "$B" to LEAD HAIR "half"); [[ -n "$(find "$I/repo/.lead/inbox/.name_nu" -mmin -1)" ]] && ok "a line to the lead is a sign of life" || bad "a line to the lead left the worker mute"
python3 -c 'import json,sys; d=json.load(open(sys.argv[1]))["hooks"]; sys.exit(not ("mail.sh" in str(d["PostToolUse"]) and d["Notification"][0]["matcher"] == "permission_prompt"))' "$P/hooks.json" && ok "both hooks are registered" || bad "a hook is missing in hooks.json"
}

goal() { crew; P="$here/../plugin/hooks"; [[ -e "$P/lead_guard.py" ]] || P="$here/../../hooks"; mkdir -p "$T/plug/skills"; ln -s "$here" "$T/plug/skills/lead"; H="$I/repo/.lead/START-HERE.md"
end_() { printf '{"session_id":"S1","cwd":"%s","hook_event_name":"Stop"%s}' "$I/repo" "${1:-}" | (cd / && env -u LEAD_DIR CLAUDE_CONFIG_DIR="$I/cfg" CLAUDE_PLUGIN_ROOT="$T/plug" python3 "$P/lead_guard.py" 2>&1); echo "exit $?"; }
printf 'busy\nlazy\nclosed\n' > "$I/repo/.lead/idle-ignore"; printf '# State\n\n## Goals\n- [ ] login works | make test\n- [x] docs | read\n- [!] logo | the user picks\n' > "$H"
check "the deadline names the open goal" "Open: login works \| make test: which has nobody on it" "$(own 99 0)"; out=$(own off); check "off is refused while a goal is open" "^listen: not off: 1 goal.s. still open.*login works" "$out"; nocheck "a goal proven or waiting is not open" "docs|logo" "$out"
out=$(end_); check "a lead without workers does not end over an open goal" "^Nobody works and 1 goal" "$out"; check "it is held" "^exit 2$" "$out"; check "once for these goals: the user may speak of something else" "^exit 0$" "$(end_)"; own 99 0 >/dev/null; check "again after more work" "^exit 2$" "$(end_)"; own 99 0 >/dev/null; check "its own running job is work" "^exit 0$" "$(end_ ',"background_tasks":[{"id":"b","type":"shell","command":"make"}]')"
printf '\n## Off, and why\n- [ ] old idea\n```\n- [ ] example\n```\n' >> "$H"; sed -i.b 's/- \[ \] login/- [-] login/' "$H"; check "a goal the user stopped, a box under another heading: it ends" "^exit 0$" "$(end_)"
sed -i.b 's/- \[-\] login/1. [ ] login/' "$H"; check "a numbered goal counts" "not off: 1 goal" "$(own off)"; sed -i.b 's/1. \[ \] login/- [x] login/' "$H"; check "all proven: it ends" "^exit 0$" "$(end_)"; nocheck "and off is taken" "not off" "$(own off)"; [[ -e "$I/repo/.lead/.listen_owner" ]] && bad "off left the owner" || ok "nobody leads any more"
rm "$H"; R="$(cd "$I/repo" && pwd)"; (cd "$I/repo" && env -u LEAD_DIR bash "$S/preflight.sh" --page >/dev/null); out=$(cat "$I/repo/.lead/PREFACE.md"); check "the preface is written with this machine's paths" "^Repo: $R\. Read CLAUDE" "$out"; check "the box too" "$S/box.sh put <NAME> .START" "$out"; check "no remote is said" "^This repository has no remote" "$out"; nocheck "no path is left open" "path>|<repo>" "$out"
pre_() { (cd "$1" && env -u LEAD_DIR ${3:+LEAD_DIR="$3"} bash "$2/preflight.sh" --page 2>&1); }; rm "$I/repo/.lead/PREFACE.md"; mkdir -p "$T/my plugins"; cp -R "$here" "$T/my plugins/v1"; pre_ "$I/repo" "$T/my plugins/v1/scripts" >/dev/null
out=$(cat "$I/repo/.lead/PREFACE.md"); check "a folder with a space is written so that a shell takes it" 'my\\ plugins/v1/scripts/box.sh put' "$out"; printf 'our own rule: /work/game/scripts/order.py --all\n' >> "$I/repo/.lead/PREFACE.md"; pre_ "$I/repo" "$S" >/dev/null; out=$(cat "$I/repo/.lead/PREFACE.md")
check "after an update the paths are the new ones" "[\`]$S/box.sh put" "$out"; nocheck "no piece of the old one is left" "plugins/v1" "$out"; check "what the lead added stays" "^our own rule: /work/game/scripts/order.py --all" "$out"
git init -q --bare "$T/o.git"; git -C "$I/repo" push -q "$T/o.git" HEAD:main; git clone -q --bare "$T/o.git" "$T/b/repo.git"; git -C "$T/b/repo.git" worktree add -q "$T/b/main" main; out=$(pre_ "$T/b/main" "$S"); nocheck "a bare repository gives no fatal line" "fatal" "$(grep -A99 written <<<"$out" | head -3)"; out=$(cat "$T/b/.lead/PREFACE.md"); check "its worktree is the repo" "^Repo: .*/b/main\. Read" "$out"; nocheck "its remote is seen" "no remote" "$out"
pre_ "$I/repo" "$S" "$T/state" >/dev/null; out=$(cat "$T/state/PREFACE.md"); check "another state folder stands in every command" "LEAD_DIR=$T/state $S/box.sh put" "$out"; check "and in the page's path" "[\`]$T/state/pages/" "$out"
printf "# State\n## The user's goals\n### Website\n- [ ] new page | live\n## Off\n- [ ] old\n" > "$H"; out=$(own off); check "a goal under a sub-heading counts" "not off: 1 goal.*new page" "$out"; rm "$H"
nocheck "an empty page has no open goal" "not off" "$(own off)"
}

loads() {
# what a lead loads stays small. The publisher adds about 40 bytes, so the limits are checked with that room.
size() { local b; b=$(wc -c < "$here/$1" | tr -d ' '); [[ $b -le $2 ]] && ok "$1 is $b of $2 bytes" || bad "$1 is $b bytes, over $2: shorten it"; }
size SKILL.md 7000; for f in "$here"/references/*.md; do size "references/$(basename "$f")" 5500; done
all=$(cat "$here/SKILL.md" "$here"/references/*.md | wc -c | tr -d ' '); [[ $all -le 43500 ]] && ok "all rule files together are $all of 43500 bytes" || bad "all rule files are $all bytes, over 43500"
gone=; for f in $(grep -ohE '`(references/|scripts/)?[a-z_-]+\.(md|py|sh)[ `]' "$here/SKILL.md" "$here"/references/*.md | tr -d '` ' | sort -u); do b=$(basename "$f")
  [[ -e "$here/references/$b" || -e "$here/scripts/$b" || "$b" == learnings.md ]] || gone+=" $f"; done
[[ -z "$gone" ]] && ok "every page and script that is named is there" || bad "named but gone:$gone"
}

order() { local out; out=$(bash "$here/evals/test_order.sh" 2>&1); local rc=$?; grep -A4 '^FAIL' <<<"$out"; [[ $rc == 0 ]] && ok "test_order.sh: $(grep -E '^[0-9]+ checks' <<<"$out")" || bad "test_order.sh: $(tail -1 <<<"$out")"; }

for p in lines locks lists still listens wakes silent hangs outage overlap merged hook guarded states talk goal subs gate drift loads order; do part $p; done
finish "all script tests passed"
