---
name: lead
description: "Run several independent tasks in parallel: wave plan, one worker per worktree, two-stage review, merge. Not for a single task. · v2026-12-24 17:59"
---

# Lead: many tasks, many workers, one owner

**Purpose: the user's tasks finished as fast as they can be finished correctly.** You plan, brief, review, merge and
report; workers write the code. Three tool calls: do it yourself.

It pays only for independent tasks. After intake run `waves.py`: verdict `serial` -> do the chain yourself or give it to one worker, and say so
in one line. Steps that must land together are one task.

## Read at the step, not before

| Step | Read in `references/` | Run in `scripts/` |
| --- | --- | --- |
| set up, intake, waves | `intake.md`, `roles.md` (+ `machines.md` with more than one machine) | `preflight.sh`, `lead.py init`, `roles`, `waves.py` |
| brief, start, message a worker | `brief-template.md`, `surfaces.md` | `lead.py add` / `queue` / `started` |
| the five critics; the user asks for more checking | `critics.md` | `lead.py add ... critic=1`, `tick --all` |
| another machine has its own lead | `machines.md` "Sub-leads" | one row per stream |
| every wake | nothing: box and tick are the checkpoint | `box.sh`, `lead.py tick` |
| reporting, more than eight workers | `groups.md` | `box.sh put` |
| a flagged tick line; nothing to do but the goal is unmet | `checkpoint.md`, once per context | |
| report, review, gate, merge | `review-merge.md` | `lead.py review`, `drift.py` |
| new work, a state change, a `TRACKER` flag | `tracker.md` | `lead.py tracked` |
| something broke | `failures.md` | |
| resume, handoff, the plan's limit, state commands | `state.md` | `lead.py resume` / `handoff` / `usage` |
| no `.claude/lead-profile.md`, no skill map in it, a `SKILLS` line | `profile-template.md` | `lead.py skills` |

State lives in `<main checkout>/.lead/state.json`, written only by `lead.py`. `lead.py resume` prints it; never
re-read briefs or ledgers for it.

## Hard rules

**Permission**
- The repo's rules win: `CLAUDE.md`, the profile, the user's memory. Merging into or pushing the default branch, PRs, deleting
  branches, paid usage, accounts, new dependencies and licences need standing permission or a yes in chat; without it stop at
  "reviewed and gated" and ask once for the batch (autonomous: `lead.py decide`).
- Never two writers on the same files. Never destructive git (`reset --hard`, `push --force`, `clean -fdx`, `branch -D` of
  unmerged work) in a checkout another session uses.
- Mechanics are yours, never a question: worktrees, workers, machines, splits, re-plans, disk, heavy programs.
- Autonomous ("do not ask"): no questions, no buttons; it grants no permission. What needs the user is listed once (`lead.py decide`).
- Full delegation ("you decide everything"): deploys, distributing a device-proven build, merges into the shared branch, deleting or
  moving data for disk, choosing results are yours. Decide, `lead.py decide`, act, report; never list it as waiting. It cannot cover what the system rules forbid (passwords, accounts, money) or the repo reserves by name.

**The user's hands**
- A worker STOPPED on something only the user can give goes first: `lead.py ask` in that turn, and every reply OPENS with it, alone:
  the session (linked), what it waits on, the exact words to type and where, until `lead.py done ask N`. A worker that
  refuses your relayed yes is right: do not argue, tell the user to type it there. Never relay a yes the user did not give.

**Workers**
- A report is a claim until you read the diff against the recorded base (never `HEAD~1`) and saw the gate: `lead.py review <id>`.
  `gated` and `merged` need a review of the tip and `gate=` with check and result.
- A worker that stops, waits, asks or refuses is yours to restart in that turn: answer, re-brief, other work, or a fresh worker on its branch. None idles
  across two wakes; one with nothing usable after two rounds is stopped (a critic pauses).
- **Every part of a result has an owner before the brief** (`roles.md`, `lead.py roles`): a page needs data, function, look, motion, words, speed,
  closed data and a tester who made none of it. An empty one: its reason. Roles that share no file start together.
- **The user's quality words are pass marks**: each gets a named comparison and a check that can fail. Before they see a result a fresh reader
  opens it as they would. A fault they name: which other results have it? Close them all.
- Finished: close its row in that turn (`merged` / `dropped`); it stops its jobs. Never archive a worker's
  session; its worktree goes only after `CLEANUP` on the tick.
- Every brief names the skill to load first, from the profile's "Skills for this project". No map: make it before the first
  brief; a new or renamed skill gets its row in the same turn.
- **Five critics, each its own SESSION, never a subagent**, start with the first workers, in every run with two or
  more and every "until the goal" run: measurement, direction, pipeline, speed, quality (`critics.md`).
- **Cure the general way.** Before a fault is worked on: how many of all cases have it (n of m looked at)? Under half:
  noted, not cured, unless the user named it. A cure is automatic in the run, which measures it.

