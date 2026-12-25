#!/usr/bin/env bash
# Script tests for the lead skill: builds a scratch repo with worker branches, a fake desktop-app session index and
# transcripts, then checks that `lead.py` flags what a checkpoint must catch and refuses what it must refuse.
# Scenario numbers (evals/scenarios.md) are named where a check scripts a scenario's tick-level half.
#   bash evals/test_scripts.sh      exit 0 = all passed
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"; S="$here/scripts"
T="$(mktemp -d)"; jobs_=()
trap 'for p in "${jobs_[@]}"; do kill "$p" 2>/dev/null; done; wait 2>/dev/null; rm -rf "$T"' EXIT
fail=0; n=0; ok() { n=$((n+1)); echo "ok   $1"; }; bad() { n=$((n+1)); echo "FAIL $1"; fail=1; }
check() { if grep -qE -- "$2" <<<"$3"; then ok "$1"; else bad "$1"; echo "$3" | sed 's/^/     /'; fi; }
nocheck() { if grep -qE -- "$2" <<<"$3"; then bad "$1"; echo "$3" | sed 's/^/     /'; else ok "$1"; fi; }
g() { git -c user.name=t -c user.email=t@t "$@" >/dev/null 2>&1; }
ago() { date -v-"$1" "$2" 2>/dev/null || date -d "-${1%H} hours" "$2"; }
munge() { echo "$1" | sed 's/[^A-Za-z0-9]/-/g'; }
unset CLAUDE_CODE_SESSION_ID     # the calling session must not become the scratch lead
export SCREENDIR="$T/screens"; mkdir -m 700 "$SCREENDIR"   # another run's screen sessions must not count as this run's jobs
export CLAUDE_CONFIG_DIR="$T/claude"   # the machine's own skills must not show in the skill map checks
export DISK_FLOOR_GB=0           # the test machine's own disk must not raise flags; the DISK checks set their own floor

git init -q --bare "$T/origin.git"; git clone -q "$T/origin.git" "$T/main" 2>/dev/null
cd "$T/main" && echo hi > README.md && g add . && g commit -m init && g push origin HEAD:main
base=$(git rev-parse HEAD)
g worktree add -b feature/a "$T/wt-a" "$base"; g worktree add -b feature/b "$T/wt-b" "$base"
cd "$T/wt-a" && mkdir -p src/a && seq 1 30 > src/a/x.py && echo v1 > src/a/old.py && g add . && g commit -m "a: start" && g push -u origin feature/a
echo v2 > src/a/old.py && touch -t "$(ago 2H +%Y%m%d%H%M)" src/a/old.py     # tracked, modified 2 h ago, not committed
old="$(ago 2H '+%Y-%m-%dT%H:%M:%S')"
cd "$T/wt-b" && mkdir -p src/a && echo b > src/a/x.py && g add . && \
  GIT_COMMITTER_DATE="$old" GIT_AUTHOR_DATE="$old" git -c user.name=t -c user.email=t@t commit -qm "b: touch x" && g push -u origin feature/b
printf 'epoch 1\nepoch 2 psnr 30.1\n' > "$T/train.log"
sleep 4242 & jobs_+=($!)

# fake desktop-app index: A idle on a question (spawned by this lead), B working
export LEAD_SESSIONS_DIR="$T/sess" LEAD_PROJECTS_DIR="$T/proj"
ms=$(( $(date +%s) * 1000 )); PA="$T/proj/$(munge "$T/wt-a")"
mkdir -p "$T/sess/u/o" "$PA"
sess() {  # id cwd working(0/1) quiet_min spawnedFrom cli
  local sp=""; [[ -n "$5" ]] && sp=",\"spawnedFrom\":{\"sessionId\":\"$5\"}"
  echo "{\"sessionId\":\"$1\",\"cliSessionId\":\"$6\",\"cwd\":\"$2\",\"model\":\"claude-sonnet-5-5\",\"effort\":\"medium\",\"turnOpenAt\":$([[ $3 == 1 ]] && echo 1 || echo null),\"lastActivityAt\":$(( ms - $4 * 60000 ))$sp}" > "$T/sess/u/o/$1.json"
}
sess local_aaa "$T/wt-a" 0 10 local_lead c-a
sess local_bbb "$T/wt-b" 1 0 "" c-b
sed -i.bak 's/claude-sonnet-5-5/claude-opus-5-5/' "$T/sess/u/o/local_bbb.json"
sed -i.bak 's/"effort":"medium"/"effort":"high"/' "$T/sess/u/o/local_aaa.json"
now_iso=$(date -u +%Y-%m-%dT%H:%M:%S.000Z)
q='{"type":"assistant","timestamp":"'$now_iso'","message":{"id":"m1","model":"claude-opus-5-5","usage":{"input_tokens":1000,"output_tokens":2000,"cache_read_input_tokens":1000000,"cache_creation_input_tokens":10000,"cache_creation":{"ephemeral_1h_input_tokens":10000,"ephemeral_5m_input_tokens":0}},"content":[{"type":"text","text":"Built the probe. Variant B is 3 ms faster. Should I switch the default to B or keep C?"}]}}'
printf '%s\n%s\n' "$q" "$q" > "$PA/c-a.jsonl"      # one message written twice: counted once

L="python3 $S/lead.py --dir $T/main/.lead"
cd "$T/main"
out=$($L init --repo "$T/main" --lead "Lead [x1]" --budget 100 --cap 3); check "init writes state and a wake prompt" "wake prompt: lead wake" "$out"
check "init says that the project has no skill map (scenario 67)" "^SKILLS no map: run .lead.py skills.$" "$out"
check "init git-excludes .lead/" ".lead/" "$(cat .git/info/exclude)"
$L lead local_lead >/dev/null
out=$($L add E task=x branch=feature/e then="none: test" status=running 2>&1); check "a running row without watch= is refused" "refused: a running row needs watch=" "$out"
check "the refused add leaves no row" "^$" "$($L show | grep '^E:')"
$L add A task=probe branch=feature/a base="$base" wt="$T/wt-a" session=local_aaa class=code paths=src/a "watch=log:$T/train.log;proc:sleep 4242" then="none: test" status=running >/dev/null
$L add B task=net branch=feature/b base="$base" wt="$T/wt-b" session=local_bbb class=multi paths=src/b "watch=proc:no-such-job-xyz" eta=2000-01-01T00:00 then="none: test" status=running >/dev/null
check "add fills model from class" "model=claude-sonnet-5-5 effort=medium" "$($L show)"
out=$($L tick); rc=$?
check "tick exit 1 when flagged" "^tick .* 2 active" "$out"; [[ $rc == 1 ]] && ok "tick exit code 1" || bad "tick exit code $rc"
check "QUESTION flag from the idle session's last message (scenario 26)" "QUESTION .*keep C\?" "$out"
check "DIRTY on a tracked file modified 2 h ago" "DIRTY 1[0-9]{2}m" "$out"
check "log tail and live job" 'log [0-9]+m "epoch 2 psnr 30.1" \| job alive' "$out"
check "JOB DEAD for a missing declared process" "JOB DEAD" "$out"
check "SILENT is not raised while the session works" "\(no commit, but alive\)" "$out"
check "DRIFT outside the brief's paths" "DRIFT 1 files outside brief: src/a/x.py" "$out"
check "OVERLAP between running branches (scenario 9)" "OVERLAP A,B on src/a/x.py" "$out"
check "ETA passed" "ETA 2000-01-01T00:00 passed" "$out"
check "machine line" "machine local: cores [0-9]+ load" "$out"
nocheck "no PENDING without a queue" "PENDING STARTS" "$out"
nocheck "no BIG under 100 weighted lines" "BIG" "$out"
check "MODEL flag on the effort too" "MODEL effort ledger medium vs session high" "$out"
check "flag log: a raised flag goes to events.log" "flag\+ A QUESTION" "$(cat .lead/events.log)"

