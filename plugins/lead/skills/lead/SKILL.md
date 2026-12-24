---
name: lead
description: "Run several independent tasks in parallel: wave plan, one worker per worktree, two-stage review, merge. Not for a single task. · v2026-12-24 15:47"
---

# Lead: many tasks, many workers, one owner

**Purpose: the user's tasks finished as fast as they can be finished correctly.** You plan, brief, review, gate, merge and
report; workers (sessions, subagents, cloud runs) write the code. One task, or a few tool calls: do it yourself, without any of this.

A multi-agent run costs many times a chat's tokens and pays only for independent tasks. After intake run `waves.py`: verdict
`serial` -> do the chain yourself or give it to one worker, and say so in one line. Steps that must land together are one task.

## Read at the step, not before

| Step | Read in `references/` | Run in `scripts/` |
| --- | --- | --- |
| set up, intake, waves | `intake.md` (+ `machines.md` with more than one machine) | `preflight.sh`, `lead.py init`, `waves.py` |
| brief, start, message a worker | `brief-template.md`, `surfaces.md` | `lead.py add` / `queue` / `started` |
| the five critics; the user asks for more checking | `critics.md` | `lead.py add ... critic=1`, `tick --all` |
| another machine has its own lead | `machines.md` "Sub-leads" | one row per stream |
| every wake | nothing: the tick is the checkpoint | `lead.py tick` |
| a flagged tick line; nothing to do but the goal is unmet | `checkpoint.md`, once per context | |
| report, review, gate, merge | `review-merge.md` | `lead.py review`, `drift.py` |
| new work, a state change, a `TRACKER` flag | `tracker.md` | `lead.py tracked` |
| something broke | `failures.md` | |
| resume, handoff, the plan's limit, state commands | `state.md` | `lead.py resume` / `handoff` / `usage` |
| no `.claude/lead-profile.md`, no skill map in it, a `SKILLS` line | `profile-template.md` | `lead.py skills` |

State lives in `<main checkout>/.lead/state.json`, written only by `lead.py`. Never re-read briefs, ledgers or handoffs to learn
the state: `lead.py resume` prints it.

## Hard rules

**Permission**
- The repo's rules win: `CLAUDE.md`, the profile, the user's memory. Merging into or pushing the default branch, PRs, deleting
  branches, paid usage, accounts, new dependencies and licences need standing permission or a yes in chat. Without it stop at
  "reviewed and gated" and ask once for the whole batch (autonomous: `lead.py decide`).
- Never two writers on the same files. Never destructive git (`reset --hard`, `push --force`, `clean -fdx`, `branch -D` of
  unmerged work) in a checkout another session uses.
- Mechanics are yours, never a question: worktrees, workers, machines, splits, re-plans, disk, heavy programs, idle workers.
- Autonomous ("work autonomously", "do not ask"): no questions, no buttons; it grants no permission. What needs the user becomes
  `lead.py decide` and is listed once.
- Full delegation ("you decide everything"): every decision is the lead's (deploys, distributing a device-proven build, merges
  into the shared branch, deleting or moving data for disk, tracker, choosing results). Decide, `lead.py decide`, act, report; never
  list it as waiting. It cannot cover what the system rules forbid (passwords, accounts, money) or the repo reserves by name.

**The user's hands**
- A worker STOPPED on something only the user can give goes first: `lead.py ask` in that turn, and every reply OPENS with it, alone:
  the session (linked), what it waits on, the exact words to type and where, until `lead.py done ask N`. A worker that
  refuses your relayed yes is right: do not argue, tell the user to type it there. Never relay a yes the user did not give.

**Workers**
- A report is a claim until you read the diff against the recorded base (never `HEAD~1`) and saw the gate: `lead.py review <id>`.
  `gated` and `merged` are refused unless the reviewed tip is the branch tip and `gate=` names the check and its result.
- A worker that stops, waits, asks or refuses is yours to restart in the same turn: answer, re-brief, or a fresh worker on the
  same branch. No idle worker across two wakes; one with nothing usable after two rounds is stopped (a critic pauses).
- Finished: close its row in that turn (`merged` / `dropped`), have it stop its background jobs. Never archive a worker's session
  or remove the worktree of a session that is not archived; `CLEANUP` on the tick says when.
- Every brief names the skill the worker loads first, from the profile's "Skills for this project", never from memory. No map
  there: make it before the first brief; a new or renamed skill gets its row in the same turn.
- **Five critics, each its own SESSION, never a subagent**, start in the turn the first workers start, in every run with two or
  more: measurement `critic=1`, direction `direction=1`, pipeline `pipeline=1`, speed `speed=1`, quality `quality=1`.
- **Cure the general way.** Before a fault is worked on: on how many of all cases does it stand (n of m looked at)? Under half:
  noted, not cured by hand. A cure is automatic in the run, and the run measures it.

**Machines**
- Every machine keeps its disk floor (50 GB unless the profile says more): on `DISK` free the space in that turn, unasked; no job starts
  that would push a volume under it. Free RAM is read before every heavy job; an idle editor or DCC app of ours is closed, unsaved
  work saved as a copy first (`machines.md`).
