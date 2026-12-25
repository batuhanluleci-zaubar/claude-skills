#!/usr/bin/env bash
# Tests for off/hook.py: a scratch .lead folder, JSON events on stdin, the answer and the files it leaves.
#   bash evals/test_hook.sh      exit 0 = all passed
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"; H="$here/off/hook.py"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
fail=0; n=0; ok() { n=$((n+1)); echo "ok   $1"; }; bad() { n=$((n+1)); echo "FAIL $1"; fail=1; }
check() { if grep -qE -- "$2" <<<"$3"; then ok "$1"; else bad "$1"; echo "$3" | sed 's/^/     /'; fi; }
same() { if [[ "$2" == "$3" ]]; then ok "$1"; else bad "$1"; echo "     wanted: $2"; echo "     got:    $3"; fi; }
export LEAD_DIR="$T/.lead"; mkdir -p "$LEAD_DIR/orders"
printf 'LEAD\nlocal_lead\nsess-lead\nHEAD1\nThe long title: a head\n' > "$LEAD_DIR/leads"; echo card > "$LEAD_DIR/orders/panel.md"

run() { out="$(python3 "$H" 2>&1)"; rc=$?; }                                     # stdin -> out, rc
ev() { python3 -c 'import json,sys
print(json.dumps({"hook_event_name":"PreToolUse","session_id":sys.argv[1],"tool_name":sys.argv[2],"cwd":"/","tool_input":json.loads(sys.argv[3])}))' "$@"; }
msg() { python3 -c 'import json,sys; print(json.dumps({"to":sys.argv[1],"message":sys.argv[2]}))' "$1" "$2"; }
say() { run < <(ev "$1" SendMessage "$(msg "$2" "$3")"); }                        # sender addressee text
start() { run < <(ev "$1" mcp__x__start_session "$2"); }
passes() { same "$1" "0:" "$rc:$out"; }
refused() { same "$1: exit 0" 0 "$rc"
  check "$1" "$2" "$(python3 -c 'import json,sys; d=json.loads(sys.argv[1])["hookSpecificOutput"]; assert d["hookEventName"]=="PreToolUse"; print(d["permissionDecision"], d["permissionDecisionReason"])' "$out" 2>&1)"; }
switch() { rm -rf "$LEAD_DIR/hook.log" "$LEAD_DIR/hook-count" "$LEAD_DIR/compactions"; if [[ -n "$1" ]]; then echo "$1" > "$LEAD_DIR/hooks"; else rm -f "$LEAD_DIR/hooks"; fi; }
long="QUESTION $(printf 'x%.0s' {1..300})"
compact='{"hook_event_name":"PreCompact","session_id":"w1","cwd":"/","trigger":"auto"}'

switch ""
say w1 LEAD "a report";                      passes "no switch file: a report passes"
run <<<"$compact";                           passes "no switch file: a compaction is silent"
same "no switch file: nothing is written" "leads orders" "$(ls "$LEAD_DIR" | tr '\n' ' ' | sed 's/ $//')"

today="$(date +%Y-%m-%d)"
switch "warn until=$today"
say w1 LEAD "a report";                      passes "warn: a report is not blocked, on its last day"
start sess-lead '{"initiation":"user_asked","prompt":"do it"}'; passes "warn: a start is not blocked"
check "warn: the report is in the log" "w1 \| SendMessage \| Not sent: it does not begin" "$(cat "$LEAD_DIR/hook.log")"
check "warn: the start is in the log" "start_session \| Not started" "$(cat "$LEAD_DIR/hook.log")"
if grep -q "a report" "$LEAD_DIR/hook.log"; then bad "the log holds no message text"; else ok "the log holds no message text"; fi
turn() { printf '{"type":"user","promptId":"p1","turnOrigin":"%s"}\n{"type":"user","promptId":"p1"}\n' "$1" > "$T/t.jsonl"
  run <<<'{"hook_event_name":"Stop","session_id":"w1","cwd":"/","prompt_id":"'"${3:-p1}"'","transcript_path":"'"$T/t.jsonl"'","last_assistant_message":"'"$2"'"}'; }
closing() { grep -c "closing question" "$LEAD_DIR/hook.log"; }
turn human 'Done.\n\nShall I go on?';        same "a closing question in the user's turn is not logged" 0 "$(closing)"
turn peer 'Shall I?\n\nDone.';               same "a question before the last paragraph is not logged" 0 "$(closing)"
turn peer 'Shall I go on?' other;            same "a turn that the transcript does not show is not logged" 0 "$(closing)"
turn peer 'Done.\n\nShall I go on?';         passes "warn: a closing question is not blocked"
same "a closing question in a worker's turn is logged" 1 "$(closing)"

for s in "warn until=2000-01-01" "warn" "warn until=soon" "Refuse everything"; do
  switch "$s"; say w1 LEAD "a report"; passes "switch '$s': nothing"
  [[ -e "$LEAD_DIR/hook.log" ]] && bad "switch '$s': no log" || ok "switch '$s': no log"
done

switch refuse
say w1 LEAD "a report";                      refused "refuse: a report to the lead" "^deny Not sent: it does not begin .*box\.sh' put <YOU> \"<line>\"$"
say w1 "The long title: a head [ab12cd]" "x"; refused "a head by its title with a [ref] is a head" "box\.sh' put <YOU>"
say w1 PAGE "a report";                      refused "a report to another worker" "box\.sh' to PAGE <YOU> \"<line>\"$"
say w1 local_page "a report";                refused "a worker known by id only" "box\.sh' to <NAME> <YOU>"
run < <(ev w1 mcp__y__send_message '{"session_id":"local_lead","message":"a report"}'); refused "the older message tool" "box\.sh' put"
say w1 LEAD "$long";                         refused "a question over 300 characters" "309 characters, at most 300"
say w1 LEAD "QUESTIONS and answers";         refused "QUESTIONS is not QUESTION" "does not begin"
same "refused messages are not counted" "" "$(ls "$LEAD_DIR/hook-count" 2>/dev/null)"
say w1 LEAD "QUESTION which of the two?";    passes "QUESTION passes"
say w1 PAGE "QUESTION FOR THE LEAD: which?"; passes "the older QUESTION FOR THE LEAD: passes"
say w1 LEAD "BLOCKED: no key";               passes "BLOCKED passes"
say w1 LEAD "READY the page";                passes "READY passes, the fourth"
say w1 LEAD "MONEY 3 for a run";             refused "the fifth message in an hour" "4 in the last hour already"
say w2 LEAD "USER must sign in";             passes "another sender has a count of its own"
old=$(( $(date +%s) - 3700 )); printf "$old\n$old\n$old\n$old\n" > "$LEAD_DIR/hook-count/w1"
say w1 LEAD "MONEY 3 for a run";             passes "an hour later it may write again"
say sess-lead PAGE "$long and a long order"; passes "the lead's own message is not touched"
say w1 main "a report";                      passes "a message to main is not touched"
say w1 a4d2c8f1e0b3a2975 "a report";         passes "a message to an own subagent is not touched"
run < <(ev w1 SendMessage '{"to":"PAGE","notify_when_idle":true}'); passes "a wish without text is not touched"

start sess-lead '{"initiation":"user_asked","model":"m","prompt":"do it"}';               refused "a start without a card" "no line .Order: <name>"
start sess-lead '{"initiation":"user_asked","model":"m","prompt":"Order: nope\ndo it"}';  refused "a start with a card that is not there" "no card orders/nope\.md"
start sess-lead '{"initiation":"user_asked","model":"m","prompt":"Order: ../leads"}';     refused "a card outside orders/" "^deny"
start sess-lead '{"initiation":"user_asked","prompt":"Order: panel\ndo it"}';             refused "a start without a model" "Not started: the call names no .model"
start sess-lead '{"initiation":"user_asked","model":"m","prompt":"Order: panel\ndo it"}'; passes "a start with card and model"
start sess-lead '{"initiation":"offer","title":"t"}';  passes "an offer with a title only"
start sess-lead '{"proposal_id":"task_1"}';            passes "a proposal's id only"
start w1 '{"initiation":"user_asked","prompt":"do it"}'; passes "a start by a session that is no lead"
run < <(ev sess-lead Agent '{"isolation":"remote","prompt":"do it"}');   refused "a remote agent without card and model" "no line .* and the call names no"
run < <(ev sess-lead Agent '{"isolation":"worktree","prompt":"do it"}'); passes "a local subagent is not touched"

run <<<"$compact";                           passes "a compaction prints nothing"
check "a compaction is one line: session and time" "^w1 20[0-9-]+ [0-9:]+$" "$(cat "$LEAD_DIR/compactions")"
run < <(ev w1 Bash '{"command":"ls"}');      passes "other tools are not touched"
turn peer 'Shall I go on?';                  passes "refuse: a closing question is not blocked"
run <<<'{"hook_event_name":"UserPromptSubmit","session_id":"sess-lead","cwd":"/","prompt":"hi"}'; passes "the user's prompt is not touched"
for p in '' '{' '[]' 'null' '{"hook_event_name":"PreToolUse","tool_name":"SendMessage","tool_input":"x"}' \
  '{"hook_event_name":"PreToolUse","tool_name":7,"tool_input":{"to":["x"],"message":{}}}' '{"hook_event_name":"Stop","last_assistant_message":"so?","transcript_path":"/nope"}'; do
  run <<<"$p"; passes "broken payload passes: ${p:0:60}"
done
mv "$LEAD_DIR/leads" "$T/leads"; say sess-lead LEAD "a report"; passes "without a leads file nobody is refused"; mv "$T/leads" "$LEAD_DIR/leads"

# without LEAD_DIR: the main checkout's .lead, also from a worktree; no folder at all is silent
g() { git -c user.name=t -c user.email=t@t "$@" >/dev/null 2>&1; }
g init -q "$T/main"; ( cd "$T/main" && g commit --allow-empty -m init && g worktree add -b w "$T/wt" )
cp -R "$LEAD_DIR" "$T/main/.lead"; rm -rf "$T/main/.lead/hook-count"; D="$LEAD_DIR"; unset LEAD_DIR
at() { python3 -c 'import json,sys; print(json.dumps({"hook_event_name":"PreToolUse","session_id":"w9","tool_name":"SendMessage","cwd":sys.argv[1],"tool_input":{"to":"LEAD","message":"a report"}}))' "$1"; }
run < <(at "$T/wt");   refused "from a worktree the main checkout's folder is found" "box\.sh' put"
run < <(at "$T");      passes "outside a repository: silent"
run < <(at "$T/gone"); passes "a missing folder: silent"
export LEAD_DIR="$D"

# cards.py: a tool that can open a card, by who began the turn (scenario 83)
K="$here/off/cards.py"; none="{}"; card() { printf '{"type":"user","promptId":"p1","turnOrigin":"%s"}\n' "$1" > "$T/t.jsonl"
  out="$(python3 -c 'import json,sys; print(json.dumps({"hook_event_name":"PreToolUse","session_id":"s","cwd":"/","prompt_id":"p1","transcript_path":sys.argv[1],"tool_name":sys.argv[2],"tool_input":json.loads(sys.argv[3])}))' "$T/t.jsonl" "$2" "${3:-$none}" | python3 "$K" 2>&1)"; rc=$?; }
M=mcp__ccd_session_mgmt__set_session_model
switch refuse; card scheduled $M;            refused "a model change in a timer's turn" "^deny Not called: $M can open a card"
card peer AskUserQuestion;                   refused "a question box in a worker's message turn" "^deny"
card human $M;                               passes "in the user's own turn it may ask"
card scheduled mcp__ccd_session_mgmt__get_usage; passes "other tools of the app are not touched"
card scheduled mcp__ccd_session__start_session '{"initiation":"user_asked"}'; passes "a start is no card"
card scheduled mcp__ccd_session__start_session '{"initiation":"offer"}'; refused "an offer is one" "^deny"
switch "warn until=$today"; card scheduled $M; passes "warn: not blocked"; check "warn: in the log" "Not called: $M" "$(cat "$LEAD_DIR/hook.log")"
switch ""; card scheduled $M;                passes "no switch file: nothing"
b=$(wc -c < "$H" | tr -d ' '); [[ $b -le 9000 ]] && ok "hook.py is $b of 9000 bytes" || bad "hook.py is $b bytes, over 9000"
if [[ -e "$here/hooks" || -e "$here/hooks.json" || -e "$here/off/hooks.json" ]]; then bad "the hook is switched on nowhere"; else ok "the hook is switched on nowhere"; fi
echo "$n checks"; [[ $fail == 0 ]] && echo "all hook tests passed"; exit $fail
