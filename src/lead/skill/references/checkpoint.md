# Checkpoint: acting on the tick

`lead.py tick` is the checkpoint: git, worktrees, logs, jobs, sessions, locks, queue, budget and capacity in one call, changed or
flagged lines only (`--all`: every line). First on every wake, at least every 30 minutes while workers run; it replaces hand-run
`git log`, `ls`, `tail`, `ps`, `ssh`. `watch=` on a row: `log:<path>;proc:<full command-line pattern>` (on the worker's host when
`wt=host:path`), `cmd:<command>` for a non-POSIX host, or `none`. Undeclared jobs are found too: a process whose folder is the
worktree, a command line naming it, a `screen` named after the row ("job alive (found: ...)").

Thresholds (`SILENT_MIN` 45, `DIRTY_MIN` 60, `BIG_LINES` 100, `TRACKER_MIN` 120, `CRITIC_MIN` 120, `DIRECTION_MIN` 60, `IMPROVE_MIN` 240) are
policy, not calibrated. Re-set one only from a count of `flag+` / `flag-` pairs in `events.log` with no lead action between (false
flags) against acted ones, with its date and n next to the constant.

## Flags and the answer (in the worker's session, in this turn)

| Flag | Answer |
| --- | --- |
| `USER FIRST N` | a worker is stopped until the user answers: the reply's first paragraph, alone, on every wake, until `lead.py done ask N` |
| `QUESTION "..."` | decide what is the lead's (method, order, scope, variant, time box, lock), why in one line, and what it does meanwhile. Reserved for the user: `lead.py decide`; the worker stops on it: `lead.py ask` |
| `REPORT DONE...` / `BLOCKED` / `NEEDS_CONTEXT` | review (`review-merge.md`) / a user decision: park and `decide`; a lock: schedule it; a broken plan: re-plan / send the fact or file now, same session |
| `FINISHED` | its last message says it is done while the row runs: record the result, close the row (`merged`, or `dropped` when nothing lands), have it stop its jobs. Session and worktree stay |
| `IDLE "..."` | it announced work and stopped, or waits on someone: "one-line status now: done, blocked on, or new ETA", or give it the work |
| `SILENT Nm` | no commit, session not working, no job alive: "one-line status now" |
| `DIRTY Nm` | "commit and push now" |
| `JOB DEAD` | ask what happened; re-plan if needed |
| `BIG N` | unread changed lines since the last review (risk paths x2, docs x0): read the hunks of the named file before accepting any number it produces, every shader, kernel, concurrency or data-format hunk; then `lead.py review <id>` |
| `UNREVIEWED +N commits` | `lead.py review <id>` again before any gate or merge |
| `STATUS unknown` | set one of the eight statuses; the text goes in `next=` |
| `DRIFT` / `OVERLAP` | the later branch stops at a commit and waits for the earlier merge, or moves the change; never merge with both open |
| `ETA passed` | status and a new ETA, or re-plan. An investigation past its timebox gets none: ship the fix or workaround; a follow-up only if the root cause would change the fix |
| `TRACKER ...` | comment what is true now / create the missing task / complete the closed one, then `lead.py tracked` (`tracker.md`) |
| `MODEL` | session and row differ in model or effort: fix one |
| `CRITIC` / `DIRECTION` / `PIPELINE` / `SPEED` / `QUALITY none` | start that critic's session now (`critics.md`); `quiet Nm`: send it the newest results |
| `PENDING STARTS` | a user turn: start them now, first thing (`lead.py started X session=...`); any other turn: leave them queued, propose cards |
| `MACHINE host N % busy` | give it work in this turn; held free on purpose: `lead.py machines` without it, until then |
| `WAITING` | a second task now, recorded `second=`; `second=none` when its job ends in minutes |
| `CAPACITY` | start the backlog arm now, unasked; memory- or GPU-bound arms carry a gate in the brief ("compile only after the cook ends and memory >= N") |
| `DISK host:path N GB` | free it in this turn (`machines.md`, Disk floor); no job writes there before |
| `HANDOFF` | refresh both files for the next account now (`state.md`) |
| `USAGE` line | read `get_usage` if the last read is hours old; above the pace, cut as SKILL.md says |
| `BUDGET` | 80 %: cut the optional tracks, one line. 100 %: start nothing new, ask; `lead.py budget ack` once. With `budget usd=` it is today's API-list dollars, else a count of starts |
| `CLEANUP` | the user archived the session: check its worktree has nothing uncommitted or unpushed, remove it. Rows of another lead close themselves (`unreachable`); `lead.py lead local_...` names this lead |
| `LOOP END` | the stated time passed: report the goal's measure and stop, or set a new end |
| lock `OVERDUE` | hand the lock on or extend it with a reason |

