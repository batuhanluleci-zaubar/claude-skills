#!/usr/bin/env bash
# Script tests of the lead skill: the box, who stands still, what it costs, drift, and what a lead loads. test_order.sh holds the card, preflight, claims and look.
#   bash evals/test_scripts.sh      exit 0 = all passed. It passes on the installed copy too (the publisher adds a version to SKILL.md).
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"; S="$here/scripts"; T="$(mktemp -d)"; trap 'wait 2>/dev/null; rm -rf "$T"' EXIT
fail=0; n=0; ok() { n=$((n+1)); echo "ok   $1"; }; bad() { n=$((n+1)); echo "FAIL $1"; fail=1; }
check() { if grep -qE -- "$2" <<<"$3"; then ok "$1"; else bad "$1"; echo "$3" | sed 's/^/     /'; fi; }
nocheck() { if grep -qE -- "$2" <<<"$3"; then bad "$1"; echo "$3" | sed 's/^/     /'; else ok "$1"; fi; }
unset CLAUDE_CODE_SESSION_ID LEAD_DIR LEAD_FULL; export PYTHONDONTWRITEBYTECODE=1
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
full_() { echo "{\"message\":{\"usage\":{\"cache_creation_input_tokens\":0,\"cache_read_input_tokens\":$1}}}" > "$L1/m.jsonl"; idle_; }
check "160k is full without a LEAD_FULL" "^! FULL 1: busy 160k" "$(full_ 160000)"; nocheck "140k is not" "! FULL" "$(full_ 140000)"

# what it costs: made-up transcripts with known sums. "loud" fires every ! line, "quiet" stands just under each
C="$T/spend"; mkdir -p "$C/repo/.lead"; ( cd "$C/repo" && git init -q . && git -c user.name=t -c user.email=t@t commit -q --allow-empty -m x
  git worktree add -q "$C/one"; git worktree add -q "$C/two" )
