#!/usr/bin/env bash
# Tests of the order card, the proof, the preflight, the lists, the claims and the machine look (order.py, box.sh, claim.sh, look.sh).
# Scenario numbers: evals/scenarios.md. Every check here fails with the skill as it was before 2026-12-24 18:00: the scripts did not exist.
set -uo pipefail; . "$(dirname "$0")/parts.sh"; O=(python3 "$S/order.py")
fresh() { export LEAD_DIR="$T/.lead" DISK_FLOOR_GB=0; cd "$T"; }; B="$S/box.sh"; K="$S/claim.sh"

card() { fresh
# 73: the page of 24 December as it was ordered and as it was briefed: function and words had an owner, the maker tested, the people were invented
W="An admin panel with a very good UI/UX, manage and produce from there, many workers"
out=$("${O[@]}" new panel page "$W" "data=P1 | invented people" function=P1 look=P1 words=P3 test=P1); code "the day's briefs do not make a card (scenario 73)" 1 $?
check "motion has no owner" "no owner for motion" "$out"; check "the maker is no tester" "the tester P1 also makes data, function, look" "$out"
check "invented data is named" "data is 'invent', not the user's own" "$out"; check "look on the side of function" "look and function have one owner" "$out"
check "the user's quality word waits for its mark (scenario 74)" '"very good" needs role' "$out"
out=$("${O[@]}" show panel next=17:25); code "the page is not ready" 1 $?; check "the address tells the truth" "Not ready, next at 17:25" "$(cat "$LEAD_DIR/orders/panel.html")"
out=$("${O[@]}" new site page "$W" "data=P1 | their own 14 records in db/, 'show mine' 16:52" function=P1 look=P2 motion=P2 words=P3 "place=P1 | local, they sign in" speed=P1 closed=P1 "money=none: nothing is bought" test=P4)
code "with every owner the start card is complete (scenario 73)" 0 $?; check "the marks wait for the head" "start card: complete.*" "$out"
"${O[@]}" check site full >/dev/null; code "full wants the head's part" 1 $?
C="$LEAD_DIR/orders/site.md"
python3 - "$C" <<'PY'
import sys; p = sys.argv[1]; s = open(p).read()
s = s.replace('- "very good": ', '- "very good": look | against Linear\'s issue list, linear.app | it is beautiful | P4 | fails when it is not')
for i, x in enumerate(("where are my own records", "this button does nothing", "it looks cheap", "the port is taken", "the sign-in needs them", "the list is empty"), 0):
    a, b = s.split("## Three ways", 1) if i > 2 else (s, "")
    s = a + "## Three ways" + b.replace(f"\n{i-2}. ", f"\n{i-2}. {x}", 1) if i > 2 else s.replace(f"\n{i+1}. ", f"\n{i+1}. {x}", 1)
open(p, "w").write(s)
PY
check "a mark without a command or a count is none (scenario 74)" '"very good" has no command and no count' "$("${O[@]}" check site full)"
sed -i.bak 's/it is beautiful | P4 | fails when it is not/5 readers side by side, unlabelled | P4 | fails under 4 of 5/' "$C"
"${O[@]}" check site full >/dev/null; code "a mark that can fail closes the card" 0 $?
echo v1 > "$T/build"; sed -i.bak "s#^build: #build: \`cat $T/build\`#" "$C"
"${O[@]}" proof site >/dev/null; P="$LEAD_DIR/orders/site.proof.md"
check "without a proof it is not ready (scenario 75)" "NOT READY.*the proof is by nobody" "$("${O[@]}" show site)"
fill() { printf 'by: %s\nbuild: %s\nopened: here, phone, signed in\ncontrols: %s\ndata seen: 14 of 14 records\nworks: list, search\nnot yet: %s\n\n## Answers to the three\n\n1. a\n2. b\n3. c\n\n## What the user will complain about first\n\n1. grey\n' "$1" "$2" "$3" "$4" > "$P"; }
fill P1 v1 "18 of 18" ""; check "a proof by a maker is none" "the proof is by P1, the tester is P4" "$("${O[@]}" show site)"
fill P4 v0 "18 of 18" ""; check "a proof of an older build is none" "of build v0, there is v1 now" "$("${O[@]}" show site)"
fill P4 v1 "17 of 18" ""; check "an open control is told" "controls are open and 'not yet' is empty" "$("${O[@]}" show site)"
fill P4 v1 "17 of 18" "export button"; out=$("${O[@]}" show site); code "tried by the tester on this build: ready (scenario 75)" 0 $?
check "what does not work yet comes along" "not yet: export button" "$out"; check "the page says ready" "class=ok>Ready.*export button" "$(tr -d '\n' < "$LEAD_DIR/orders/site.html")"
"${O[@]}" say site "and without faults" >/dev/null; check "later words want their mark too" '"without faults" has no pass mark' "$("${O[@]}" check site full)"
sed -i.bak 's/^build: .*/build: /' "$C"; check "without a build command nobody knows the build" "no build: .command" "$("${O[@]}" show site)"
}

