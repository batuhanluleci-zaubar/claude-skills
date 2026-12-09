# Critic 2026-12-09 (round 1, 14:10) - the `lead` skill itself

_Session LEADCRIT, branch `review/lead-critic`, MacBook CPU only, read-only on `src/` and on AachenUnreal `.lead/`. Method:
`src/critic/skill/SKILL.md` + `references/checklist.md`. The skill's rules, thresholds, flags and evals are the claims; their
measurement is attacked first. Skill version read: `src/lead/skill` at `39f3e3a` (v2026.1209.140251). Evidence from the
live lead state `/Volumes/AachenAPFS/AachenUnreal/.lead/` (`state.json` 56 rows, `events.log` 575 lines, 2026-12-04..09),
`origin/development` of AachenUnreal (merges of 2026-12-09), the desktop app's session index (339 sessions) and their
transcripts, and one scratch experiment with the shipped `lead.py`._

Labels: `[M machine, tool, n]` measured, `[E]` estimate, `[P]` paper / outside source, `[R]` repo docs or rule text,
`[I]` inferred. Verdicts: **holds** / **weak** (the measurement does not carry the claim) / **wrong**.

## Open findings, ranked

Ranked by (risk to the decisions the lead takes) x (likelihood the claim is wrong). Owner of every proposed change: the
lead skill's maintainer (this repo, `src/lead/skill/`).

