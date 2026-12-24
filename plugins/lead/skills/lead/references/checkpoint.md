# Checkpoint: acting on the tick

`lead.py tick` is the checkpoint: git, worktrees, logs, jobs, sessions, locks, queue, budget and capacity in one call,
one line per active worker, changed or flagged lines only (`--all` for every line). It replaces the hand-run `git log`,
`ls`, `tail`, `ps`, `ssh` loops. Run it first on every wake, and at least every 30 minutes while workers run. Give each
row what the tick should watch when you add it: `watch=log:<path>;proc:<full command-line pattern>` (on the worker's
host when `wt=host:path`), or `cmd:<command>` for a non-POSIX host (one line of output is kept), or `watch=none`; a
running row without `watch=` is refused. Without a declared job the tick still finds one: a process whose working
directory is in the row's worktree (not the session's own helpers), a command line naming the worktree, a `screen`
named after the row id or branch ("job alive (found: ...)").

Thresholds (`SILENT_MIN` 45, `DIRTY_MIN` 60, `BIG_LINES` 100, `TRACKER_MIN` 120, `CRITIC_MIN` 120, `DIRECTION_MIN` 60, `IMPROVE_MIN` 240, environment
variables) are policy [R], not calibrated. The tick logs every flag's rise and fall to `events.log` (`flag+ <row> <KIND>`,
`flag- <row> <KIND>`): a flag that rises and clears with no lead action between is a false one; re-set a threshold from
that count, with its date and n.

## Flags and the answer (in the worker's session, in this turn)

| Flag | Answer |
| --- | --- |
| `QUESTION "..."` | the worker stopped on a question or an offer. Decide what is the lead's (method, order, scope, variant, time box, lock) and say why in one line; the user gets only what is reserved (`surfaces.md`, "Questions up, answers down"), listed once with `lead.py decide` - or, when the worker stops until the user answers, `lead.py ask` (`USER FIRST`) - and the worker is told what to do meanwhile. Never leave it idle on a question. |
| `USER FIRST N (Mm) "..."` | a worker is stopped until the user answers (`lead.py ask`). The reply's first paragraph, alone: the session link, what it waits on, the exact words to type there. Every wake, until `lead.py done ask N`. Never folded into a status line, a table or the end of a message. |
| `REPORT DONE...` / `BLOCKED` / `NEEDS_CONTEXT` | `DONE`, `DONE_WITH_CONCERNS`: review (`review-merge.md`). `NEEDS_CONTEXT`: send the fact or file now. `BLOCKED`: a user decision -> park the task (`lead.py set X status=parked`, `decide`) and ask; a lock -> schedule it; a broken plan -> re-plan. |
| `IDLE "..."` | idle, no live job (declared or found), no report: it announced work and stopped, or waits on someone. "One-line status now: done, blocked on, or new ETA", or give it the work it waits for. |
| `SILENT Nm` | no commit for 45 min, the session not working and no job alive (declared or found): "one-line status now". |
| `DIRTY Nm` | the oldest uncommitted change to a tracked file is over an hour old: "commit and push now". |
| `JOB DEAD` | its job is gone: ask what happened, re-plan if needed. |
| `BIG N unread weighted lines` | lines changed since the row's last `lead.py review` (or its base), risk paths x2 (the state's `risk` globs, `init --risk`; default shaders and kernels), docs x0; raised when over 100 and grown since the last tick. Read the hunks of the named file before accepting any number it produces (every shader, kernel, concurrency or data-format hunk before its switch goes on by default), then `lead.py review <id>`. |
| `UNREVIEWED +N commits` | the branch moved after its review: `lead.py review <id>` again before any gate or merge. |
| `STATUS unknown` | a row's status is free text: the tick cannot see it. Set a valid status; the text goes in `next=`. |
| `DRIFT` / `OVERLAP` | the later branch stops at a commit and waits for the earlier merge, or moves the change; re-wave if needed. |
| `ETA passed` | status and a new ETA, or re-plan. An investigation past its timebox gets no extension: stop the hunt, ship the fix or workaround; the hunt becomes a follow-up only if the root cause would change the fix. |
| `TRACKER Nm` | a running task's tracker task has had no comment for 2 h: comment what is true now (step, number with its label, ETA after `date`), then `lead.py tracked ID` (`tracker.md`). |
| `TRACKER no task` / `TRACKER still open` | create the missing task now and link it / comment the result and complete it, then `lead.py tracked ID closed` (`tracker.md`). |
| `MODEL` | the session runs another model or effort than its row: fix the row or the session. |
| `CRITIC none` / `DIRECTION none` / `PIPELINE none` / `SPEED none` / `QUALITY none` | two or more workers (or a loop) run without that critic's SESSION: start it now ("Standing critics"); a row of that kind that is planned, has no session or is unknown to the app is named. `CRITIC <id> quiet Nm` / `DIRECTION <id> quiet Nm`: send it the newest results for a round. |
| `PENDING STARTS` | a user turn: start them now, first thing (`lead.py started X session=...`). A notification turn: leave them queued and propose them as cards. |
| `MACHINE host N % busy` | a declared machine has room: give it work in this turn ("Nothing stands still"). Held free on purpose (a timed run, its owner): `lead.py machines` without it, until then. |
| `HANDOFF` | the plan is at 90 % or more and the files for the next account are missing or old: refresh both in this turn (`state.md`). |
| `WAITING` | the worker is idle while its own job runs: a second task now, recorded as `second=`; `second=none` when the job ends in minutes. |
| `CAPACITY` | start the backlog arm now, unasked; memory- or GPU-bound arms get an explicit gate in the brief ("compile only after the cook ends and memory >= N"). |
| `DISK host:path N GB free < 50` | free space on that volume in this turn, in the order of `machines.md` (Disk floor); start no job that writes there before it is back above the floor. |
| `USAGE` line | the tick's reminder, not a flag: read the plan's weekly limit (`get_usage`) if the last read is a few hours old; above the pace line (100 / days left, % per day) cut as in SKILL.md "Talk and tokens". |
| `BUDGET` | 80 %: cut the optional tracks, one line. 100 %: start nothing new, ask. With `budget usd=` the percent is today's API-list dollars of the rows' and the lead's sessions (`lead.py budget` lists them); without it, start points, which count starts, not tokens. |
| `CLEANUP` | a merged or dropped worker's session was archived by the user (or is gone): remove its worktree if one is left, after checking it has nothing uncommitted or unpushed. The lead never archives a worker's session itself; a finished worker's session stays open so the user can continue there. Rows started by another lead close themselves, logged `archived (unreachable)`; `lead.py lead local_...` names this lead when the tick runs outside its session. |
| `FINISHED` | an idle worker's last message says its work is done ("I am done", "işim bitti") while its row is still running or planned and no job of its lives: record the result, set the row `merged` (or `dropped` when nothing lands) and tell the worker to stop its background jobs - in this turn, unasked. Its session and worktree stay for the user. |
| lock `OVERDUE` | hand the lock on or extend it with a reason. |