runs() { fresh
# 76: inputs of two pictures, a date in the wrong form, a start that is not the real one
echo photo > a.png; echo crop > b.png; echo hem > places.json; echo skin > skin.json
"${O[@]}" made places.json b.png; "${O[@]}" made skin.json a.png; mkdir -p "$LEAD_DIR/runs"
run() { printf 'source: a.png\ninput: a.png\ninput: %s\nstart: %s\nreal: make a.png --say yes\nlate: %s\n%s\nwant: none: test\ncommit: none: test\nkept: none\n' "$1" "$2" "$3" "${4:-}" > "$LEAD_DIR/runs/R.run"; "${O[@]}" preflight R; }
late='[[ "2026-12-24" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]'
out=$(run places.json "make a.png --say yes" "$late"); code "an input of another picture: no start (scenario 76)" 1 $?; check "it names the picture" "places.json was made from another file: b.png, not a.png" "$out"
out=$(run skin.json "make a.png --say yes" '[[ "24 Dec 2026" =~ ^[0-9]{4}- ]] || { echo wants 2026-12-24; false; }'); check "a date in the wrong form is red at minute 0 (scenario 76)" "late check failed: .*wants 2026-12-24" "$out"
check "a start that differs needs its reason" "differs from the real use without a reason: --test" "$(run skin.json "make a.png --say yes --test" "$late")"
"${O[@]}" token R >/dev/null; code "no token after a refusal" 1 $?
out=$(run skin.json "make a.png --say yes --test" "$late" "differs: --test because nothing is bought"); code "one source, real words, a reason: may start" 0 $?
"${O[@]}" token R >/dev/null; code "the queue gets its token" 0 $?; echo other > skin.json; check "a changed input ends the token" "changed since the proof: skin.json" "$("${O[@]}" token R)"
echo x > new.json; check "an input nobody recorded is no input" "nobody recorded what it was made from" "$(run new.json "make a.png --say yes" "$late")"
}

versions() { fresh; echo photo > a.png; mkdir -p "$LEAD_DIR/runs"
# 85: the wrong version, a dropped switch, a silent fall back
mkdir co; git -C co init -q; echo 1 > co/f; git -C co add f; git -C co -c user.name=t -c user.email=t@t commit -qm 1; c=$(git -C co rev-parse --short HEAD)
printf 'SKIN=4k\nHAIR=grown\n' > sw.txt; echo mesh > mesh.obj
ver() { printf 'source: a.png\ninput: a.png\nstart: make a.png\nreal: make a.png\nlate: true\nwant: SKIN=4k\nwant: HAIR=%s\neffective: cat sw.txt\ncommit: %s in co\nkept: %s\n%s\n' "$1" "$2" "$3" "${4:-}" > "$LEAD_DIR/runs/V.run"; "${O[@]}" preflight V; }
out=$(ver strands "$c" none); code "a switch that did not arrive: no start (scenario 85)" 1 $?; check "both values are named" "switch HAIR: wanted strands, effective grown" "$out"
check "another commit: no start (scenario 85)" "commit: wanted 1234567, co stands at" "$(ver grown 1234567 none)"
"${O[@]}" made mesh.obj a.png 7654321; check "a stage kept from another commit (scenario 85)" "kept mesh.obj was made by commit 7654321" "$(ver grown "$c" mesh.obj)"
out=$(ver grown "$c" mesh.obj "differs: mesh.obj because its code is the same in both"); code "with its reason it may be kept" 0 $?
"${O[@]}" made mesh.obj a.png "$c"; ver grown "$c" mesh.obj >/dev/null; code "wanted is effective: may start (scenario 85)" 0 $?
out=$("${O[@]}" end V); code "a run as wanted ends clean" 0 $?; check "its end says so" "fell back: nothing recorded" "$out"
"${O[@]}" fell V "strands -> cap: no strands file"; out=$("${O[@]}" end V); code "a fall back is no clean end (scenario 85)" 1 $?; check "the end prints it" "FELL BACK [0-9:]{5} strands -> cap" "$out"
echo 'SKIN=1k' > sw.txt; check "a switch changed since the proof ends the token" "switch SKIN: wanted 4k, effective 1k" "$("${O[@]}" token V)"
printf 'SKIN=4k\nHAIR=grown\n' > sw.txt; echo 2 > co/f; check "an edit in the checkout ends it too" "co has uncommitted changes" "$("${O[@]}" token V)"
}