# DIRTY counts from the OLDEST tracked change: a fresh file beside it must not hide it (critic 2026-12-09 #6)
echo fresh > "$T/wt-a/src/a/fresh.log"
out=$($L tick); check "DIRTY survives a fresh untracked file" "DIRTY 1[0-9]{2}m" "$out"

# BIG: cumulative unread weighted lines (critic #7); docs weigh 0, risk globs 2; first tick of a new row counts
cd "$T/wt-a" && g checkout src/a/old.py && rm -f src/a/fresh.log && seq 1 200 >> src/a/x.py && g commit -am "a: grow" && g push && cd "$T/main"
out=$($L tick); check "BIG after +200 lines (scenario 15)" "BIG 23[0-9] unread weighted lines since base \(top src/a/x.py" "$out"
nocheck "DIRTY gone once committed" "DIRTY" "$out"
out=$($L tick); nocheck "BIG does not repeat without growth" "BIG" "$out"
out=$($L review A spec=pass); check "review records the tip" "recorded reviewed=[0-9a-f]{9}" "$out"
check "review prints the stat since the base" "src/a/x.py +\| 2[0-9]{2}" "$out"
for i in 1 2; do (cd "$T/wt-a" && seq 1 99 >> src/a/x.py && g commit -am "a: +99" && g push); out=$($L tick); done
check "BIG on 2 x 99 lines since the review" "BIG 198 unread weighted lines since review" "$out"
(cd "$T/wt-a" && mkdir -p docs && seq 1 500 > docs/notes.md && g add . && g commit -m "a: docs" && g push)
$L review A >/dev/null; (cd "$T/wt-a" && seq 1 500 >> docs/notes.md && g commit -am "a: more docs" && g push)
out=$($L tick); nocheck "docs-only growth is not BIG" "BIG" "$out"; check "docs growth shown as info" "docs 500 unread" "$out"
(cd "$T/wt-a" && mkdir -p Shaders && seq 1 60 > Shaders/splat.usf && g add . && g commit -m "a: shader" && g push)
out=$($L tick); check "a risk path weighs 2 (60 shader lines -> BIG)" "BIG 120 unread weighted lines since review \(top Shaders/splat.usf 120" "$out"
g worktree add -b feature/d "$T/wt-d" "$base"; (cd "$T/wt-d" && seq 1 900 > big.cpp && g add . && g commit -m big && g push -u origin feature/d)
$L add D task=big branch=feature/d base="$base" wt="$T/wt-d" watch=none then="none: test" status=running >/dev/null
out=$($L tick); check "BIG on a row's first tick (900 lines landed before it)" "BIG 900 unread weighted lines since base \(top big.cpp" "$out"

# review gate (critic #1): gated / merged need a review of the current tip and gate=
$L set D status=reported >/dev/null
out=$($L set D status=gated gate="local check 0" 2>&1); check "gated refused without a review (scenario 39)" "refused: gated needs a review first" "$out"
$L review D >/dev/null
out=$($L set D status=merged 2>&1); check "merged refused without gate=" "refused: merged needs gate=" "$out"
(cd "$T/wt-d" && echo more >> big.cpp && g commit -am more && g push)
out=$($L tick); check "UNREVIEWED when the tip moves after the review (scenario 39)" "UNREVIEWED \+1 commits after the review" "$out"
out=$($L set D status=merged gate="ci green" 2>&1); check "merged refused when the tip is past the review" "refused: the branch tip [0-9a-f]{9} is not the reviewed" "$out"
$L review D >/dev/null; out=$($L set D status=merged gate="ci 12 green" merge=abc on=live 2>&1)
check "merged with a reviewed tip and a gate" "D: .*status=merged.*gate=ci 12 green" "$out"
out=$($L set B status=merged force="hotfix, read by the user" 2>&1); check "force= bypasses the gate" "B: .*status=merged" "$out"
check "force is logged" "force B status=merged without the review gate: hotfix" "$(cat .lead/events.log)"
$L set B then="none: test" status=running >/dev/null

# status values (critic #12)
out=$($L set A status="merged abc; idle" 2>&1); check "an unknown status is refused (scenario 41)" "refused: unknown status" "$out"
python3 - "$T/main/.lead/state.json" <<'EOF'
import json, sys; p = sys.argv[1]; s = json.load(open(p)); s["rows"]["OLD"] = {"status": "distributed 2026"}; json.dump(s, open(p, "w"))
EOF
out=$($L tick); check "STATUS flag for a row with free-text status" "STATUS unknown on OLD" "$out"
$L set OLD status=dropped >/dev/null