A worker that starts its own subagents, reviewers or workflows (against the preface) is told to stop them; the lead
reviews. A worker waiting on its own long job (a run, a build, a cook) whose job is alive gets work that does not need the
result: the next step's code, the scoring script, the doc, the hand-over notes. A finished worker is reviewed, merged
and given its next task or closed. The user must never be the one who notices an idle worker.

## Criticise, do not only check

For every number a worker reports: which tool, data, views and seed; like for like with its baseline; inside run-to-run
noise; measured or estimated; gate met in substance or only in its letter; does the doc claim more than the table shows.
Read the code behind the number, not the comment above it. Send the challenge while the worker still runs; "gate met"
without an answered challenge is not accepted. One `lead.py note` per checkpoint that changed something.

## The critic session

The measurement critic ("Standing critics" below) is started with the first workers of every run with two or more; this
section is what it does (brief: `brief-template.md`, "Critic"; class `design`, the one critic class). A second measurement critic
pays only when three or more workers run jobs longer than an hour, or two checkpoints in a row found a method error the
lead had missed [R policy: when a second critic pays has not been measured]. It reads
commits, diffs, logs and last messages every ~10 minutes, keeps `CRITIC-LOG.md`, and has the lead's authority for
corrections, method answers, "commit now" and stopping a plainly wrong run; never for tasks, scope, boxes, gates,
locks, merges or the user's decisions. Tell every worker it exists. Two rounds in a row with no finding pause its rounds until the next result; its session stays.
The lead still reads each diff before a merge.

## Nothing stands still

The user should never have to ask why workers wait or a machine is idle. Before a wake's turn ends, three questions:

