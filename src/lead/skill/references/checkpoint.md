# Checkpoint: acting on the tick

`lead.py tick` (changed or flagged lines; `--all`: every line): first on every wake, at least every 30 minutes while workers run,
instead of hand-run `git log`, `ls`, `ps`, `ssh`; what it misses is added to it. `watch=` on a row:
`log:<path>;proc:<full command-line pattern>` (on the worker's host when `wt=host:path`), `cmd:<command>` for a non-POSIX host, or
`none`. It also finds undeclared jobs of the worktree and a `screen` named after the row.

Thresholds (`SILENT_MIN` and the others at the top of `lead.py`) are policy. Re-set one only from a count of `flag+` / `flag-` pairs in
`events.log`, those without a lead action (false) against those acted on, with date and n next to the constant.

## Flags and the answer (in the worker's session, in this turn)

| Flag | Answer |
| --- | --- |
| `USER FIRST` | a worker waits for the user: the first paragraph of every reply, alone, until `lead.py done ask N` |
| `ORDER` | `order.md`; name the owner or the reason in that turn |
| `QUESTION` | decide what is the lead's (method, order, scope, variant, time box, lock), why in one line. Reserved for the user: `lead.py decide`; the worker stops on it: `lead.py ask` |
| `REPORT` | `DONE`: review (`review-merge.md`). `NEEDS_CONTEXT`: send the fact or file now, same session. `BLOCKED`: a user decision: park it, `decide`, the rest goes on; a lock: schedule it; a broken plan: re-plan |
| `FINISHED` | record the result, close the row (`merged`, or `dropped` when nothing lands), have it stop its jobs. Session and worktree stay |
| `IDLE` | "one-line status now: done, blocked on, or new ETA", or give it the work |
| `SILENT` | "one-line status now" |
| `DIRTY` | "commit and push now" |
| `JOB DEAD` | ask what happened; re-plan if needed |
| `BIG` | read the named file's hunks before accepting any number it produces, and every shader, kernel, concurrency or data-format hunk; then `lead.py review <id>` |
| `UNREVIEWED` | `lead.py review <id>` again before any gate or merge |
| `STATUS unknown` | set one of the eight statuses; the text goes in `next=` |
| `DRIFT` / `OVERLAP` | the later branch stops at a commit and waits for the earlier merge, or moves the change; never merge with both open |
| `ETA passed` | status and a new ETA, or re-plan. A hunt past its timebox gets none: ship the workaround; a follow-up only if the root cause would change the fix |
| `TRACKER` | comment, create or complete the task, then `lead.py tracked` (`tracker.md`) |
| `MODEL` | session and row differ in model or effort: fix one |
| `CRITIC` / `DIRECTION` / `PIPELINE` / `SPEED` / `QUALITY` | `none`: start that session now (`critics.md`); `quiet Nm`: send it the newest results |
| `PENDING STARTS` | a user turn: start them first (`lead.py started X session=...`); any other: leave them queued, propose cards |
| `MACHINE` | give it work in this turn; held free on purpose: `lead.py machines` without it, until then |
| `WAITING` | a second task now, recorded `second=`; `second=none` when its job ends in minutes |
| `CAPACITY` | start the backlog arm now, unasked; a memory- or GPU-bound one with a gate in its brief ("only after the cook ends and memory >= N") |
| `DISK` | free it in this turn (`machines.md`); no job writes there before |
| `HANDOFF` | refresh both files for the next account now (`state.md`) |
| `USAGE` | read `get_usage`, `lead.py usage PCT`; above the pace, cut as SKILL.md says |
| `BUDGET` | 80 %: cut the optional tracks, one line to the user. 100 %: start nothing new, ask; `lead.py budget ack` once. Without `budget usd=` it counts starts, not tokens |
| `CLEANUP` | remove its worktree once nothing in it is uncommitted or unpushed. Rows of another lead close themselves (`unreachable`) |
| `LOOP END` | report the measure before and after and stop, or set a new end |
| lock `OVERDUE` | hand it on, or extend it with a reason |

A worker that starts its own reviewers, workflows or more subagents than its brief allows is told to stop them; the lead reviews.

## Criticise, do not only check

Every number a worker reports: which tool, data, seed; like for like; inside the noise; measured or estimated; does the text claim
more than the table. Read the code behind it, not its comment. "Gate met" without an answered challenge is not accepted.

## Nothing stands still

Before a wake's turn ends:

1. **Who waits on a job?** Give a second task in the message that starts the job.
2. **Which machine is free?** **A full line is not a busy machine**: read cores in use, RAM, swap and GPU of EVERY machine in one
   call, hourly and whenever the user speaks of machines. Longest unattended run first: suites, builds, renders. One-core jobs hold all
   places while cores idle: more places, gated by RAM, swap and CPU, with an end date. One machine over its cores: the next jobs go to
   an idle one (private data stays). A job on an older commit is stopped by its owner. Each machine has a written line of work for hours.
3. **What does the next phase have that needs nothing from this one?** Start it on its own files, behind the first.

When the plan's limit is the narrow place: long machine runs, short reports, no new workers; tell the user figure, pace and new date.
A machine its owner needs, RAM and disk floors and a timed run stay as they are.

## Blocked on a slot

Every ready arm waits for one scarce resource and CPU is free: in the same turn start read-only work (no model load, GPU or editor),
as `read` or `docs` subagents or paper work for idle workers. The slot order stays; no second heavy job.

- **Critic** on a result that missed its target, by somebody who did not produce it: the measurement first, then the pipeline.
- **Research** on a wall that stood two rounds: one agent per wall, with the numbers and what is refuted; only new candidates.
- **Pre-mortem**: each idle worker writes its run's prediction, the result that ends its line, the inputs it lacks.
- **Deep check** when the target is 5x or more away: can this gate be reached at all; the user's options with their cost.

Findings go to the owning worker, tests into the queue. Two empty rounds end it.

## Run until the goal

The user gave an end, or left the length to the lead, who then sets it: `lead.py loop "<goal>" until=HH:MM measure="<unit>"`. At every
wake, after the tick:

1. **Measure the goal** from the newest result; one `lead.py note`. No new number and nothing running toward one is a stall.
2. **Keep the queue full**: per scarce resource one job runs and one is prepared, with prediction and the result that ends its line.
3. **Open the next line when one closes**: the research report's next candidate, else a research or critic round, else a new worker.
4. **Challenge the plan** every few hours: the biggest waste so far; reorder by gain per slot-minute.
5. **A wake is always armed**, never over 30 minutes. Permissions, one heavy job at a time and the budget stop stay.
