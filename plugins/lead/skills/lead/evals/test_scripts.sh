#!/usr/bin/env bash
# Script tests for the lead skill: builds a scratch repo with two worker branches, a fake desktop-app session index
# and transcript, then checks that one `lead.py tick` call flags what a checkpoint must catch. Run before publishing.
#   bash evals/test_scripts.sh      exit 0 = all passed
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"; S="$here/scripts"
T="$(mktemp -d)"; trap 'kill $sleeper 2>/dev/null; wait $sleeper 2>/dev/null; rm -rf "$T"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
check() { if grep -qE -- "$2" <<<"$3"; then ok "$1"; else bad "$1"; echo "$3" | sed 's/^/     /'; fi; }
nocheck() { if grep -qE -- "$2" <<<"$3"; then bad "$1"; echo "$3" | sed 's/^/     /'; else ok "$1"; fi; }
g() { git -c user.name=t -c user.email=t@t "$@" >/dev/null 2>&1; }

git init -q --bare "$T/origin.git"; git clone -q "$T/origin.git" "$T/main" 2>/dev/null
cd "$T/main" && echo hi > README.md && g add . && g commit -m init && g push origin HEAD:main
base=$(git rev-parse HEAD)
g worktree add -b feature/a "$T/wt-a" "$base"; g worktree add -b feature/b "$T/wt-b" "$base"
cd "$T/wt-a" && mkdir -p src/a && seq 1 30 > src/a/x.py && g add . && g commit -m "a: start" && g push -u origin feature/a
echo wip > src/a/wip.py && touch -t "$(date -v-2H +%Y%m%d%H%M 2>/dev/null || date -d '-2 hours' +%Y%m%d%H%M)" src/a/wip.py
old="$(date -v-2H '+%Y-%m-%dT%H:%M:%S' 2>/dev/null || date -d '-2 hours' '+%Y-%m-%dT%H:%M:%S')"
cd "$T/wt-b" && mkdir -p src/a && echo b > src/a/x.py && g add . && \
  GIT_COMMITTER_DATE="$old" GIT_AUTHOR_DATE="$old" git -c user.name=t -c user.email=t@t commit -qm "b: touch x" && g push -u origin feature/b
printf 'epoch 1\nepoch 2 psnr 30.1\n' > "$T/train.log"
sleep 4242 & sleeper=$!

# fake desktop-app index: A idle on a question, B working
export LEAD_SESSIONS_DIR="$T/sess" LEAD_PROJECTS_DIR="$T/proj"
mkdir -p "$T/sess/u/o" "$T/proj/$(echo "$T/wt-a" | sed 's/[^A-Za-z0-9]/-/g')"
cat > "$T/sess/u/o/local_aaa.json" <<EOF
{"sessionId":"local_aaa","cliSessionId":"c-a","cwd":"$T/wt-a","model":"claude-sonnet-5-5","effort":"medium","turnOpenAt":null,"lastActivityAt":$(( $(date +%s) * 1000 - 600000 )),"spawnedFrom":{"sessionId":"local_lead"}}
EOF
cat > "$T/sess/u/o/local_bbb.json" <<EOF
{"sessionId":"local_bbb","cliSessionId":"c-b","cwd":"$T/wt-b","model":"claude-opus-5-5","effort":"medium","turnOpenAt":1,"lastActivityAt":$(( $(date +%s) * 1000 ))}
EOF
echo '{"type":"assistant","message":{"content":[{"type":"text","text":"Built the probe. Variant B is 3 ms faster. Should I switch the default to B or keep C?"}]}}' \
  > "$T/proj/$(echo "$T/wt-a" | sed 's/[^A-Za-z0-9]/-/g')/c-a.jsonl"

L="python3 $S/lead.py --dir $T/main/.lead"
cd "$T/main"
out=$($L init --repo "$T/main" --lead "Lead [x1]" --budget 6 --cap 3); check "init writes state and a wake prompt" "wake prompt: lead wake" "$out"
check "init git-excludes .lead/" ".lead/" "$(cat .git/info/exclude)"
$L add A task=probe branch=feature/a base="$base" wt="$T/wt-a" session=local_aaa class=code paths=src/a "watch=log:$T/train.log;proc:sleep 4242" status=running >/dev/null
$L add B task=net branch=feature/b base="$base" wt="$T/wt-b" session=local_bbb class=multi paths=src/b "watch=proc:no-such-job-xyz" eta=00:00 status=running >/dev/null
check "add fills model from class" "model=claude-sonnet-5-5 effort=medium" "$($L show)"
out=$($L tick); rc=$?
check "tick exit 1 when flagged" "^tick .* 2 active" "$out"; [[ $rc == 1 ]] && ok "tick exit code 1" || bad "tick exit code $rc"
check "QUESTION flag from the idle session's last message" "QUESTION .*keep C\?" "$out"
check "DIRTY flag on uncommitted work older than 1 h" "DIRTY >1h" "$out"
check "log tail and live job" 'log [0-9]+m "epoch 2 psnr 30.1" \| job alive' "$out"
check "JOB DEAD for a missing process" "JOB DEAD" "$out"
check "SILENT is not raised while the session works" "\(no commit, but alive\)" "$out"
check "DRIFT outside the brief's paths" "DRIFT 1 files outside brief: src/a/x.py" "$out"
check "OVERLAP between running branches" "OVERLAP A,B on src/a/x.py" "$out"
check "ETA passed" "ETA 00:00 passed" "$out"
check "machine line" "machine local: cores [0-9]+ load" "$out"
check "capacity line with backlog empty stays quiet" "tick" "$out"
nocheck "no PENDING without a queue" "PENDING STARTS" "$out"