cat > "$C/make.py" <<'PY'
import json, os, re, shutil, sys, time
top, mode = sys.argv[1:3]; loud = mode == "loud"; cfg = os.path.join(top, mode, "projects")
def row(kind, ago=30, **more):
    return {"type": kind, "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(time.time() - 60 * ago)), **more}
def call(i, read, new=0, out=0, stop="tool_use", tool=None, ago=30):
    usage = {"input_tokens": 0, "cache_creation_input_tokens": new, "cache_read_input_tokens": read, "output_tokens": out}
    return row("assistant", ago, message={"id": i, "usage": usage, "stop_reason": stop, "content": [tool] if tool else []})
def bash(i, command, **more):
    return call("m2", 150000, 10000, tool={"type": "tool_use", "id": i, "name": "Bash", "input": {"command": command, **more}})
def peer(i, tag="cross-session-message", **origin):
    return row("user", 20, uuid=i, origin={"kind": "peer", **origin}, message={"content": f"Another Claude session sent a message:\n<{tag} from=\"x\">hi</{tag}>"})
def lead_says():
    return row("user", origin={"kind": "coordinator"}, message={"content": "The coordinator sent a message: and this diff?"})
def write(tree, name, rows):
    path = os.path.join(cfg, re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(os.path.join(top, tree))), name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write("".join(json.dumps(r) + "\n" for r in rows))

# the lead, in worktree one: m1 is written three times, as a streamed message is
rows = [call("m1", 900000, 200000, 1), call("m1", 900000, 200000, 10000), call("m1", 900000, 200000, 10000), call("m2", 150000, 10000)]
rows += [peer(f"p{i}", "agent-message" if i % 2 else "cross-session-message") for i in range(11 if loud else 10)]
rows += [bash(f"s{i}", "cd /x && sleep 60; gh run view 1") for i in range(10 if loud else 9)]
if not loud:   # none of these is a wake or a poll
    rows += [peer(f"h{i}", "agent-message", handback=True) for i in range(5)]
    rows += [row("attachment", attachment={"type": "queued_command", "prompt": "<cross-session-message>"}),
             row("user", uuid="t", message={"content": [{"type": "tool_result", "content": "<cross-session-message"}]})]
    rows += [bash("bg", "sleep 600; ls", run_in_background=True), bash("short", "sleep 5; ls"), bash("loop", "sleep 30; until [ -f a ]; do sleep 30; done")]
write("one", "lead.jsonl", rows)
# its subagents: as much weight as its own calls (417500)
if loud:
    write("one", "lead/subagents/agent-a.jsonl", [call("a1", 4025000, stop="end_turn"), lead_says()])
    write("one", "lead/subagents/agent-b.jsonl", [call("b1", 0, stop="tool_use", tool={"type": "tool_use", "id": "hb", "name": "SubagentHandback", "input": {}}),
                                                   call("b2", 150000), lead_says()])
else:          # sent on while still running; ended but never sent on; small and sent on
    write("one", "lead/subagents/agent-a.jsonl", [call("a1", 4175000), lead_says()])
    write("one", "lead/subagents/agent-b.jsonl", [call("b1", 120000, stop="end_turn")])
    write("one", "lead/subagents/agent-c.jsonl", [call("c1", 90000, stop="end_turn"), lead_says()])
write("two", "w.jsonl", [call("old", 7000000, ago=600), call("w1", 10000)])
write("repo", "m.jsonl", [call("r1", 1000)])
PY
python3 "$C/make.py" "$C" loud; python3 "$C/make.py" "$C" quiet
spend_() { local m=$1; shift; (cd "$C/two" && env CLAUDE_CONFIG_DIR="$C/$m" python3 "$S/spend.py" "$@"); }
out=$(spend_ loud)
check "known sums, a repeated message counted once, the subagents' share" "^one +4 +5\.2 +0\.21 +0\.01 +50% +160 +0$" "$out"
check "the main checkout is a session too" "^main +1 +0\.0 +0\.00 +0\.00 +0% +1 +0$" "$out"
check "and the total" "^total, 3 sessions +6 +5\.2 +0\.21 +0\.01 " "$out"
[[ "$(grep -E '^(one|two|main) ' <<<"$out" | cut -d' ' -f1 | tr '\n' ' ')" == "one two main " ]] && ok "the dearest first" || { bad "order"; echo "$out"; }
check "a longer window counts the older call" "^two +2 +7\.0 " "$(spend_ loud 24)"
check "FULL over 150k" "^! FULL 1: one 160k" "$out"; check "WAKES over 10 an hour" "^! WAKES one: 11 turns begun by messages, 11 an hour" "$out"
check "REREAD: large subagents sent on after their end" "^! REREAD one: 2 subagent.s. over 100k sent on again, largest 4025k: unless it is a follow-up on its own work, start a fresh one$" "$out"
check "POLL at ten sleep-and-look calls" "^! POLL one 10 sleep-and-look" "$out"
out=$(spend_ quiet); nocheck "no WAKES at 10: reports, queued lines and tool results are none" "! WAKES" "$out"
nocheck "no REREAD while running, not sent on, or small" "! REREAD" "$out"; nocheck "no POLL at nine: background, short and looping waits are none" "! POLL" "$out"
nocheck "no FULL under LEAD_FULL" "! FULL" "$(LEAD_FULL=200000 spend_ loud)"
echo one > "$C/repo/.lead/idle-ignore"; nocheck "a closed one is neither full nor polling" "! (FULL|POLL)" "$(spend_ loud)"; rm "$C/repo/.lead/idle-ignore"
nocheck "the lead is the session that asks: another's wakes are not its own" "! WAKES" "$(CLAUDE_CODE_SESSION_ID=w spend_ loud)"

# FULL only for a session that called in the last hour itself; BAGGAGE, COMPACT and commits, each in a true and a false case
P="$T/more"; mkdir -p "$P/repo"; ( cd "$P/repo" && git init -q . && git symbolic-ref HEAD refs/heads/main && git config user.name t && git config user.email t@t
  git commit -q --allow-empty -m x; git update-ref refs/remotes/origin/main HEAD; git symbolic-ref refs/remotes/origin/HEAD refs/remotes/origin/main
  git commit -q --allow-empty -m "on the default branch"
  git worktree add -q -b work "$P/w"; cd "$P/w"; echo a > a; git add a; git commit -qm one; echo b > b; git add b; git commit -qm two
  git commit -q --amend -m two-again; git switch -q -c side; echo c > c; git add c; git commit -qm three
  GIT_COMMITTER_DATE="2020-01-01T00:00:00" git commit -q --allow-empty -m old; git switch -q -c took main; git merge -q --ff-only work
  git worktree add -q -b other "$P/v" main )
cat > "$P/make.py" <<'PY'
import json, os, re, sys, time
top, mode = sys.argv[1:3]; cfg = os.path.join(top, mode, "projects")
def row(ago=30, **more):
    return {"timestamp": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(time.time() - 60 * ago)), **more}