builds() { fresh; echo photo > a.png; mkdir -p "$LEAD_DIR/runs" src
# 2 January 2027: two solves ran with a plugin two minutes too old, and the program ignored the new switch without a word
bu() { printf 'source: a.png\ninput: a.png\nstart: m\nreal: m\nlate: true\ncommit: none: t\nkept: none\nwant: SOFT=24\neffective: echo SOFT=24\nbuilt: lib.so from src\n%b' "$1" > "$LEAD_DIR/runs/B.run"; "${O[@]}" preflight B; }
echo old > lib.so; touch -t 202701020052 lib.so; echo new > src/a.cpp; out=$(bu ""); code "a source newer than the build: no start" 1 $?; check "it is named" "src/a.cpp is newer than lib.so" "$out"
touch lib.so; touch -t 202701020052 src/a.cpp; bu "" >/dev/null; code "a build newer than its source may start" 0 $?
check "the end says when nobody looked" "NOT SHOWN that the program used the wanted values" "$("${O[@]}" end B)"
echo SOFT=0 > told; bu "reached: cat told\n" >/dev/null; out=$("${O[@]}" end B); code "a switch the program passed over is no clean end" 1 $?; check "both values are told" "wanted 24, the result was made with 0" "$out"
echo SOFT=24 > told; "${O[@]}" end B >/dev/null; code "a switch that arrived ends clean" 0 $?
echo other > lib.so; check "a build replaced in the run is told" "lib.so was replaced since the start" "$("${O[@]}" end B)"; check "and ends the token" "changed since the proof: .*lib.so" "$("${O[@]}" token B)"
check "a build that is not there is no build" "no such build or source" "$(bu "built: gone.so from src\n")"
}

lists() { fresh
# 78: lists, colleagues, claims
bash "$B" add G "cure the hem | 3 of 3"; bash "$B" add G "cut sleeves | 0.7 cm"
(bash "$B" next G A > "$T/1" & bash "$B" next G B > "$T/2" & wait); check "two takers get two pieces (scenario 78)" "^2$" "$(sort -u "$T/1" "$T/2" | grep -c '^yours: ')"
out=$(cd "$S" && bash box.sh next G A "hem done, 3 of 3"); check "finishing closes, reports and asks for the next" "no free piece" "$out"
check "the list says who finished" "^- \[x A [0-9:]+\] " "$(cat "$LEAD_DIR/lists/G.md")"; check "and the box has the line" "A: .*hem done, 3 of 3" "$(bash "$B" peek)"
bash "$B" add H one; bash "$B" add H two; bash "$B" next H A >/dev/null; out=$(bash "$B" next H A); check "without the text the first piece waits, a second is taken" "yours: two" "$out"
bash "$B" next H A "two done" >/dev/null; check "the text closes the piece taken last, the other stays open" "^- \[A [0-9:]+\] one - \[x A [0-9:]+\] two" "$(tr '\n' ' ' < "$LEAD_DIR/lists/H.md")"
bash "$B" add ANY "read the log"; check "an empty group list falls back on ANY (scenario 83)" "yours: read the log" "$(bash "$B" next G A)"
bash "$B" next G A "log read" >/dev/null; check "a piece of ANY is closed there" "^- \[x A [0-9:]+\] read the log" "$(cat "$LEAD_DIR/lists/ANY.md")"
bash "$B" to A B "your hem file moved to out/"; out=$(bash "$B" put A "going on"); check "a colleague's line comes with the next put (scenario 78)" "B \| your hem file moved" "$out"
nocheck "and only once" "hem file" "$(bash "$B" put A "still")"; bash "$B" to C LEAD "yes to X"; touch -t 200001010000 "$LEAD_DIR/inbox/to/C.md"
check "a line nobody reads is named to the lead" "! C has not read 1 line" "$(bash "$B")"
}