# live jobs (critic #2, scenario 22 / 30): a job under the worktree counts; without one an idle worker is IDLE + SILENT
g worktree add -b feature/l "$T/wt-l" "$base"
(cd "$T/wt-l" && echo l > l.py && g add . && GIT_COMMITTER_DATE="$old" GIT_AUTHOR_DATE="$old" git -c user.name=t -c user.email=t@t commit -qm l && g push -u origin feature/l)
sess local_lll "$T/wt-l" 0 50 local_lead c-l; mkdir -p "$T/proj/$(munge "$T/wt-l")"
echo '{"type":"assistant","message":{"content":[{"type":"text","text":"Training started in screen -dmS fit (ETA 3 h). Will report when done."}]}}' > "$T/proj/$(munge "$T/wt-l")/c-l.jsonl"
(cd "$T/wt-l" && exec sleep 4343) & lj=$!; jobs_+=($lj)
$L add LJ task=train branch=feature/l base="$base" wt="$T/wt-l" session=local_lll watch=none then="none: test" status=running >/dev/null
out=$($L tick --all); check "a process inside the worktree counts as the row's job (scenario 22)" "LJ train .*job alive \(found: sleep" "$out"
nocheck "no IDLE or SILENT while that job lives" "LJ train.*(IDLE|SILENT)" "$(echo "$out" | tr '\n' ' ' | sed 's/! /\n! /g' | grep 'LJ train')"
kill $lj; wait $lj 2>/dev/null
out=$($L tick); check "IDLE once the job is gone (scenario 30)" "IDLE \"Training started" "$out"
check "SILENT once the job is gone (scenario 15)" "SILENT 1[0-9]{2}m" "$out"
echo '{"type":"assistant","message":{"content":[{"type":"text","text":"Pushed the log. I am done; receiver stopped."}]}}' > "$T/proj/$(munge "$T/wt-l")/c-l.jsonl"
out=$($L tick); check "FINISHED when an idle worker says it is done (scenario 46)" "FINISHED \"Pushed the log" "$out"
nocheck "no IDLE beside FINISHED" "IDLE \"Pushed the log" "$out"
if command -v screen >/dev/null; then
  screen -dmS lj_fit sleep 4545; out=$($L tick --all)
  check "a screen named after the row counts as its job" "LJ train .*job alive \(found: screen lj_fit" "$out"
  screen -S lj_fit -X quit >/dev/null 2>&1
else ok "screen not installed: screen match skipped"; fi
check "flag log: a cleared flag goes to events.log" "flag- " "$(cat .lead/events.log)"
$L set LJ status=parked >/dev/null; $L set D archived=1 >/dev/null

$L queue C "notification turn" >/dev/null; $L backlog "C2: follow-up from A" >/dev/null
out=$($L tick); check "PENDING STARTS listed (scenarios 24, 59)" "PENDING STARTS C\(notification turn\)" "$out"
check "CAPACITY with backlog (scenario 17)" "CAPACITY 2/3 running" "$out"
out=$($L started C session=local_ccc 2>&1); check "started without watch= is refused" "refused: a running row needs watch=" "$out"
$L started C session=local_ccc watch=none then="none: test" >/dev/null; out=$($L tick)
nocheck "started clears the queue" "PENDING STARTS" "$out"

# the tracker (references/tracker.md): a running task with a tracker id and no comment for a day is flagged; `tracked` clears it
$L set A tracker=1201 since=$(( $(date +%s) - 26 * 3600 )) >/dev/null
out=$($L tick); check "TRACKER flag after a day without a comment (scenario 35)" "TRACKER 15[0-9]{2}m without a comment on 1201: comment now, then .lead.py tracked A." "$out"
nocheck "no TRACKER on a row without a tracker id" "TRACKER .* on .*B" "$out"
check "tracked records the comment" "tracked A at [0-9]{2}:[0-9]{2} \(1201\)" "$($L tracked A result 3.1 dB)"
out=$($L tick); nocheck "tracked clears the TRACKER flag" "TRACKER" "$out"
check "show carries the tracker id" "A: .*tracker=1201" "$($L show)"

# No auto-archive (operator 2026-12-11, scenarios 37 / 46): a merged worker's live session is NOT flagged (it stays open
# for the user); a session the user archived (or that is gone) gets one CLEANUP line; another lead's worker closes itself
sess local_uuu "$T/wt-a" 0 30 local_oldlead c-u
sess local_zzz "$T/wt-a" 0 30 local_lead c-z; sed -i.bak 's/"turnOpenAt"/"isArchived":true,"turnOpenAt"/' "$T/sess/u/o/local_zzz.json"
for x in U:local_uuu Z:local_zzz G:local_gone; do $L add "${x%%:*}" task=old session="${x#*:}" status=merged >/dev/null; done
$L review A >/dev/null; $L set A status=merged gate="ok" on=live >/dev/null; $L set B status=merged force=test >/dev/null; $L set C status=merged >/dev/null
$L done backlog 1 >/dev/null
out=$($L tick); nocheck "no ARCHIVE flag: a merged worker's live session stays open (scenario 37)" "ARCHIVE" "$out"
check "CLEANUP for a session the user archived or that is gone (scenario 37)" "CLEANUP .*Z" "$out"
nocheck "another lead's worker gets no CLEANUP" "CLEANUP .*U" "$out"
check "another lead's worker closes as unreachable" "closed 1 rows started by another lead.*U" "$out"
ev=$(cat .lead/events.log); check "auto-close logged: unreachable" "archived \(unreachable\): U" "$ev"
check "auto-close logged: archived" "archived \(archived\): Z" "$ev"; check "auto-close logged: gone" "archived \(gone\): (C )?G|archived \(gone\): C G" "$ev"
for x in A B; do $L set $x archived=1 >/dev/null; done
out=$($L tick); nocheck "closed rows stay quiet" "ARCHIVE|CLEANUP" "$out"
check "quiet tick ends the turn (scenario 23)" "nothing to act on: end the turn" "$out"

res=$($L resume); nb=$(printf '%s' "$res" | wc -c | tr -d ' ')
[[ $nb -le 1500 ]] && ok "resume is small ($nb B)" || bad "resume is $nb B"
check "start points labelled as points" "start points 1[0-9]/100" "$res"
check "pick moves up one class per failed round" "claude-opus-5-5 medium" "$($L pick code 1)"
$L set A rounds=1 >/dev/null; check "pick takes the row's rounds=" "claude-opus-5-5 medium" "$($L pick A)"
$L set A model=claude-haiku-5-5 why=test >/dev/null; check "a model off the class pick is logged" "pick-override A class=code rounds=1 pick=claude-opus-5-5/medium used=claude-haiku-5-5" "$(cat .lead/events.log)"
check "critic class is design (scenario 45)" "design .*a critic round" "$(python3 "$S/picks.py")"

# budget: points fallback says what it counts; the token budget reads the transcripts (critic #3, scenario 11)
$L budget points=10 >/dev/null
out=$($L tick); check "points BUDGET says it counts starts" "BUDGET [0-9]+% \([0-9]+/10 start points: counts starts, not tokens" "$out"
$L budget ack >/dev/null; out=$($L tick)
nocheck "budget ack silences BUDGET" "! BUDGET" "$out"; check "acknowledged budget line" "budget [0-9]+% .*acknowledged at" "$out"
out=$($L budget usd=0.4)
check "token spend from the transcript, one message counted once (scenario 43)" "A .*\\\$ +0\.32 +out +2,000 +in\+cache +1,011,000 +msgs 1" "$out"
out=$($L tick); check "BUDGET from tokens at 81 % cuts optional tracks (scenario 11)" "BUDGET 81% \\\$0.32 of \\\$0.40 today \(A \\\$0.32.*cut optional tracks" "$out"
$L budget ack >/dev/null; out=$($L tick); nocheck "token budget ack silences BUDGET" "! BUDGET" "$out"