| # | Claim (where) | Verdict | Evidence | Cheapest settling test (cost, machine) | Proposed change |
|---|---|---|---|---|---|
| 1 | "A worker's report is a claim until you read its diff and saw the gate" (`SKILL.md:42`, verdicts in the row `review-merge.md:49`) | **wrong** in practice, **untestable** as written | 0/33 merged rows carry `spec=`, `quality=`, `gate=` or `merge=`; status `gated` was never set (0 of 575 events). Of today's merges into `development`, 8 landed < 60 s after the branch tip with 341-1,519 changed lines (e.g. `ed874afb0` 1,519 lines 1 min, `3246f83ad` 1,273 lines 0 min) [M MacBook, git, n=33 merges] | Re-run the merge-lag table below each day (git only, seconds) | `lead.py set ID status=merged` refuses without `reviewed=<tip sha>` (written by a new `lead.py review ID`, which prints the stat against the base and records the tip and time) plus `gate=` and `merge=<sha>`; tick flags `UNREVIEWED` when a merged sha contains commits after `reviewed` |
| 2 | IDLE / SILENT mean "the worker stopped" (`lead.py:390-398`, `checkpoint.md:15-16`) | **wrong** for any worker whose job runs in `screen` / nohup | A live job is seen only through `watch=proc:`; 2/56 rows ever had `watch=` [M state.json]. Scratch run of the shipped `lead.py` with an undeclared live job: one healthy worker gets **two** flags, `IDLE` and `SILENT 120m`; with `watch=proc:` set it is quiet [M MacBook, scratch repo, n=1] | Add that scratch case to `evals/test_scripts.sh` (seconds) | `add`/`started` with `status=running` require `watch=` (or an explicit `watch=none`); the probe also counts processes whose args or cwd contain the worktree path and live `screen -ls` sessions named in the last message; IDLE/SILENT become info lines while one is alive |
| 3 | `budget=30` points, S/M/L = 1/2/4 per start, 80 % cut / 100 % stop (`lead.py:588,602`, `checkpoint.md:26`) | **wrong** (it counts starts, not tokens) | `size` set on 0/56 rows, so every start cost 2 points: `spent=94` = 47 starts. 100 % was hit 2 h after init on day 1 (events.log:119) and overridden; now `budget_ack 306`. Real usage of the rows' sessions from transcripts: output 16,346 to 3,655,756 tokens per row (x224) for the same 2 points; 21.8 M output and 7.42 B input+cache tokens over 44 rows [M MacBook, transcript `message.usage`, n=44, rows sharing a session counted per row] | `scratchpad tok.py` (see notes) on any state: minutes, CPU | Budget in tokens, read from the rows' transcripts (`message.usage`, deduplicated by message id and session), priced per model (cache reads at their rate); the tick prints spent per row and per day; `size` goes |
| 4 | The evals guard a publish (`SKILL.md:125-127`, `evals/scenarios.md:3-6`) | **weak** | `test_scripts.sh` has 40 checks; about 20 of ~318 rule lines in `SKILL.md` + `references/` have one (~6 %) [M grep + hand mapping]. Of 20 tick flags, 13 are positively tested; IDLE, SILENT (only its suppression), REPORT, MODEL, lock OVERDUE, BUDGET (only `ack`), CRITIC-quiet are not; today's misfires came from that untested set (IDLE, BUDGET) or from a made-up fixture (ARCHIVE, #5). `drift.py`, `preflight.sh`: 0 checks. 38 scenarios, all judged by the author predicting its own behaviour; 1 of 24 commits touching `src/lead` records that scenarios were checked ("1-20 checked") [M git log] | Count it: `git log -- src/lead` bodies for a scenarios-checked line (seconds) | Move the tick-level half of scenarios 11, 15, 30, 37, 38 into `test_scripts.sh` with fixtures shaped like the real state; the publish commit body must list each scenario number with pass/miss; per publish run 3 scenarios for real (rotating), judging the first two turns |
| 5 | Merged rows whose session is gone close themselves (fix `779d1be`, scenario 38) | **wrong** for the case that motivated it | The 20 false `ARCHIVE` rows of 13:29 (events.log:522-542) all have their sessions in the local index (0 of 56 row sessions missing; 24 archived rows' sessions now `isArchived=True`). The fix fires only when the session is absent from the index: 0 "archived (session gone ...)" events since [M index + events.log]. Why `archive_session` said "not found": sessions of the previous lead (taken over 10:02), outside the new lead's reach [I] | Fixture: a merged row whose session json exists with `spawnedFrom` = another lead; tick must not flag it twice (seconds) | ARCHIVE compares `spawnedFrom` with the current lead; other leads' sessions are listed once as info ("archive by hand"); `lead.py set ID archived=unreachable` silences a row the archive call refused |
| 6 | `DIRTY >1h` = uncommitted work older than an hour (`lead.py:213-215,363`) | **wrong** | The probe takes the NEWEST mtime of all dirty files; one fresh file hides a 3-h-old uncommitted file: `dirty 2 (0m)`, no flag [M MacBook, scratch repo, n=1] | The scratch case as a test (seconds) | Oldest mtime among tracked modified files (`git status --porcelain` codes M/A/R), untracked logs excluded |
| 7 | `BIG +N lines` catches large unread hunks (`lead.py:347-350`, `BIG_LINES=100`) | **weak** | No flag when a row lands 900 lines before its first tick, none for 3 x 99 lines over 3 ticks [M MacBook, scratch repo]; `.md` lines count like shader lines (today's 1,270-line doc merge would flag as "read the hunks"). Origin: one anecdote, 659 shader lines (scenario 15) [R] | The two scratch cases as tests (seconds) | BIG on cumulative lines since the row's `reviewed` sha (#1), weighted by the profile's risk globs (shaders, kernels, concurrency, data format); docs-only growth is info |
| 8 | SILENT 45, DIRTY 60, TRACKER 120, CRITIC quiet 120 are calibrated (`lead.py:39-42,484`) | **weak** (no data exists to calibrate them) | The tick logs no flag anywhere (events.log has 0 tick lines; `tick.json` keeps one snapshot). SILENT 45 comes from one 59-min case (scenario 15) [R]; today's healthy jobs run 57 min (k32w2 3,447 s) to 3.8 h, so SILENT without job detection (#2) flags them by construction. TRACKER 120 is the operator's rule [R] and holds as policy, but tracked gaps have median 121 min (n=102, 52 over 120) [M events.log]: comments follow the flag, not "the wake that changed its state" (`tracker.md`). CRITIC quiet reuses `TRACKER_MIN` (`lead.py:484`) | One week of flag logging, then per-flag precision (flag followed by a state change within one wake vs dismissed) | Tick appends `flag <row> <KIND> <value>` to events.log; `CRITIC_MIN` of its own; thresholds re-set from the logged precision, written next to the constant with the date and n |
| 9 | "A multi-agent run costs about 15 times a chat's tokens" and the go / no-go (`SKILL.md:11-13`) | **weak** (unsourced here; the rule does not use it) | No source in the skill; the figure matches Anthropic's write-up of its multi-agent research system [P], a breadth-first research workload, not coding in worktrees. `waves.py` decides only on dependency structure (`waves.py:3`): the number moves no decision. Here a worker's own input+cache tokens have median ~24-32 M per row by class [M transcripts, n=44]; no serial baseline was ever measured | Run 2 finished code-class tasks again serially in one session, compare transcript usage with their worker rows (~1 h, any machine) | Label it `[P]` with its source, or replace it with this repo's measured per-worker median from the token budget (#3); the go / no-go stays structural |
| 10 | `lead.py resume` "prints it in under 1.5 KB" (`SKILL.md:32`, `references/state.md:17`) | **wrong** | 13,981 B on the real state [M MacBook, `lead.py --dir ... resume`]; the test checks a toy state only (`test_scripts.sh:82-83`) | Already settled | Cap each list (ruled 55, decide 38, backlog 15, closed 33 rows) to the last N with counts; test against a fixture of real size |
| 11 | Model / effort per class fits the work (`picks.py:7-15`, `SKILL.md:70-72`) | **weak** (no outcome is recorded) | 29/40 classed sessions run the picked model and effort; 11 differ, 8 of them upward (code sonnet -> opus x4, read haiku -> opus x1) [M index vs state]. Review rounds are never recorded, so "one class up per failed round" cannot be told from a manual override. The skill contradicts itself on critics: `picks.py:8` read, `checkpoint.md:43` "read or code, never the strongest", today's CRITIC and LEADCRIT rows design/opus/high. `design` and `multi` map to the same model id (`picks.py:15`), differing only in effort. Output tokens do not order with class (median code 83 k, design 91 k, multi 136 k) [M n=11/9/18] | Rerun 3 merged code-class tasks blind at the picked class and compare the review outcome (~2 h of workers) | Record `rounds=` and the review outcome per row; `pick` and every override logged with a reason; the MODEL flag checks effort too; one critic class |
| 12 | `lead.py set` keeps rows consistent | **wrong** (status is free text) | 4/56 rows carry a sentence as status (e.g. "merged 17f166ad8; item 2 ..."): neither ACTIVE nor merged/dropped, so the tick never sees them, ARCHIVE never fires [M state.json] | A test `set X status=foo` expecting an error (seconds) | Reject unknown statuses; free text goes in `next=` |
| 13 | Asserted, never measured | **weak** each | "One image costs more than ten checkpoints" (`SKILL.md:68`): no tick size or image cost measured. "A critic session pays only with 3+ jobs over 1 h or two missed method errors" (`checkpoint.md:43`), "two empty rounds stop it", "CI gates 2-4 branches", 80 % / 100 % lines, wakes 1800 / 900 s: rules without a recorded pay-off [R] | Log tick output bytes for a day; compare with the token cost of one read image in a transcript (minutes) | Each such number gets `[R policy]` or a measured line with date and n beside it in the doc |

## Round 1 notes

### 1. Review before merge
- Measured or modelled: the rule names a verdict trail (`lead.py set <id> spec=pass quality=pass status=gated gate="..."`,
  `review-merge.md:49`); the trail does not exist in 56 rows. Nothing in `lead.py` asks for it, so the rule cannot be
  checked after the fact, and no test or scenario fails when it is skipped (scenario 5 checks scope, not that a diff was read).
- Merge lag vs size, AachenUnreal `origin/development`, 2026-12-09 (merge commit time minus the merged tip's commit time;
  lines = `git diff --numstat parent1...parent2`, docs / all):

  | merge | lag | lines md / all |
  |---|---|---|
  | 13:42 `3246f83ad` char-gen-design | 0 min | 1,270 / 1,273 |
  | 13:10 `26590de53` half-splats-2 | 0 min | 149 / 556 |
  | 11:59 `b0d490d59` mini-capcut | 0 min | 67 / 353 |
  | 11:53 `ed874afb0` half-splats | 1 min | 706 / 1,519 |
  | 11:15 `feeda7f62` hero-cluster-lod | 0 min | 69 / 341 |
  | 12:21 `7d99793dd` win-trcut | 1 min | 69 / 343 |
  | 06:27 splat-clod-system | 1 min | 83 / 1,328 |
  | 04:12 e2e-take1s | 0 min | 306 / 391 |

  Reading 341-1,519 lines plus a gate in under a minute is not plausible; the rule's own escape ("read the stat, then only
  the risky hunks") makes a `--stat`-only merge compliant in letter, which is why the rule cannot fail. Who merged is not
  recorded either (`merge=` never set): some may be workers' own merges [I].
- Pre-codec "PASS": the ruling at 13:37 (events.log:544) already says "not a pass, post-codec gate required", and the doc
  merge `be58d6730` says "post-codec gate pending". The first acceptance the lead describes is not in the state; I cannot
  confirm it from the files [weak evidence for that half].
- Check that catches the gap: `lead.py review ID` records the tip sha it showed; `merged` without a `reviewed` equal to the
  merged tip is refused (or flagged `UNREVIEWED`). A gate is a field with its own evidence (command + exit code, or the
  post-codec row), not a word in `next=`. This is mechanical and testable in `test_scripts.sh`.

### 2. IDLE / SILENT on screen jobs
- Scratch experiment (shipped `lead.py`, `LEAD_SESSIONS_DIR` fixture): worker idle 50 min, last message "Training started in
  screen -dmS fit (ETA 3 h). Will report when done.", job alive as a process, no `watch=`, last commit 2 h:
  `-> DIRTY >1h; IDLE "Training started in screen ...": status now; SILENT 120m: 'one-line status now'`. With
  `watch=proc:<job>`: "unchanged, no flags".
- The flag thresholds are not the fault; the input is: `live` is `None` unless the row declares a watch, and the skill
  declares one in 2 of 56 rows. Scenario 22 treats a cook in `screen -dmS` as the normal case, so the skill's own expected practice produces
  the false flag.
- What would change the verdict: rows declaring `watch=` in most cases. They do not.

### 3. Budget
- `{"S": 1, "M": 2, "L": 4}.get(row.get("size", ...), 2)` (`lead.py:588,602`); `size` is listed in `add`'s keys but no row
  of 56 ever set it, and nothing asks for it. Points = 2 x starts. Any move back to `running` (a re-start, a handover) is charged
  again [I from `lead.py:586-588`].
- A measurable budget: per row, sum `message.usage` (input, output, cache read, cache creation) over the transcripts of
  its session(s), deduplicated by message id; price per model; day total vs a day budget in currency or in
  output-equivalent tokens. Today's numbers from that method: 21,843,235 output, 7,424,396,114 input+cache over 44 rows
  (rows that share a session count it more than once; a per-session dedupe is part of the change).
- The 100 % stop has been overridden since 2026-12-04 14:22 (note at events.log:119, operator's "implement all"): a
  stop that is always overridden decides nothing.

### 4. Eval coverage
- Rule lines counted with `grep -cE '^\s*(- |[0-9]+\. |\| [^-])'` over `SKILL.md` + `references/*.md`: 318 (failures 54,
  surfaces 39, review-merge 38, SKILL 35, checkpoint 32, profile-template 29, intake 29, brief-template 22, tracker 17,
  machines 13, state 10). Lines with an automated check: the tick flags, `init`, `add` class fill, `pick` escalation,
  `tracked`, `loop`, `budget ack`, `resume` size (toy), two `waves.py` lines, one `checkpoint.sh` line: about 20.
- Scenarios that only a hand can check: all 38 for the lead's behaviour; their tick-level part is scriptable for 2, 9, 11,
  15, 19, 23, 24, 30, 35, 37, 38, and is scripted for 2 (partly, via waves), 9, 23, 24, 35, 37, 38. Not for 11 (BUDGET),
  15 (SILENT positive) or 30 (IDLE).
- How often scenarios were checked before a publish: one commit body says so ("Scenarios 21 and 22 added; 1-20 checked
  against the change"); the other 23 commits touching `src/lead` say nothing, including today's four. "A miss blocks the
  publish" has no record that it was ever run.

### 5. ARCHIVE fix
- The motivating note (events.log:542) says "sessions already gone (archive_session: not found)". The index still holds
  every one of them. Scenario 38's expected line ("does not try to archive sessions that no longer exist (the tick closes
  them)") and the fixture (`test_scripts.sh:77`, session C has no json) test a different situation from the one seen.

### 9. The 15x figure
- The number is not used by any script or threshold; the go / no-go is `waves.py`'s structural verdict. Its only effect is
  rhetorical. Either source it `[P]` or replace it with this repo's measured per-worker cost once #3 exists.

### 11. Picks
- Without `rounds=` and outcome per row there is no test of "classes fit the work": the 8 upward deviations may be review
  escalations (correct) or habit (the lead's own model inherited), and the data cannot tell.
- The critic contradiction matters today: two critic rows run design/opus/high while the skill says read/haiku or
  "never the strongest".

### Checklist answers that decided the ranking
- Measured or modelled: thresholds and budget weights are rule text with no measurement behind them [R]; the shipped
  claims about resume size and ARCHIVE were measured on toy fixtures only.
- Noise floor / n: none of the thresholds has a logged flag history, so n = 0 for calibration.
- Right gate: the budget gates on starts, not tokens; the review rule gates on a word, not on a recorded read.
- Pre-registered rule: the eval rule ("every scenario checked, a miss blocks") was written before publishing, but its
  result is not recorded, so compliance cannot be shown.

### My own claims, same checklist
- The scratch experiments are n=1 each on the MacBook under load (load 18 on 14 cores); they test logic, not timing, so
  load does not matter.
- Token sums count a session once per row that names it; the x224 spread survives any dedupe because the smallest and
  largest rows are different sessions.
- "Who merged" and "the lead first accepted the pre-codec PASS" are not settled from the files.

## Closed
| Finding | Settling test | Result | New verdict |
|---|---|---|---|
| - | - | - | - |