1. **Who waits on a job?** A suite, a render or a build runs without its worker. Give the worker a second task in the same
   message that starts the job: other files, or reading, measuring, writing. Record it (`set <id> second=<task>`).
2. **Which machine is free?** Work fitted to it, longest unattended run first: suites and walks on the next tip, builds for
   its platform (few compile jobs when memory is short), frozen rounds, renders. A machine that failed a job for lack
   of memory gets the same job smaller, not no job.
   **A full line is not a busy machine.** Read the load, not the places: cores in use of cores there are, free RAM, swap,
   GPU, on EVERY machine, at least hourly and each time the user speaks of machines. Places taken by one-core jobs while
   the cores idle and others wait: more places for such jobs, with RAM, swap and CPU as the gate and an end date.
   One machine over its cores while another idles: the next jobs go to the idle one (private data stays where it is).
   A job that only waits for another one's name, or runs on an older commit than the tip, is stopped by its owner.
   Each machine has a written line of work for hours, so that no worker's pause empties it.
3. **What has the next phase that needs nothing from this one?** Start it now, on its own files, behind the first phase.

Fast is not the same as many: when the plan's limit is the narrow place, prefer long machine runs and short reports to more
workers, and tell the user the figure and what it does to the date. A machine whose owner needs it, the RAM and disk floors
and a run that must be timed on a calm machine stay as they are.

## Blocked on a slot

Every ready arm waits for the same scarce resource and the machine's CPU is free. Waiting is the last choice. In the
same turn start what applies, as read-only subagents (`lead.py pick read` or `docs` class) or as paper work for the idle
workers, each under the profile's light-job limit (no model load, no GPU, no editor):

- **Critic**, when a result just missed its target or disagrees with a published number: an agent that did not
  produce it checks the measurement first (protocol, masks, alignment, units), then the pipeline, and returns ranked
  causes with file:line and the cheapest test for each. Give it the artefacts, never your own explanation.
- **Research**, when the same wall stood for two rounds: one agent per wall, briefed with the measured numbers and the
  list of what is already refuted, so it returns only new candidates, each with its smallest test.
- **Pre-mortem** of the queue: each idle worker writes its run's prediction, the result that ends its line, and the
  inputs it needs from another worker, so the slot is not spent finding a missing file.
- **Deep check of the goal**: when the target is far (5x or more) and several shortcuts failed, the lead states the
  per-unit budget, the measured floor and the gap in one table, says plainly whether the target is reachable under the
  current gate, and lists the options that are the user's decision with their cost.

Reports go to a file; the lead reads the summary, sends each finding to the worker that owns the code, and adds the
tests to the queue. Stop when a round returns nothing new: two empty rounds end it until a new result arrives. The
slot's order and the one-heavy-job rule do not change; none of this starts a second heavy job.

## Run until the goal