# a standing critic SESSION beside every run with two or more workers (scenario 62): a planned row, a row without a
# session or a subagent's id does not clear CRITIC
$L add W1 task=x then="none: test" status=running watch=none >/dev/null; $L add W2 task=y then="none: test" status=running watch=none >/dev/null
out=$($L tick); check "a small crew needs a critic (scenario 87)" "! CRITIC none" "$out"; nocheck "and only one (scenario 87)" "! (DIRECTION|PIPELINE|SPEED|QUALITY)" "$out"
export LEAD_SMALL_CREW=1   # from here the rules of a large crew
out=$($L tick); check "two workers without a critic session raise CRITIC (scenario 62)" "CRITIC none \(2 workers" "$out"
$L add CP task=critic status=planned critic=1 class=design >/dev/null
out=$($L tick); check "a planned critic row keeps CRITIC (scenario 62)" "CRITIC none \(2 workers; CP planned" "$out"
$L set CP status=dropped >/dev/null
$L add CS task=critic status=running critic=1 watch=none class=design >/dev/null
out=$($L tick); check "a critic row without a session keeps CRITIC (scenario 62)" "CRITIC none \(2 workers; CS has no session" "$out"
$L set CS session=agent-a1b2c3 >/dev/null
out=$($L tick); check "a subagent id is no critic session (scenario 62)" "CS session agent-a1b2c3 not found" "$out"
$L set CS status=dropped >/dev/null
# the second standing critic: direction (scenario 63), its own flag, cleared only by its own running session
check "two workers without a direction session raise DIRECTION (scenario 63)" "DIRECTION none \(2 workers" "$out"
$L add DP task=direction status=planned direction=1 class=design >/dev/null
out=$($L tick); check "a planned direction row keeps DIRECTION (scenario 63)" "DIRECTION none \(2 workers; DP planned" "$out"
$L set DP status=dropped >/dev/null
sess local_ddd "$T/wt-b" 0 10 local_lead c-d
$L add DR task=direction session=local_ddd status=running direction=1 watch=none class=design >/dev/null
out=$($L tick); nocheck "a running direction session clears DIRECTION (scenario 63)" "! DIRECTION" "$out"
check "the direction session does not stand for the measurement critic (scenario 63)" "CRITIC none \(2 workers" "$out"
out=$(DIRECTION_MIN=5 $L tick); check "DIRECTION_MIN flags a quiet direction critic" "DIRECTION DR quiet 1[0-9]m" "$out"
# the improvement critics: pipeline, speed, quality (scenario 64), each its own flag
out=$($L tick)
for k in pipeline speed quality; do
  F=$(echo $k | tr a-z A-Z)
  check "two workers without a $k critic raise $F (scenario 64)" "$F none \(2 workers" "$out"
  sess local_$k "$T/wt-b" 0 10 local_lead c-$k
  $L add I$k task=$k session=local_$k status=running $k=1 watch=none class=design >/dev/null
  out=$($L tick); nocheck "a running $k session clears $F (scenario 64)" "! $F" "$out"
done
check "critic rows are not counted as workers (scenario 64)" "CRITIC none \(2 workers" "$out"
out=$(IMPROVE_MIN=5 $L tick); check "IMPROVE_MIN flags a quiet improvement critic" "SPEED Ispeed quiet 1[0-9]m" "$out"
for k in pipeline speed quality; do $L set I$k status=dropped >/dev/null; done
unset LEAD_SMALL_CREW; $L set DR status=dropped >/dev/null; $L set W1 status=dropped >/dev/null; $L set W2 status=dropped >/dev/null
$L loop "60-s take <= 2 h" until=23:59 measure="take wall h" >/dev/null
$L add B2 task=net session=local_bbb watch=none then="none: test" status=running >/dev/null
out=$($L tick); check "loop shown with its end (scenario 38)" "loop until [0-9-]+T23:59:00: 60-s take <= 2 h" "$out"
check "CRITIC flag in a loop without a critic (scenario 38)" "CRITIC none" "$out"
sess local_kkk "$T/wt-b" 0 10 local_lead c-k
$L add K task=critic session=local_kkk status=running critic=1 watch=none class=design >/dev/null
out=$($L tick); nocheck "a running critic stays quiet" "! CRITIC" "$out"
out=$(CRITIC_MIN=5 $L tick); check "CRITIC_MIN is its own threshold" "CRITIC K quiet 1[0-9]m" "$out"
out=$(CRITIC_MIN=5 TRACKER_MIN=1 $L tick); nocheck "TRACKER_MIN no longer drives the critic" "CRITIC K quiet 1[0-9]m: .*CRITIC" "$out"
$L loop "past goal" until=2000-01-01T00:00:00 >/dev/null; out=$($L tick); check "LOOP END past its time" "LOOP END 2000-01-01" "$out"
h=$(date -v-1H +%H:%M 2>/dev/null || date -d "-1 hour" +%H:%M); $L loop "overnight" until=$h >/dev/null
out=$($L tick); nocheck "an HH:MM end before now means tomorrow" "LOOP END" "$out"
$L lock mini owner=K until=$h >/dev/null; out=$($L tick); nocheck "a lock until an HH:MM before now runs until tomorrow" "lock mini.*OVERDUE" "$out"
$L lock pc owner=K until=2000-01-01T00:00 >/dev/null; out=$($L tick); check "lock OVERDUE past its end" "lock pc: K .*OVERDUE" "$out"
$L unlock mini >/dev/null; $L unlock pc >/dev/null
$L add EH task=x then="none: test" status=running watch=none eta=$h >/dev/null; out=$($L tick); nocheck "a row eta= at an HH:MM before now is tomorrow's" "ETA .* passed" "$out"
check "the eta HH:MM is stored as ISO" "EH: .*eta=20[0-9]{2}-[0-9]{2}-[0-9]{2}T$h" "$($L show)"
$L set EH eta=2000-01-01T00:00 >/dev/null; out=$($L tick); check "the same row flags a past ISO eta" "ETA 2000-01-01T00:00 passed" "$out"
$L set EH status=dropped >/dev/null
$L loop off >/dev/null; $L set K status=dropped >/dev/null; $L set B2 status=dropped >/dev/null
out=$(bash "$S/checkpoint.sh" --repo "$T/main" "feature/a@$base=$T/wt-a"); check "checkpoint.sh spec mode" "A|feature/a .*top src/a/x.py" "$out"