cd "$T/wt-a" && seq 1 200 >> src/a/x.py && g commit -am "a: grow" && g push && cd "$T/main"
out=$($L tick); check "BIG flag after +100 lines since last tick" "BIG \+200 lines: read the hunks of src/a/x.py" "$out"

$L queue C "notification turn" >/dev/null; $L backlog "C2: follow-up from A" >/dev/null
out=$($L tick); check "PENDING STARTS listed" "PENDING STARTS C\(notification turn\)" "$out"
check "CAPACITY with backlog" "CAPACITY 2/3 running" "$out"
$L started C session=local_ccc >/dev/null; out=$($L tick)
nocheck "started clears the queue" "PENDING STARTS" "$out"

# the tracker (references/tracker.md): a running task with a tracker id and no comment for 2 h is flagged; `tracked` clears it
$L set A tracker=1201 since=$(( $(date +%s) - 3 * 3600 )) >/dev/null
out=$($L tick); check "TRACKER flag after 2 h without a comment" "TRACKER 1[0-9]{2}m without a comment on 1201: comment now, then .lead.py tracked A." "$out"
nocheck "no TRACKER on a row without a tracker id" "TRACKER .* on .*B" "$out"
check "tracked records the comment" "tracked A at [0-9]{2}:[0-9]{2} \(1201\)" "$($L tracked A result 3.1 dB)"
out=$($L tick); nocheck "tracked clears the TRACKER flag" "TRACKER" "$out"
check "show carries the tracker id" "A: .*tracker=1201" "$($L show)"
$L set A status=merged >/dev/null; $L set B status=merged >/dev/null; $L set C status=merged >/dev/null
$L done backlog 1 >/dev/null
out=$($L tick); check "ARCHIVE flag for merged rows with a live session" "ARCHIVE A\(local_aaa\), B\(local_bbb\):" "$out"
check "a merged row whose session is gone closes itself" "C: .*archived=1" "$($L show)"
for x in A B; do $L set $x archived=1 >/dev/null; done
out=$($L tick); nocheck "archived rows stay quiet" "ARCHIVE" "$out"
check "quiet tick ends the turn" "nothing to act on: end the turn" "$out"

res=$($L resume); n=$(printf '%s' "$res" | wc -c | tr -d ' ')
[[ $n -lt 1500 ]] && ok "resume is small ($n B)" || bad "resume is $n B"
check "budget counted on start" "budget=6/6" "$res"
check "pick moves up one class per failed round" "claude-opus-5-5 medium" "$($L pick code 1)"
$L budget ack >/dev/null; out=$($L tick)
nocheck "budget ack silences BUDGET" "! BUDGET" "$out"; check "acknowledged budget line" "budget [0-9]+% .*acknowledged at" "$out"
$L loop "60-s take <= 2 h" until=23:59 measure="take wall h" >/dev/null; $L set B status=running >/dev/null
out=$($L tick); check "loop shown with its end" "loop until [0-9-]+T23:59:00: 60-s take <= 2 h" "$out"
check "CRITIC flag in a loop without a critic" "CRITIC none" "$out"
$L add K task=critic session=local_bbb status=running critic=1 >/dev/null
out=$($L tick); nocheck "a running critic stays quiet" "! CRITIC" "$out"
$L loop "past goal" until=2000-01-01T00:00:00 >/dev/null; out=$($L tick); check "LOOP END past its time" "LOOP END 2000-01-01" "$out"
h=$(date -v-1H +%H:%M 2>/dev/null || date -d "-1 hour" +%H:%M); $L loop "overnight" until=$h >/dev/null
out=$($L tick); nocheck "an HH:MM end before now means tomorrow" "LOOP END" "$out"
$L loop off >/dev/null; $L set K status=dropped >/dev/null; $L set B status=merged archived=1 >/dev/null
out=$(bash "$S/checkpoint.sh" --repo "$T/main" "feature/a@$base=$T/wt-a"); check "checkpoint.sh spec mode" "A|feature/a .*top src/a/x.py" "$out"
w=$(printf '{"tasks":[{"id":"A","paths":["a"],"class":"read"},{"id":"B","paths":["b"],"class":"design"}]}' | python3 "$S/waves.py")
check "waves.py prints model and effort per task" "A .*model claude-haiku-5-5/low" "$w"
check "waves.py verdict" "Verdict: parallel" "$w"
[[ $fail == 0 ]] && echo "all script tests passed"; exit $fail