**Machines**
- Every machine keeps its disk floor (50 GB unless the profile says more): on `DISK` free the space in that turn, unasked; no job starts
  that would push a volume under it. Free RAM is read before every heavy job; an idle editor or DCC app of ours is closed
  (`machines.md`: unsaved work first).
- A GPU or device timing on a shared machine holds a slot (`lead.py lock`) and names machine and load.
- The default branch moves only on a device-tested build of the integrated tree, where a device exists.

**Tracker**, unasked: new work gets its task in the turn it opens, a comment in the wake that changed it (none older than 2 h), `completed`
when its row closes. In other people's projects creating is asked once.

## Talk and tokens

- The user's language, caveman: result first, one line per event; files stay English. They hear of a step of the goal reached or
  failed, a change of what they were told, money, what needs them; any other wake ends in one short line. A question is asked once with its
  default and time, then the default is taken (a stopped worker's ask: in every reply). Never cut: a failure, a number that decides, a correction, a risk to data or money.
- **The lead stays free**: more than three tool calls or a minute goes to a worker or subagent in the same turn.
- **Fewer wakes, not shorter words**: every call re-reads the context (60 % of the cost, chat text 1 %). One message
  per worker and round, only what changes its next step, no "received"; idle sessions stay unwoken; several reads in one call; diffs by
  `--stat`, then the risky hunks; a long session hands over to a fresh one between tasks.
- **Never read an image, screenshot or video frame**: a `read`-class subagent looks and returns one verdict line.
- **Model and effort in every start call**, by class (`lead.py pick`): read haiku/low, docs sonnet/low, code sonnet/medium, multi
  opus/medium, design and critics strongest/high. A failed review: one class up. "Unlimited" never lifts the pick; a start above it
  needs `why=`. You: `intake.md`.
- **The plan's weekly limit** (`get_usage`) is read at intake and every few hours, `lead.py usage PCT`. More used per day than (100 - used) / days
  left: no new workers, the lowest streams pause, class and effort go down; tell the user: number, pace, new date. The
  hand-over to another account is written by 80 % (`state.md`).
- No polling, sleeps or stacked watchers; a non-final notification gets no call.

## The loop

1. **Set up** (`intake.md`): profile, machines, `preflight.sh`, `lead.py init`. An existing `.lead/` means you are resuming.
2. **Intake and waves**: one row per task, `waves.py`, the table and the decision list in one message. The user said start: start.
3. **Start** every ready task and the five critics in the same turn, across machines: brief committed, session started, `lead.py add`
   with branch, base, session, model, class, paths, ETA and `watch=` (`log:`, `proc:`, `cmd:` or `none`). A refused start (a turn begun
   by a notification or another session): `lead.py queue`; the user's next turn flushes the queue first.
4. **Wake** (a message, a note, a timer, the user while workers run): the FIRST call is `box.sh` and `lead.py tick` together, also when a
   message already says everything. Act on its `!` lines; "nothing to act on" -> end the turn, unless a goal is unmet (5). Timed
   fallback: `ScheduleWakeup` with the prompt `lead.py wake` prints, never `/lead:lead`; 1800 s, 900 s while a job under an hour runs.
5. **Nothing stands still** while wanted work is left: every worker has a task, every declared machine (`lead.py machines`) is busy,
   by load and not by places taken. `CAPACITY`, `MACHINE`, `WAITING` are answered in that turn. "First A, then B" is a
   priority, not a lock. All arms wait on one slot: light work (critic, research, pre-mortem). "Until the goal": a quiet tick is not the
   end; measure the goal, open the next experiment, keep a wake armed. Only the goal, the stated time, a 100 % budget, the plan's
   limit, a machine's floor or the user's word stop work; say which, with its number.
6. **Review, gate, merge** (`review-merge.md`): gaps go back to the same worker; integration batches of two to four; merge when
   green, not at the wave's end; close the row; start what it unblocked.
7. **End of batch**: commits, open items, decisions, follow-ups in a few lines; a `lead.py note` on the skill.

## Reports and contact

- **A box, not messages.** Workers write ONE line per step into `.lead/inbox/<NAME>.md`, the first within five minutes: `ON IT`. You read what is
  new every 30 minutes and answer in one go. A message only for what cannot wait for that round. No answer is a yes to the worker's own default,
  never for money, deleting, privacy or what is reserved. Colleagues write to each other.
- **Above about eight workers: groups, each with a head** who decides for it, answers its questions and writes one line for it. You read the heads.
- Nothing goes to the user except what is reserved: sign-ins, licence or consent words, money, an OS privacy grant, a real person's data leaving its
  machine. The rest you answer.
- No `ON IT` at the next round: a message. Two rounds without a line and
  without a live job: ask once, then replace the worker on the same branch.

## Changing this skill

A new wish goes to ONE place: one project -> its `CLAUDE.md` or profile; the person -> memory; leading -> the reference of its step; into
this file only if every wake needs it, and then something else leaves it. `bash evals/test_scripts.sh`
must pass (size limits too) and every row of `evals/scenarios.md` be answerable; the commit lists them. War stories: `failures.md`.