# resume on a state the size of a real day (critic #10): 56 rows, 38 decisions, 55 rulings, 37 notes
python3 - "$T/real" <<'EOF'
import json, os, sys
d = sys.argv[1]; os.makedirs(d); txt = "x" * 300
rows = {f"R{i}": {"status": s, "branch": f"claude/branch-{i}", "base": "0123456789ab", "session": f"local_{i:08d}-aaaa",
                  "model": "opus", "effort": "medium", "eta": "13:30", "next": txt, "task": txt}
        for i, s in enumerate(["merged"] * 33 + ["parked"] * 13 + ["running"] * 4 + ["reported", "planned"] + ["free text status"] * 4)}
st = {"repo": "/r", "lead": "Lead [x]", "rows": rows, "pending": [], "locks": {"pc": {"owner": "R1"}, "mini": {"owner": "R2"}},
      "decide": [txt] * 38, "backlog": [txt] * 15, "ruled": [txt] * 55, "notes": [txt] * 37, "spent": 94, "budget": "30"}
json.dump(st, open(os.path.join(d, "state.json"), "w"))
EOF
res=$(python3 "$S/lead.py" --dir "$T/real" resume); nb=$(printf '%s' "$res" | wc -c | tr -d ' ')
[[ $nb -le 1500 ]] && ok "resume of a real-size state <= 1.5 KB ($nb B, scenario 42)" || bad "resume of a real-size state is $nb B (scenario 42)"
check "resume keeps every open row" "R49 running" "$res"; check "resume counts what it cuts" "rulings 55, newest:" "$res"

w=$(printf '{"tasks":[{"id":"A","paths":["a"],"class":"read"},{"id":"B","paths":["b"],"class":"design"}]}' | python3 "$S/waves.py")
check "waves.py prints model and effort per task (scenario 25)" "A .*model claude-haiku-5-5/low" "$w"
check "waves.py verdict" "Verdict: parallel" "$w"
w=$(printf '{"tasks":[{"id":"A","paths":["src/net"]},{"id":"B","paths":["src/net"]},{"id":"C","paths":["src/net"]}]}' | python3 "$S/waves.py")
check "three tasks on one path: serial (scenario 2)" "Verdict: serial" "$w"
w=$(printf '{"tasks":[{"id":"A","paths":["src/cut"],"subject":"hair"},{"id":"B","paths":["src/sim"],"subject":"hair"}]}' | python3 "$S/waves.py")
check "one coupled subject is no fan-out, whatever the paths" "one coupled subject, hair.*" "$w"; check "it is one worker's" "Verdict: serial" "$w"

# the next two pieces, the yes that is not on, the low-risk lane, the whole way (scenarios 84, 86), in a state of their own
N="python3 $S/lead.py --dir $T/next"; $N init --repo "$T/main" --lead N >/dev/null
out=$($N add P task=x watch=none status=running 2>&1); check "a worker without its next pieces is refused" "refused: a running row needs its next two pieces" "$out"
out=$($N add P task=x watch=none status=running then="tests | docs" 2>&1); check "one of the two needs no machine, and says so" "refused: .*free: <piece" "$out"
$N add P task=x watch=none status=planned then="tests | free: docs" >/dev/null; out=$($N started P 2>&1); check "both written: it starts" "P: .*status=running.*then=tests . free: docs" "$out"
g worktree add -b feature/doc "$T/wt-doc" "$base"; (cd "$T/wt-doc" && echo x > a.md && g add . && g commit -m doc && g push -u origin feature/doc)
g worktree add -b feature/risk "$T/wt-risk" "$base"; (cd "$T/wt-risk" && echo x > a.metal && echo y > b.py && g add . && g commit -m risk && g push -u origin feature/risk)
for x in doc risk; do $N add $x task=$x branch=feature/$x base="$base" status=reported >/dev/null; done
$N review risk >/dev/null; out=$($N set risk status=gated gate="run.log exit 0" 2>&1); check "a yes without an owner and an hour is refused (scenario 84)" "refused: gated needs on=" "$out"
out=$($N set risk status=gated gate="run.log exit 0" on=live 2>&1); check "what is not in cannot be live (scenario 84)" "refused: on= is OWNER@HH:MM" "$out"
$N set risk status=gated gate="run.log exit 0" on=BOB@$(date -v+1H +%H:%M 2>/dev/null || date -d "+1 hour" +%H:%M) >/dev/null; out=$($N tick); check "the tick lists the yes that is not on (scenario 84)" "yes, not on: risk \(BOB [0-9:]{5}\)" "$out"; nocheck "no flag before its hour" "NOT ON" "$out"
$N set risk status=merged on=BOB@2000-01-01T10:00 >/dev/null; check "past its hour it is flagged, merged or not (scenario 84)" "! NOT ON risk \(BOB, due 10:00\)" "$($N tick)"
$N set risk on=live >/dev/null; nocheck "live ends it" "NOT ON|not on" "$($N tick)"
$N set risk status=reported reviewed= >/dev/null; out=$($N set risk status=merged gate="run.log exit 0" lane="low: off by X" 2>&1); check "a risk path is no low-risk lane (scenario 84)" "refused: not the low-risk lane \(a.metal\)" "$out"
out=$($N set risk status=merged gate="run.log exit 0" lane="low: docs" 2>&1); check "code that calls itself docs neither" "not the low-risk lane \(a.metal, b.py\)" "$out"
out=$($N set doc status=merged lane="low: docs" on="none: text" 2>&1); check "the lane still wants a green gate" "refused: merged needs gate=" "$out"
$N set doc status=merged gate="links.log exit 0" lane="low: docs" on="none: text" >/dev/null; check "docs go in and are read afterwards (scenario 84)" "still to read: doc$" "$($N tick)"
$N review doc >/dev/null; nocheck "read is read" "still to read" "$($N tick)"
out=$($N whole 9/3 2>&1); code_=$?; [[ $code_ == 2 ]] && ok "9 of 3 is no count" || bad "9 of 3 is no count"
$N whole 1/20 "photo to film" >/dev/null; check "the tick shows the whole way (scenario 86)" "whole way without a hand: 1 of 20, counted 0m ago \(photo to film\)" "$($N tick)"