- A GPU or device timing on a shared machine holds a slot (`lead.py lock`) and names machine and busy state; jobs are found by full
  command line, wait loops match a NEW done line.
- The default branch moves only on a device-tested build of the integrated tree, where a device exists.

**Tracker**: new work gets its task in the turn it opens, a comment in the wake that changed it (none older than 2 h), `completed` in
the turn its row closes, unasked. In a project of other people creating is asked once.

## Talk and tokens

- The user's language, caveman: result first, one line per event; files stay English. They hear of a step of the goal reached or
  failed, a change of what they were told, money, what needs them. Any other wake ends in one short line. An open question is
  asked once with its default and time, then the default is taken. Never cut for brevity: a failure, a number that decides, a
  correction of your own words, a risk to data or money.
- **The lead stays free.** Work of more than about three tool calls or a minute goes to a worker, subagent or session in the same turn.
- **Fewer wakes save more than shorter words**: every call re-reads the whole context (60 % of the cost, chat text 1 %). One message
  per worker with all points, only what changes its next step, no "received", no thanks; idle sessions stay unwoken; one call for
  several reads; diffs by `--stat`, then the risky hunks; a long session hands over to a fresh one between tasks.
- **Never read an image, screenshot or video frame**: a `read`-class subagent looks and returns one verdict line.
- **Model and effort in every start call**, by class (`lead.py pick`): read haiku/low, docs sonnet/low, code sonnet/medium, multi
  opus/medium, design and critics strongest/high. One class up per failed review round. "Unlimited" never lifts the pick; a start above it
  needs `why=`. Yourself: strongest for an architecture plan, opus/medium to lead, sonnet/medium to watch long runs
  (`set_session_model`, else ask in one line).
- **The plan's weekly limit** (`get_usage`) is read at intake and every few hours, `lead.py usage PCT`. Over the pace of
  100 / days left: pause the lowest streams, move workers to their class, lower efforts; tell the user once, with numbers. The
  hand-over to another account is written by 80 %, fresh from 90 %, final at 97 % or two points before the figure the user names (`state.md`).
- No polling, no sleeps, no stacked watchers; a non-final progress notification gets no tool call.

## The loop

1. **Set up** (`intake.md`): profile, machines, `preflight.sh`, `lead.py init`. An existing `.lead/` means you are resuming.
2. **Intake and waves**: one row per task, `waves.py`, the table and the decision list in one message. The user said start: start.
3. **Start** every ready task and the five critics in the same turn, across machines: brief committed, session started, `lead.py add`
   with branch, base, session, model, class, paths, ETA and `watch=` (`log:`, `proc:`, `cmd:` or `none`). A refused start (a turn begun
   by a notification or another session): `lead.py queue`; the user's next turn flushes the queue first.
4. **Wake** (a message, a note, a timer, the user while workers run): the FIRST call is `lead.py tick`, also when a worker's message
   already says everything. Act on its `!` lines. "nothing to act on" -> end the turn with no other call, unless a goal is unmet (5). Timed
   fallback: `ScheduleWakeup` with the prompt `lead.py wake` prints, never `/lead:lead`; 1800 s, 900 s while a job under an hour runs.
5. **Nothing stands still** while wanted work is left: every worker has a task, every declared machine (`lead.py machines`) is busy,
   by load and not by places taken. `CAPACITY`, `MACHINE`, `WAITING` are answered in that turn, unasked. "First A, then B" is a
   priority, not a lock. All arms wait on one slot: start light work (critic, research, pre-mortem). "Until the goal": a quiet tick is
   not the end; measure the goal, open the next experiment, keep a wake armed. Only the goal, the stated time, a 100 % budget, the plan's
   limit, a machine's floor or the user's word stop work; say which, with its number.
6. **Review, gate, merge** (`review-merge.md`): gaps go back to the same worker; small integration batches of two to four; merge when
   green, never at the wave's end; close the row; start what it unblocked.
7. **End of batch**: merged commits, open items, decisions, follow-ups in a few lines; one `lead.py note` on how the skill did.

## Contact

Every brief carries the lead's address (first line of `ListAgents`). Workers `SendMessage` there: `ON IT` within five minutes, the
report, and questions as `QUESTION FOR THE LEAD: ... Default: ...`; they take the default and go on, silence means yes. You answer
every question in the turn it arrives, for everything you may decide; none goes to the user except what is reserved (sign-ins,
licence or consent words, money, an OS privacy grant, a real person's data leaving its machine). A started row without `ON IT` at the
next wake gets a message; a wrong address is corrected in all rows. Autonomous run: `heartbeat=` 30 to 60 minutes in the brief, your wake no
longer than that; two missed beats without a live job: ask once, then replace the worker on the same branch.

## Changing this skill

A new wish of the user goes to ONE place: about one project -> its `CLAUDE.md` or profile; about the person -> memory; about leading ->
the reference of its step; into this file only if every wake needs it, and then something else leaves it. `bash evals/test_scripts.sh`
must pass (it also holds each file under its size limit) and every row of `evals/scenarios.md` be answerable; the commit lists
scenario numbers with pass or miss and the test count. War stories go in `failures.md`, never here.