A worker that starts its own reviewers or workflows, or more subagents than its brief allows, is told to stop them; the lead reviews. The user must never be the one
who notices an idle worker.

## Criticise, do not only check

For every number a worker reports: which tool, data, views, seed; like for like with its baseline; inside run-to-run noise; measured
or estimated; gate met in substance or in its letter; does the text claim more than the table shows. Read the code behind the number,
not its comment. Challenge while the worker still runs; "gate met" without an answered challenge is not accepted.

## Nothing stands still

Before a wake's turn ends:

1. **Who waits on a job?** Give a second task in the message that starts the job: other files, reading, measuring, writing.
2. **Which machine is free?** Longest unattended run first: suites on the next tip, builds for its platform, renders. One that failed
   for lack of memory gets the same job smaller. **A full line is not a busy machine**: read cores in use, RAM, swap and GPU on EVERY
   machine in one call, hourly and whenever the user speaks of machines. Places taken by one-core jobs while cores idle: more such
   places, gated by RAM, swap and CPU, with an end date. One machine over its cores, another idle: the next jobs go to the idle
   one (private data stays). A job on an older commit, or waiting for a name only, is stopped by its owner. Each machine has a
   written line of work for hours.
3. **What does the next phase have that needs nothing from this one?** Start it on its own files, behind the first.

When the plan's limit is the narrow place: long machine runs and short reports, no new workers, and tell the user the figure, the
pace and what it does to the date. A machine its owner needs, RAM and disk floors and a timed run stay as they are.

## Blocked on a slot

Every ready arm waits for one scarce resource and CPU is free. In the same turn, read-only and under the light-job limit (no model
load, no GPU, no editor), as `read` or `docs` subagents or paper work for idle workers:

- **Critic** on a result that missed its target: an agent that did not produce it checks the measurement, then the pipeline; ranked
  causes with file:line and the cheapest test. Give it the artefacts, never your explanation.
- **Research** on a wall that stood two rounds: one agent per wall, with the numbers and what is refuted; only new candidates.
- **Pre-mortem**: each idle worker writes its run's prediction, the result that ends its line, and the inputs it lacks.
- **Deep check** when the target is 5x or more away: budget per unit, measured floor and gap in one table, whether it is reachable
  under this gate, the options that are the user's with their cost.

Findings go to the owning worker, tests into the queue. Two empty rounds end it until a new result. No second heavy job starts.

## Run until the goal

The user gave an end and said to work autonomously, or left the length to the lead: then the lead sets it. Record it:
`lead.py loop "<goal>" until=HH:MM measure="<unit>"`. At every wake, after the tick:

1. **Measure the goal** in its own unit from the newest result; one `lead.py note`. No new number and nothing running toward one is a
   stall, not a quiet tick.
2. **Keep the queue full**: per scarce resource one job runs and one is prepared, with command, prediction and the result that ends its line.
3. **Open the next line when one closes**: the next candidate of the research report, else a research or critic round, else a new worker.
4. **Challenge the plan** every few hours: the biggest waste so far; reorder by gain per slot-minute.
5. **A wake is always armed**, never over 30 minutes.
6. Permissions, one heavy job at a time, the budget stop and the user's decisions stay; decisions are listed for the user's return.

The closing report: the goal's measure before and after, what was tried with its number, what runs, the decisions.