# disk floor (scenario 47): volumes per host, a flag under the floor, drive letters through PowerShell, a dead host is no flag
mkdir -p "$T/bin"; cat > "$T/bin/ssh" <<'EOF'
#!/bin/bash
case "$*" in
  *" pc "*) [[ "$*" == *Get-PSDrive* ]] && printf 'C: 125829120\r\nD: 10485760\r\n'; [[ "$*" == *LoadPercentage* ]] && printf '2 16\r\n';;
  *) echo "ssh: connect to host: Operation timed out" >&2; exit 255;;
esac
EOF
chmod +x "$T/bin/ssh"
out=$($L disk badvolume 2>&1); check "disk refuses a volume without a host" "refused: badvolume" "$out"
out=$(DISK_FLOOR_GB= PATH="$T/bin:$PATH" $L disk floor=50 local:/ pc:C: pc:D: gone:/ 2>&1); rc=$?
check "disk reads a drive letter" "pc:C:: 120.0 GB free$" "$out"; check "disk names what is missing" "pc:D:: 10.0 GB free - 40.0 GB under the floor" "$out"
check "an unreachable host is named" "gone:/: not reachable" "$out"; [[ $rc == 1 ]] && ok "disk exits 1 under the floor" || bad "disk exit code $rc"
out=$(DISK_FLOOR_GB= PATH="$T/bin:$PATH" $L tick); check "the tick flags the volume under the floor (scenario 47)" "! DISK pc:D: 10 GB free < 50: free 40 GB" "$out"
nocheck "no DISK flag for a volume above the floor or a dead host" "! DISK (pc:C:|gone)" "$out"
out=$(DISK_FLOOR_GB=999999 $L tick); check "the local volume is measured too" "! DISK local:/ " "$out"

# nothing stands still (scenario 52): a free machine, a Windows machine, a dead host, a worker idle beside its own job
out=$($L machines 'bad name' 2>&1); check "machines refuses a bad name" "^refused: machines" "$out"
out=$(PATH="$T/bin:$PATH" $L machines idle=35 local pc:win gone 2>&1); check "machines reads this machine" "^local: [0-9]+ % busy of [0-9]+ cores" "$out"
check "machines reads Windows" "^pc: 2 % busy of 16 cores" "$out"; check "machines names a dead host" "^gone: not reachable" "$out"
out=$(PATH="$T/bin:$PATH" $L tick); check "the tick flags the free machine" "! MACHINE pc 2 % busy of 16 cores: give it work" "$out"
nocheck "no MACHINE flag for a dead host" "! MACHINE gone" "$out"
$L machines idle=0 >/dev/null 2>&1; out=$(PATH="$T/bin:$PATH" $L tick); nocheck "no MACHINE flag above the limit" "! MACHINE" "$out"
$L machines off >/dev/null; nocheck "machines off" "machines busy|! MACHINE" "$($L tick)"
git -C "$T/main" worktree add -q -b feature/w "$T/wt-w" "$base" 2>/dev/null; sess local_www "$T/wt-w" 0 10 local_lead c-w
$L add W task=suite branch=feature/w base="$base" wt="$T/wt-w" session=local_www class=code paths=src/w "watch=proc:sleep 4242" then="none: test" status=running >/dev/null
out=$($L tick --all); check "a worker idle beside its running job is flagged" "WAITING its job runs without it" "$out"
$L set W second=docs >/dev/null; nocheck "a second task clears WAITING" "WAITING" "$($L tick --all)"

# another account goes on (scenario 54)
$L usage many >/dev/null 2>&1; [[ $? == 2 ]] && ok "usage refuses a word" || bad "usage took a word"
$L usage 71% >/dev/null; nocheck "no HANDOFF flag at 71 %" "! HANDOFF|! USAGE" "$($L tick)"
$L usage 91 >/dev/null; check "HANDOFF at 91 % without files" "! HANDOFF plan at 91 %: write HANDOFF.md and RESUME_PROMPT.md" "$($L tick)"
echo h > "$T/main/.lead/HANDOFF.md"; echo p > "$T/main/.lead/RESUME_PROMPT.md"; nocheck "fresh files clear it" "! HANDOFF" "$($L tick)"
touch -t "$(ago 2H +%Y%m%d%H%M)" "$T/main/.lead/RESUME_PROMPT.md"; check "an old prompt is flagged" "! HANDOFF .*write RESUME_PROMPT.md in" "$($L tick)"

# the tracker is kept by the lead itself (scenario 55)
$L add TX task=x branch=feature/w base="$base" wt="$T/wt-w" class=code paths=src/x watch=none then="none: test" status=running >/dev/null
$L add TOLD task=old tracker=900 status=dropped >/dev/null
nocheck "no missing-task flag without a tracker project" "TRACKER no task|TRACKER still open" "$($L tick --all)"
$L tracker 555 >/dev/null; out=$($L tick --all)
check "a running row without a tracker task is flagged" "TRACKER no task: create it in 555 now, then .lead.py set TX tracker=" "$out"
nocheck "rows closed before are not chased" "TRACKER still open" "$out"
$L set TX tracker=777 >/dev/null; out=$($L tick --all); nocheck "the linked row is clear" "set TX tracker=" "$out"
$L tracked TX closed >/dev/null; [[ $? == 2 ]] && ok "an open row's task is not closed" || bad "an open row's task was closed"
$L set TX status=merged force=test >/dev/null; check "a merged row's open task is flagged" "! TRACKER still open for closed rows TX\(777\)" "$($L tick --all)"
$L tracked TX closed >/dev/null; nocheck "closed clears it" "TRACKER still open" "$($L tick --all)"
$L add TN task=n tracker=none watch=none then="none: test" status=running since=1 >/dev/null; nocheck "tracker=none opts a row out" "TRACKER .*(TN|none)" "$($L tick --all)"
$L tracker none >/dev/null; $L set TN status=dropped >/dev/null
# a worker stopped until the user answers leads every reply until it is answered (scenario 61)
$L ask 'stefan-runpod waits: user must type "onaylıyorum" in that session' >/dev/null
out=$($L tick --all)
check "an ask is flagged USER FIRST on the tick" '! USER FIRST 1 \([0-9]+m\): "stefan-runpod waits' "$out"
check "it is still there on the next tick" "USER FIRST 1" "$($L tick --all)"
check "resume shows it" "^USER FIRST: stefan-runpod waits" "$($L resume)"
$L done ask 1 >/dev/null; nocheck "done ask clears it" "USER FIRST" "$($L tick --all)"
$L ask >/dev/null; [[ $? == 2 ]] && ok "an empty ask is refused" || bad "an empty ask was accepted"
# the project's skill map (scenario 67): what it does not name, what is gone, plugins off, other accounts, no state needed
C="$CLAUDE_CONFIG_DIR"; P="$T/proj-skills"; sk() { mkdir -p "$1" && echo "---" > "$1/SKILL.md"; }
git init -q "$P"; P="$(cd "$P" && pwd -P)"; mkdir -p "$P/.claude"; sk "$P/skills/fix-run"; sk "$P/.claude/skills/ship-it"; sk "$C/skills/own-one"
for x in on:a on:b off:c far:d; do sk "$C/cache/${x%:*}/skills/${x#*:}"; done
sk "$C/skills/synced/old/gone-account"; sk "$C/skills/synced/new/sheets"
echo '{"lastUpdated": 1}' > "$C/skills/synced/old/manifest.json"; echo '{"lastUpdated": 2}' > "$C/skills/synced/new/manifest.json"
echo '{"enabledPlugins": {"off@m": true}}' > "$C/settings.json"; echo '{"enabledPlugins": {"off@m": false}}' > "$P/.claude/settings.json"
mkdir -p "$C/plugins"; echo "{\"plugins\": {\"on@m\": [{\"scope\": \"user\", \"installPath\": \"$C/cache/on\"}], \"off@m\": [{\"installPath\": \"$C/cache/off\"}],
  \"far@m\": [{\"scope\": \"project\", \"projectPath\": \"/elsewhere\", \"installPath\": \"$C/cache/far\"}]}}" > "$C/plugins/installed_plugins.json"