def call(i, read, ago=30, **more):
    usage = {"input_tokens": 0, "cache_creation_input_tokens": 0, "cache_read_input_tokens": read, "output_tokens": 0}
    return row(ago, type="assistant", message={"id": i, "usage": usage, "stop_reason": "tool_use", "content": []}, **more)
def packed(i, ago=30):
    return row(ago, type="system", subtype="compact_boundary", uuid=i)
def write(tree, name, rows):
    path = os.path.join(cfg, re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(os.path.join(top, tree))), name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write("".join(json.dumps(r) + "\n" for r in rows))
if mode == "loud":
    # w: began at 100k (long before the window), was on work, side and main, is on took; compacted twice, once in a subagent
    write("w", "s.jsonl", [call("a0", 100000, ago=600), call("a1", 200000, gitBranch="side"), call("a2", 50000, gitBranch="work"),
                           call("a3", 200000, gitBranch="main"), packed("c1")])
    write("w", "s/subagents/agent-a.jsonl", [call("s1", 50000, ago=5), packed("c2")])
    # v: large, its last own call 70 minutes ago, a subagent's just now
    write("v", "t.jsonl", [call("t1", 300000, ago=70)])
    write("v", "t/subagents/agent-b.jsonl", [call("s2", 300000, ago=5)])
else:          # one compaction in the window (one before it, one written twice), a start at 60k
    write("w", "s.jsonl", [call("a0", 60000, ago=600), packed("c0", ago=600), call("a1", 200000), packed("c1"), packed("c1")])
PY
python3 "$P/make.py" "$P" loud; python3 "$P/make.py" "$P" quiet
more_() { (cd "$P/repo" && env CLAUDE_CONFIG_DIR="$P/$1" python3 "$S/spend.py"); }
out=$(more_ loud)
check "FULL for a session that called within the hour, not for one that did not" "^! FULL 1: w 200k:" "$out"
# carried: w 100k of 200k, 50k of 50k, 100k of 200k; v 300k of 300k; of 1100k read in all
check "BAGGAGE: the sessions that started large, and what share of all that was read is that start" "^! BAGGAGE 2 full sessions start at 200k each; 50% of what was read is that start: a light worker .lead:worker. starts near 15k$" "$out"
check "COMPACT: twice in the window, the subagent's counted" "^! COMPACT w 2: 2 compactions .1 in subagents.: piece too long or worker kept too long$" "$out"
check "commits of the window on the session's branches: not an amend, an old one or the default branch" "^w .* 3$" "$out"
check "a session without commits" "^v .* 0$" "$out"
check "and what one commit cost" "^yield: 3 commits, 0\.04M weight each$" "$out"
out=$(more_ quiet); nocheck "no BAGGAGE at 60k" "! BAGGAGE" "$out"; nocheck "no COMPACT at one in the window" "! COMPACT" "$out"
check "commits a branch only took over are not its own" "^w .* 0$" "$out"; nocheck "no yield line without a commit" "^yield" "$out"

# the two agent files: what a plugin agent needs, and a body that stays small (every worker carries it)
agent() { local f="$here/../../agents/$1.md" head body; [[ -f "$f" ]] || f="$here/../plugin/agents/$1.md"     # installed, else the source
  head=$(awk '/^---$/{n++; next} n==1' "$f"); body=$(awk 'n>=2{print} /^---$/{n++}' "$f" | wc -c | tr -d ' ')
  [[ $(grep -cE "^(name: $1|description: \"[^\"]+\"|tools: $3|model: sonnet)$" <<<"$head") == 4 ]] && ok "agent $1: name, description, tools, model" || bad "agent $1: frontmatter: $head"
  [[ $body -gt 0 && $body -le $2 ]] && ok "agent $1 is $body of $2 bytes" || bad "agent $1 is $body bytes, over $2"; }
agent worker 2500 "Bash, Read, Edit, Write, Glob, Grep"; agent reader 1500 "Read, Bash, Glob, Grep"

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