The user gave an end ("until morning", "until the take is under an hour", "until it plays on the device") and said to
work autonomously. When the user leaves the length to the lead ("stay in the loop", "you decide how long"), the lead
sets the end itself - the goal's measure met, or a stated time - and records it: `lead.py loop "<goal>" until=HH:MM
measure="<unit>"`. The tick then shows the loop, flags `LOOP END` once the time passes and `CRITIC none` while no
standing measurement critic session runs, `DIRECTION none` while no direction critic session runs ("Standing critics"). Then at every wake, after the tick:

1. **Measure the goal**, in its own unit, from the newest result on disk; keep one line of it in the state
   (`lead.py note`). No new number since the last wake and nothing running toward one is a stall, not a quiet tick.
2. **Keep the queue non-empty**: for each scarce resource one job runs and at least one is prepared behind it, with
   its command, prediction and the result that ends its line. A finished job's slot is handed on in the same turn.
3. **Open the next line when one closes**: a refuted idea is replaced, not mourned. Take the next candidate from the
   research report; with none left, start a research or critic round ("Blocked on a slot"); start a new worker
   session when a line needs its own code and no idle worker owns that area.
4. **Challenge the plan** once per few hours: what would a sceptic say the biggest waste of this night was? Reorder
   the queue by expected gain per slot-minute, and say so in one line.
5. **Wake cadence** follows the shortest running job, never over 30 minutes while the goal is unmet; a timed wake is
   always armed before the turn ends.
6. **What it does not change**: permissions, the one-heavy-job rule, the token budget's 100 % stop, and the user's
   decisions - those are collected in one list (`lead.py decide`) for the user's return, with the work that does not
   depend on them carried on.

The morning report is the goal's measure before and after, what was tried with its number, what is running, and the
decision list.

## Standing critics

Every run with two or more workers, and every "run until the goal" run, has five critics beside the work for the whole
run, each as its OWN SESSION, class `design`, started in the same turn as the first workers:

| Critic | Brief | Row | Round | Asks | Sends to |
| --- | --- | --- | --- | --- | --- |
| measurement | `brief-template.md` "Critic" | `critic=1` | every new result, at least every 2 h (`CRITIC_MIN`) | is the claim's number real (below) | the owning worker, with the lead's authority |
| direction | `brief-template.md` "Direction critic" | `direction=1` | every 60 min (`DIRECTION_MIN`) | is each worker on the most valuable path toward the goal, with sound reasoning; how does it work (hand steps, waiting, double work) | the lead only, a ranked list and keep / smaller / stop per worker |
| pipeline | `brief-template.md` "Pipeline critic" | `pipeline=1` | one plan in 75 min, then when a full run stops or ends (`IMPROVE_MIN`) | what still needs a hand, where does it stop without need or go on without right, which check is missing | the lead, one document |
| speed | `brief-template.md` "Speed critic" | `speed=1` | the same | where does the time go, what shortens the critical path, how do many run in series | the lead, one document |
| quality | `brief-template.md` "Quality critic" | `quality=1` | the same | which few general changes make every result better; what do others do | the lead, one document |

The last three (the owner, 2026-12-24: "always") criticise the PRODUCT, not the workers: read-only, each ends in a dated
plan of at most two pages in the project's `docs/plans/` with a ranked table (finding, n of m cases, change, effort,
risk, proof) and names at most three changes worth doing in this run. They build nothing before the lead's word. The
lead rules on each item in the turn it arrives.

Record each `lead.py add <id> session=local_... status=running critic=1 watch=none` (or its own key). A subagent
round counts as none. Where the surface cannot start a session (a turn begun by a notification or by another
session), `lead.py queue` it; the first user turn flushes it first. Where no turn can start any session (Remote Control
refusals, a CLI with no session tools and no logged-in `claude`), they stay queued, the flags stay, and the one line
that tells the user how to get real sessions names the critics. Each critic's flag on the tick clears only
for a running row of that kind with a session id the app knows; a `planned` row, a row without a session, or a critic
quiet past its threshold keeps it. Never silence a flag with a row: start the session. No critic produced the
results it judges; each gets the artefacts (files, logs, diffs, numbers, transcripts), never the lead's explanation.

**The direction critic** is read-only. Every 60 minutes it reads each worker's transcript (`list_events`,
`get_session`), branch and notes and asks, per worker: is this the most valuable path toward the goal; is the
reasoning sound; is it stuck in small arms with no decision, looping, idle or past its ETA; does it duplicate another
worker; does it spend effort on the wrong lever; does another worker's finding (a shared cause, a fix, a refuted idea)
give it a link it misses. It sends the lead one ranked list (finding, evidence, the decision it recommends). The lead
decides each item in that turn and relays it to the worker; a rejected item gets one line with the reason.

**The measurement critic**:

- **A round starts** on every new result toward the goal, on every refuted line, and at least every two hours of the
  run (`CRITIC_MIN`, 120 by default, flags a quieter critic). One round, one question: "why is this number not better, and what is the cheapest test that proves it?"
- **Order inside a round**: the measurement (protocol, masks, units, alignment, n), then the inputs, then the
  algorithm, then the plan itself (what did this run waste, which queued job has the lowest gain per slot-minute).
- **It returns** ranked causes with evidence type (measured / read in code / from a paper / inferred), the fix for
  each, its expected gain and its smallest test - written to a dated report file, summary of at most 30 lines.
- **The lead acts in the same turn**: each finding goes to the worker that owns the code, the tests enter the queue by
  gain per slot-minute, and the plan file is updated. A finding the lead rejects is answered in one line with the
  reason; it is not dropped silently.
- **It also improves the method**: every third round asks what the best published or known approach would do
  differently here (the research agent's job folded in), so the run does not only polish its first design.
- **Cost guard**: a round is light (no model load, no GPU, no editor). Two rounds in a row with nothing new pause the
  critic until the next result; the token budget's 80 % line stops new rounds.