M="python3 $S/lead.py --dir $T/nostate skills"
out=$($M "$P"); rc=$?; check "skills without a map says so (scenario 67)" "^no skill map: .*Skills for this project" "$out"
[[ $rc == 1 ]] && ok "skills exits 1 without a map" || bad "skills exit code $rc"
check "it lists the project's skills with their folder" "^project skills not in the map: fix-run \(skills/fix-run\), ship-it \(\.claude/skills/ship-it\)$" "$out"
check "and the installed ones, a whole plugin as one" "^installed skills not in the map: own-one, anthropic-skills:sheets, on:\* \(2\)$" "$out"
nocheck "a plugin switched off here, another project's, another account's: not listed" "off:|far:|gone-account" "$out"
prof() { printf '# Lead profile\n\n## Skills for this project\n| Work | Load first |\n| --- | --- |\n%s\n\n## Later\n- `/not-in-the-map`\n' "$1" > "$P/.claude/lead-profile.md"; }
prof '| runs | `/fix-run <name>`, `/ship-it`, `/own-one`; logs in `/var/log/x`, `/tmp/` |
| b | `/on:a`, `/b` |
- Built in, no file to check: `/code-review high`
- Not used here: `/anthropic-skills:*`'
out=$($M "$P"); rc=$?; check "a full map is current" "^the map is current$" "$out"; [[ $rc == 0 ]] && ok "skills exits 0 on a current map" || bad "skills exit code $rc"
check "built-in names are told apart" "^built in, no file to check: code-review$" "$out"
nocheck "paths and other sections are no skills" "not on this machine|but gone|not-in-the-map" "$out"
prof '| runs | `/fix-run`, `/ship-old`, `/own-one`, `/on:a`, `/on:z` |
- Not used here: `/sheets`,
  `/old-thing`, `/runpod:*`
- `/elsewhere:x` on the other machine'
out=$($M "$P"); check "a renamed project skill shows under its new name" "^project skills not in the map: ship-it " "$out"
check "a new skill of a plugin that is partly named" "^installed skills not in the map: on:b$" "$out"
check "and its old name is gone, a plugin's too" "^in a row but gone .*: on:z, ship-old$" "$out"
check "what may be right on another machine is told, not counted" "^not on this machine, not counted .*: elsewhere:x, old-thing, runpod:\*$" "$out"
check "the count" "^4 to settle" "$out"
res=$(cd "$P" && $L resume); check "resume says it in one line" "^SKILLS map: 4 to settle: run .lead.py skills.$" "$res"
nb=$(printf '%s' "$res" | wc -c | tr -d ' '); [[ $nb -le 1500 ]] && ok "resume stays small with it ($nb B)" || bad "resume is $nb B"
prof '| all | `/fix-run`, `/ship-it`, `/own-one`, `/on:*`, `/sheets` |'
nocheck "a current map adds no line" "SKILLS" "$(cd "$P" && $L resume)"
$M "$T/no-such-folder" >/dev/null; [[ $? == 2 ]] && ok "skills refuses a missing folder" || bad "skills took a missing folder"
# 71: the box - one line per step, read once per reader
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
# 82: who stands still is read from the transcripts' last step, not from the file's time (an app restart touches every file)
I="$T/idle"; mkdir -p "$I/repo/.lead" "$I/cfg/projects"; ( cd "$I/repo" && git init -q . && git -c user.name=t -c user.email=t@t commit -q --allow-empty -m x
  for w in busy lazy closed; do git worktree add -q "$I/$w"; done )
step() { local w; w=$(cd "$I/$1" && pwd -P); w="$I/cfg/projects/$(sed 's/[^A-Za-z0-9]/-/g' <<<"$w")"; mkdir -p "$w/sub"
  python3 -c 'import sys,time; print("{\"timestamp\":\"%s.000Z\"}" % time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time()-60*int(sys.argv[1]))))' "$2" > "$w/sub/a.jsonl"; }