claims() { fresh
bash "$K" run editor -- sleep 2 & sleep 0.5; out=$(bash "$K" run editor -- echo two); code "the second is refused (scenario 78)" 75 $?; check "and told who holds it" "held by .*sleep 2" "$out"
wait; check "it is free when the job ends" "^free$" "$(bash "$K" run editor -- echo free)"
bash "$K" run gone -- sleep 30 & p=$!; sleep 0.4; pkill -P $p sleep; kill -9 $p 2>/dev/null; wait 2>/dev/null; check "a dead holder holds nothing" "^mine$" "$(bash "$K" run gone -- echo mine)"
bash "$K" hold host until=23:59 "lead: press"; bash "$K" run host -- true >/dev/null; code "a machine held before a press takes no job" 75 $?; bash "$K" free host; check "given back" "^$" "$(bash "$K")"
}

looks() { fresh
out=$(bash "$S/look.sh" local); check "one look: load, memory, disks" "^local: load .* of [0-9]+ \| memory .*free.*\| free: " "$out"; check "the look is a diary line" " LOOK local \| load" "$(cat "$LEAD_DIR/diary.md")"
mkdir up; printf '#!/bin/sh\n[ "$LC_ALL" = C ] && echo "load averages: 4.68 1.00 1.00" || echo "load averages: 4,68 1,00 1,00"\n' > up/uptime; chmod +x up/uptime
check "a comma in the load is no thousand" "load 4\.68 of" "$(PATH="$PWD/up:$PATH" LC_ALL=tr_TR.UTF-8 bash "$S/look.sh" local)"
# 1 January 2027: a machine that connects and then hangs
mkdir bin; printf '#!/bin/sh\nsleep 47.%s\n' $$ > bin/ssh; chmod +x bin/ssh; t0=$SECONDS; out=$(PATH="$PWD/bin:$PATH" LOOK_LIMIT=4 bash "$S/look.sh" hung local 2>&1); [[ $((SECONDS - t0)) -lt 20 ]] && ok "a machine that hangs does not hold the look" || bad "the look took $((SECONDS - t0)) s"
check "it is named" "^hung: no answer in 4 s$" "$out"; check "the others are told" "^local: load" "$out"; nocheck "nothing of it is left running" "." "$(pgrep -f "sleep 47.$$")"
}

claims2() { fresh
# 1 January: faults found by attack; every line fails on the scripts of 31 December
bash "$K" run ed -- sleep 5 & p=$!; sleep 0.5; c=$(pgrep -P $p); kill -9 $p; bash "$K" run ed -- true >/dev/null; r=$?
[[ $r == 75 ]] || ! kill -0 ${c:-$p} 2>/dev/null && ok "a killed holder never leaves its job running without the claim" || bad "two jobs hold one thing"; [[ -n "$c" ]] && kill $c; wait 2>/dev/null
mkdir "$T/slow"; printf '#!/bin/sh\nsleep 1\nexec /bin/%s "$@"\n' mv > "$T/slow/mv"; printf '#!/bin/sh\nsleep 1\nexec /bin/%s "$@"\n' rm > "$T/slow/rm"; chmod +x "$T"/slow/*
mkdir -p "$LEAD_DIR/claims/rc"; echo "$(hostname -s) 999999 0" > "$LEAD_DIR/claims/rc/by"; (PATH="$T/slow:$PATH" bash "$K" run rc -- sh -c "echo B; sleep 1" > "$T/rb") & sleep 0.3
bash "$K" run rc -- sh -c "echo A; sleep 2.5" > "$T/ra"; wait; code "two who find a dead claim: one gets it" 1 "$(cat "$T/ra" "$T/rb" | grep -cE '^[AB]$')"
mkdir "$LEAD_DIR/claims/half"; touch -t 202001010000 "$LEAD_DIR/claims/half"; check "a claim without a holder's name is dead after a minute" "^got$" "$(bash "$K" run half -- echo got)"
sleep 20 & q=$!; mkdir "$LEAD_DIR/claims/re"; echo "$(hostname -s) $q 0 Mon_Jan_1_00:00:00_2001" > "$LEAD_DIR/claims/re/by"; check "a pid given to another process holds nothing" "^got$" "$(bash "$K" run re -- echo got)"; kill $q
bash "$K" hold host3 until=24:00 x >/dev/null 2>&1; code "a time that is none is no hold" 2 $?
check "wait=08 is eight minutes" "^ran$" "$(bash "$K" run w8 wait=08 -- echo ran 2>&1)"
}

forms() { fresh; echo photo > a.png; mkdir -p "$LEAD_DIR/runs"
pf() { printf 'source: a.png\ninput: a.png\nlate: true\ncommit: none: t\n%b' "$1" > "$LEAD_DIR/runs/Z.run"; "${O[@]}" preflight Z; }; W4='want: none: t\nkept: none\n'
check "swapped values are a difference" "without a reason: [48]" "$(pf "${W4}start: m --w 4 --h 8\nreal: m --w 8 --h 4\n")"
check "a number inside the reason is no leave" "without a reason: 17$" "$(pf "${W4}start: m --height 17 --test\nreal: m --height 170\ndiffers: --test because it saves 170 credits\n")"
check "a misspelt line is not passed over" "line not understood: inputs: places.json" "$(pf "${W4}start: m\nreal: m\ninputs: places.json\n")"
check "a second commit line is not passed over" "commit stands 2 times" "$(pf "${W4}start: m\nreal: m\ncommit: 1234567 in /nowhere\n")"
echo z > nonehair.obj; check "a kept file called none... is checked" "nonehair.obj: nobody recorded" "$(pf 'want: none: t\nkept: nonehair.obj\nstart: m\nreal: m\n')"
echo SKIN=4k > sw.txt; G='want: SKIN=4k\nkept: none\nstart: m\nreal: m\n'; pf "${G}effective: cat sw.txt; cat >/dev/null\n" >/dev/null
check "a token does not eat the queue" "^2$" "$(printf 'Z\nZ\n' | while read -r r; do "${O[@]}" token "$r"; done | grep -c holds)"
(mkdir -p far; cd far; env -u LEAD_DIR GIT_CEILING_DIRECTORIES="$T" "${O[@]}" fell Z "strands -> cap" >/dev/null); code "a fall back that reaches no run is said" 2 $?
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do "${O[@]}" fell Z "s$i -> x" & done; wait; code "steps side by side lose no fall back" 12 "$(grep -c . "$LEAD_DIR/runs/Z.fell")"
"${O[@]}" fell Z $'a -> b: Traceback\nKeyError'; check "an error text of two lines is told" "FELL BACK .*Traceback KeyError" "$("${O[@]}" end Z 2>&1)"
rm "$LEAD_DIR/runs/Z.fell"; echo SKIN=1k > sw.txt; check "the end reads the switches, not the form" "NOT AS PROVEN switch SKIN: wanted 4k, effective 1k" "$("${O[@]}" end Z)"
}

preflights() { fresh
mkdir pg; git -C pg init -q -b master; git -C pg -c user.name=t -c user.email=t@t commit -q --allow-empty -m 1; git -C pg switch -qc feat; git -C pg -c user.name=t -c user.email=t@t commit -q --allow-empty -m 2; git -C pg switch -q master
(cd pg; exec bash "$S/preflight.sh" --hosts >/dev/null 2>&1) & p=$!; sleep 1; kill -9 $p 2>/dev/null && bad "--hosts without a name never ends" || ok "--hosts without a name ends"; wait 2>/dev/null
(cd pg && env -u LEAD_DIR bash "$S/preflight.sh" >/dev/null); [[ -e pg/.lead ]] && bad "preflight writes unasked" || ok "without --page preflight writes nothing"
(cd pg && env -u LEAD_DIR bash "$S/preflight.sh" --page >/dev/null); check "--page writes the headings of the state page" "^## Standing orders, word for word" "$(cat pg/.lead/START-HERE.md)"
check "and the checkout stays clean" "^0$" "$(git -C pg status --porcelain | grep -c lead)"
echo mine > pg/.lead/START-HERE.md; (cd pg && env -u LEAD_DIR bash "$S/preflight.sh" --page >/dev/null); check "and never over one that is there" "^mine$" "$(cat pg/.lead/START-HERE.md)"; rm -r pg/.lead
check "a repository on master shows its open branches" "^feat " "$(cd pg && bash "$S/preflight.sh")"
echo junk > pg/.git/index; check "a state that cannot be read is not clean" "^NOT READABLE" "$(cd pg && bash "$S/preflight.sh")"
}

for p in card runs versions builds lists claims looks claims2 forms preflights; do part $p; done
finish "all order tests passed"