step busy 1; step lazy 30; step closed 40; echo closed > "$I/repo/.lead/idle-ignore"
out=$(cd "$I/repo" && env -u LEAD_DIR CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/idle.py")
check "an idle worker is named with its minutes (scenario 82)" "^! IDLE (29|30|31)m lazy" "$out"; nocheck "a busy one and a closed one are not" "busy|closed" "$out"
check "and counted" "^workers: 2, still: 1$" "$out"
check "no free pieces for two workers is said (scenario 83)" "^! LIST 0 free pieces for 2 workers" "$out"; check "and that nobody watches the lead" "^! DEPUTY" "$out"
mkdir -p "$I/repo/.lead/lists"; echo "- [ ] a piece" > "$I/repo/.lead/lists/ANY.md"; touch "$I/repo/.lead/watch.beat"
nocheck "a filled list and a deputy: neither line" "LIST|DEPUTY" "$(cd "$I/repo" && env -u LEAD_DIR CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/idle.py")"
# 88: a session that carries too much is named; its subagents' calls do not count
nocheck "no FULL without a large context" "! FULL" "$out"; L1="$I/cfg/projects/$(cd "$I/busy" && pwd -P | sed 's/[^A-Za-z0-9]/-/g')"
echo '{"message":{"usage":{"cache_creation_input_tokens":4000,"cache_read_input_tokens":262000}}}' > "$L1/m.jsonl"; echo '{"message":{"usage":{"cache_creation_input_tokens":0,"cache_read_input_tokens":900000}}}' >> "$L1/sub/a.jsonl"
idle_() { (cd "$I/repo" && env -u LEAD_DIR CLAUDE_CONFIG_DIR="$I/cfg" python3 "$S/idle.py"); }
check "a full session is named with its size (scenario 88)" "^! FULL 1: busy 266k: at the end" "$(idle_)"
nocheck "two workers are never too many (scenario 88)" "! MANY" "$(idle_)"; for w in m1 m2 m3 m4; do git -C "$I/repo" worktree add -q "$I/$w"; step $w 30; done
check "a third of six standing still is (scenario 88)" "^! MANY 5 of 6 stand still" "$(idle_)"
# 83: the lead's turn hangs at a card; a message queued behind it is no step
W="$T/watch"; mkdir -p "$W/logs" "$W/p" "$W/lead"; R=8f664330-b6ba-43b1-beb2-3f62022df67f
utc() { python3 -c 'import sys,time; print(time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(time.time()-60*int(sys.argv[1]))))' "$1"; }
loc() { python3 -c 'import sys,time; print(time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time()-60*int(sys.argv[1]))))' "$1"; }
turn_() { printf '{"type":"assistant","timestamp":"%s","message":{"stop_reason":"%s","content":[]}}\n{"type":"queue-operation","operation":"enqueue","timestamp":"%s"}\n' "$(utc "$1")" "$2" "$(utc 0)" > "$W/p/c-lead.jsonl"; }
watch() { env -u LEAD_BOX LEAD_DIR="$W/lead" LEAD_APP_LOGS="$W/logs" LEAD_PROJECTS_DIR="$W" WATCH_POLL=0.2 python3 "$S/watch.py" "$@" --lead c-lead 2>&1; }
turn_ 25 tool_use; out=$(watch); rc=$?; check "an open turn without a step for 25 minutes is silent" "^! LEAD SILENT: last step 2[45] min ago, inside an open turn" "$out"; [[ $rc == 1 ]] && ok "and exits 1" || bad "exit $rc"
turn_ 25 end_turn; check "25 minutes between turns are not" "^lead alive" "$(watch)"; turn_ 40 end_turn; check "40 are" "LEAD SILENT.*between turns" "$(watch)"
turn_ 900 tool_use; check "a session closed long ago is no silent lead" "^lead unknown: .*give --lead" "$(watch)"
turn_ 4 tool_use; echo "$(loc 4) [info] Emitted tool permission request $R for mcp__ccd_session_mgmt__set_session_model in session c-lead" > "$W/logs/main.log"
out=$(watch wait); check "an open card counts after 2 minutes, wait returns with the rules" "SILENT: stopped [34] min at the card of mcp__ccd_session_mgmt__set_session_model" "$out"; check "the deputy gets no authority" "Not for money, deleting, privacy" "$out"
env -u LEAD_BOX LEAD_DIR="$W/lead" LEAD_APP_LOGS="$W/logs" LEAD_PROJECTS_DIR="$W" WATCH_POLL=0.2 python3 "$S/watch.py" loop --lead c-lead & lp=$!; for _ in $(seq 40); do [[ -s "$W/lead/news.md" ]] && break; sleep 0.2; done; sleep 1
check "the loop tells everybody once" "^1$" "$(grep -c "LEAD SILENT.*No tool that opens a card\." "$W/lead/news.md")"
echo "$(loc 0) [info] Permission request $R for mcp__ccd_session_mgmt__set_session_model aborted" >> "$W/logs/main.log"; for _ in $(seq 40); do grep -qs "lead is back" "$W/lead/news.md" && break; sleep 0.2; done
kill $lp 2>/dev/null; wait $lp 2>/dev/null; check "and once that it is back" "^2$" "$(wc -l < "$W/lead/news.md" | tr -d ' ')"; check "answered: alive" "^lead alive" "$(watch)"
out=$(BOX_POLL=0.1 bash "$B" wait WAITER 0); check "a worker's wait ends in its own default (scenario 83)" "^no answer in 0 minutes: do your own default now" "$out"
(sleep 0.5; bash "$B" to WAITER LEAD "yes to X") & out=$(BOX_POLL=0.1 bash "$B" wait WAITER 1); check "or in the answer" "LEAD \| yes to X" "$out"
unset LEAD_BOX; check "the wake prompt asks who stands still" "idle.py;.*! IDLE" "$($L wake)"; check "the wake prompt reads the box, then the tick" "box.sh; python3 .*lead.py tick --dir .*answer the box" "$($L wake)"
# 70: what a lead loads stays small (bytes). SKILL.md is in the context of every call and comes back after each compaction, where Claude
# Code keeps at most 5,000 tokens of a skill. Over a limit: shorten or move, do not raise it without a measured reason.
size() { local b; b=$(wc -c < "$here/$1" | tr -d ' '); [[ $b -le $2 ]] && ok "$1 is $b of $2 bytes" || bad "$1 is $b bytes, over its limit of $2: shorten it or move a part"; }
size SKILL.md 7500; for f in "$here"/references/*.md; do size "references/$(basename "$f")" 9000; done
while read -r f; do [[ -f "$here/references/$f" ]] && ok "SKILL.md names $f, it is there" || bad "SKILL.md names $f, no such reference"; done \
  < <(grep -oE '`[a-z-]+\.md`' "$here/SKILL.md" | tr -d '`' | sort -u)
all=$(cat "$here/SKILL.md" "$here"/references/*.md | wc -c | tr -d ' '); [[ $all -le 66000 ]] && ok "all rule files together are $all of 66000 bytes" || bad "all rule files together are $all bytes, over 66000: a rule that a script enforces leaves"
grep -oE '`[a-z-]+\.md`' "$here"/references/*.md -h | tr -d '`' | sort -u | while read -r f; do [[ -f "$here/references/$f" || "$f" =~ ^(learnings|tasks)\.md$ ]] || echo "$f"; done > "$T/gone"
[[ -s "$T/gone" ]] && bad "references name files that are gone: $(tr '\n' ' ' < "$T/gone")" || ok "every reference named in a reference is there"
for t_ in test_order.sh test_hook.sh; do [[ -f "$here/evals/$t_" ]] || { bad "$t_ is missing"; continue; }
  out=$(bash "$here/evals/$t_" 2>&1) && ok "$t_: $(grep -E '^[0-9]+ checks' <<<"$out")" || { bad "$t_"; grep -A4 '^FAIL' <<<"$out"; }; done
echo "$n checks"; [[ $fail == 0 ]] && echo "all script tests passed"; exit $fail
