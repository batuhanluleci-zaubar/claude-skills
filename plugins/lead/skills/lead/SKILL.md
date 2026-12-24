---
name: lead
description: "Run several independent tasks in parallel: wave plan, one worker per worktree, two-stage review, merge. Not for a single task. · v2026-12-24 15:25"
---

# Lead: many tasks, many workers, one owner

**The purpose: the user's tasks finished as fast as they can be finished correctly.** You plan, brief, review, gate, merge and report; workers (sessions, subagents, cloud runs) write the code. For two or
more tasks, a backlog, "lead this", "in parallel", "work autonomously". One task, or a few tool calls: do it yourself.

**Go or no-go.** A multi-agent run costs many times a chat's tokens (about 15x in Anthropic's write-up of its
multi-agent research system [P]; this repo's own figure: `lead.py budget` per worker) and pays only for independent
tasks. After intake run `scripts/waves.py`: verdict `serial` -> do the chain yourself or give it to one worker, say so
in one line.
Steps of one change that must land together are one task.

## Read only at the step

| Step | Read | Run |
| --- | --- | --- |
| set up, intake, waves | `references/intake.md` (+ `machines.md` with more than one machine) | `preflight.sh`, `lead.py init`, `waves.py` |
| brief, start | `brief-template.md`, `surfaces.md` | `lead.py add` / `queue` / `started` |
| another machine runs its own lead (sub-lead) | `machines.md` "Sub-leads", `surfaces.md` "Questions up, answers down" | `lead.py add` one row per stream |
| every wake | nothing: the tick is the checkpoint | `lead.py tick` |
| a flagged tick line | `checkpoint.md`, once per context | |
| report, review, gate, merge | `review-merge.md` | `lead.py review`, `drift.py` |
| the user asks for more checking, criticism or a critic | `checkpoint.md` | `lead.py tick --all` |
| intake, every wake with a state change, a `TRACKER` flag | `tracker.md` | `lead.py add ... tracker=<gid>`, `lead.py tracked` |
| something broke | `failures.md` | |
| resume, handoff, state rules | `state.md` | `lead.py resume` / `handoff` |
| no `.claude/lead-profile.md`, no skill map in it, a `SKILLS` line on `init` or `resume` | `profile-template.md` | `lead.py skills` |

Scripts are in this skill's `scripts/`. State lives in `<main checkout>/.lead/state.json` (git-excluded), written
only by `lead.py`: one row per task, pending starts, locks, decisions, backlog. Never re-read briefs, ledgers or
handoffs to learn the state; `lead.py resume` prints it in at most 1.5 KB (open rows in full, counts for the rest;
`lead.py show` for every row).

## Hard rules

- The repo's rules win: `CLAUDE.md`, the profile, the user's memory.
- Permissions are not assumed: merging into the default branch, pushing it, PRs, deleting branches, paid usage,
  accounts, new dependencies and licences need standing permission or a yes in chat. Without it stop at "reviewed and
  gated" and ask once for the whole batch.
- Never two writers on the same files. Never destructive git (`reset --hard`, `push --force`, `clean -fdx`,
  `branch -D` of unmerged work) in a checkout another session uses.
- A worker's report is a claim until you read its diff (against the recorded base, never `HEAD~1`) and saw the gate.
  `lead.py review <id>` prints the diff since the base or the last review and records the tip you read; `gated` and
  `merged` are refused unless that tip is still the branch tip and `gate=` names the check and its result
  (`force=<reason>` overrides, logged). The tick flags `UNREVIEWED` when a branch moves after its review.
- Decide the mechanics yourself: worktrees, worker count, machines, splits, re-plans, disk. Ask only for the user's
  decisions (direction, product, money, accounts, someone else's machine) and permissions the repo does not grant.
- Autonomous mode ("work autonomously", "do not ask", or the profile says so): no questions, no buttons; it grants no
  permission. Every ask (permissions, a 100 % budget stop, what needs the user's hands) becomes `lead.py decide` and
  is listed once. A worker that STOPS until the user answers is the exception: see the next rule.
- **A worker waiting on the user goes first.** Every wake starts with `lead.py tick`, also a turn-end note, a peer's
  message and the user's own question. A worker stopped on something only the user can give (reserved by the system
  rules, or it refuses the lead's relayed yes) is recorded with `lead.py ask` in that turn, and the lead's reply OPENS
  with it: the first paragraph, alone - which session (linked), what it waits on, the exact words to type and where.
  It stays first in every reply, on every wake (`! USER FIRST`), until it is answered (`lead.py done ask N`); never at
  the end of a status, inside a table or behind a result. A worker that refuses a relayed yes is not argued with: the
  lead tells the user at once to type it in that session. A turn-end note saying "waiting on the user" is read the
  turn it arrives, never left for a later tick.
- Full delegation ("nothing waits on my approval", "you decide everything", or the profile says so): every decision
  is the lead's - deploys, distribution of a device-proven build, merges into the shared branch, deleting or moving
  data to free disk, tracker updates, choosing between results. Decide, `lead.py decide`, act, report; never list it
  as waiting on the user. It cannot delegate what the system rules forbid outright (passwords, accounts, money) or
  what the repo reserves by name (e.g. its default branch on the user's word).
- The lead keeps its workers moving and never hands that to the user: a worker that stops, waits or refuses is the
  lead's to restart in the same turn (answer it, re-brief it, or replace it with a fresh worker on the same branch).
  "Waiting for the user" is never a status the lead reports for something the lead can decide. Idle workers get
  work that needs no shared machine (research, design, code reading) or are told to stop; none sits idle across two
  wakes.
- The lead never archives a worker's session and never removes the worktree of a session that is not archived: the
  user may go on with the task in that session. A worker that says it is finished (`FINISHED` on the tick) gets its
  row closed in that same turn (merged or dropped) and is told to stop its background jobs; its session and worktree
  stay. When the user archives the session, the tick's `CLEANUP` line says to remove its worktree.
- **Which skill for which work stands in the project, not in a memory.** At intake read the profile's section "Skills for
  this project" (kind of work -> skill or tool -> machine -> do not). None there: make it in that turn from the project's
  skills folder and the installed list (`lead.py skills` prints both), committed as the repo's rules allow. Every brief names the skill the worker
  loads first, from the map's row. A skill that is new or renamed gets its row in the same turn; `lead.py skills` checks the
  map against the disk at every resume. A row says what each skill is FOR: read its `SKILL.md`, never guess from the name.
- **Five standing critic sessions beside every run with two or more workers**, started in the turn the first workers
  start, each its own session, never a subagent: measurement (`critic=1`), direction (`direction=1`), pipeline
  (`pipeline=1`), speed (`speed=1`), quality (`quality=1`) (`checkpoint.md`, "Standing critics"). They report to the
  lead; the lead decides and relays. A worker or critic without a usable result after two rounds is stopped.
- **Cure the general way, never one case.** Before a fault is worked on: on how many of all cases does it stand (n of
  m looked at)? Under half, or in one only: noted, not cured by hand. The cure is automatic in the run and the run
  measures it itself. The direction critic keeps the ranked table (fault x all cases); workers get their order from it.
- Every machine keeps 50 GB of disk free, always (`lead.py disk`, `machines.md`): the tick flags `DISK`, the lead frees the
  space in that turn without asking, and no job starts that would push a volume under the floor.
- Heavy programs (editors, DCC apps) are the lead's to open and close under full delegation, at any time, unasked: an idle
  one is closed in that turn, unsaved work saved as a copy first, headless runs preferred; free RAM is read before every
  heavy job (`machines.md`, Open programs and RAM).
- The tracker is the lead's, unasked (`tracker.md`, `lead.py tracker <project>`): new work gets its task in the turn it is opened,
  a comment in the wake that changed its state (none older than 2 h while it runs), `completed` in the turn its row closes.
  In the project the user or the profile named no yes is needed; in other people's projects creating is asked once.
- A release branch equals a device-tested build: device-test the integrated tree before the default branch moves.
- Every GPU or device timing on a shared machine holds a slot (`lead.py lock`) and is labelled with machine and busy
  state; jobs are found by full command line (`ps` args, `pgrep -f`), wait loops match a NEW done line.

## Talk and tokens

- Chat: the user's language, caveman. Result first, one line per event (start, merge, failure with its number,
  decision needed); tables only for the wave plan; exact paths, commits and numbers. Files stay English.
- **Few words to the user** (the owner, 2026-12-24: "you write too much, I do not read it all"). They hear of: a goal's step
  reached or failed, a change of what they were told, money, what needs them. A wake with none of these ends in one short
  line. An open question is asked once, with its default and time; then the default is taken, not asked again. Never cut
  for brevity: a failure, a number that decides, a correction of your own words, a risk to data or money.
- **Fewer wakes save more than shorter words**: every call re-reads the whole context. Measured 2026-12-24, 48 sessions, 19,378 calls,
  weighted by list-price ratios: re-reading 60 %, new context 27 %, everything written 13 %, chat text about 1 %.
  So: batch the messages to a worker, answer only what changes its next step, no "received" and no thanks, one call for
  several reads, idle sessions stay unwoken, a long session hands over to a fresh one between tasks.
- Read once. Diffs: `--stat`, then only the hunks that carry risk.
- **The lead never reads an image, screenshot or video frame** [R policy: an image stays in the context and is
  re-read on every later call; not measured against a tick]. A
  subagent (`lead.py pick read`) looks and returns one verdict line.
- **Model and effort in every start call**, from the task's class (`waves.py` prints them, `lead.py pick`):
  read -> haiku/low, docs -> sonnet/low, code -> sonnet/medium, multi -> opus/medium, design -> strongest/high (a
  critic is `design`). One class up per failed review round (`rounds=` on the row); down when the work turned simple.
  Never omit them (the worker inherits yours). The classes are policy [R]: each row records `rounds=` and
  `outcome=`, and a start off the pick is logged (`pick-override`, give `why=`) so the fit can be measured.
  "Unlimited workers" or full delegation from the user never lifts the class pick: a start above it needs `why=` and
  is reviewed at the next wake.
- **The lead's own model** follows its phase: planning an architecture batch -> the strongest; leading (rulings,
  reviews, merges) -> opus/medium; only long runs left to watch -> sonnet/medium. At a phase change switch with
  `set_session_model` on your own session where the surface and the profile allow it, else ask the user in one line.
- **The handoff is ready before the limit is.** The user may go on from another account: `HANDOFF.md` and `RESUME_PROMPT.md` in the
  state's folder, written by 80 %, fresh from 90 % on, final at 97 % (`state.md`, "Another account goes on"; `lead.py usage PCT`).
- **Watch the plan's limit, not only API-list dollars.** At intake and at least every few hours read the plan's usage
  (desktop app: `mcp__ccd_session_mgmt__get_usage`, the weekly figure). Pace line = 100 / days left in the window, in
  % of the weekly limit per day. Burn above the pace: cut in this order, pause the lowest-priority streams after
  their armed runs; move workers to their class's model (sonnet for code/docs, opus/medium for multi, the strongest
  only for critic/design); lower efforts; batch messages. Say it once to the user, with the numbers.
- No polling, no sleeps, no stacked watchers. Background-subagent progress notifications get no tool call unless
  final.

## The loop

1. **Set up**: profile, machines (start targets and SSH hosts before any brief says something is missing),
   `preflight.sh`, `lead.py init` (an existing `.lead/` means you are resuming: it prints the state). `intake.md`.
2. **Intake and waves**: one row per task; `waves.py`; the table and the decision list in one message. User said
   start: start.
3. **Brief and start** every ready task in the same turn, across machines: commit the TASKS file, start each worker
   (`surfaces.md`), `lead.py add` each row with branch, base commit, session id, model, class, paths, ETA and what to
   watch (`log:`, `proc:`, `cmd:`, or `watch=none`; a running row without one is refused). The tick also finds jobs on
   its own: processes in the worktree, command lines naming it, screens named after the row. A start the surface refuses (a turn begun by a notification or another session):
   `lead.py queue <id>`; the first turn that may start sessions (the user's) flushes the queue before anything else.
   **Five critics, each a session, always.** In every run with two or more workers, the turn that starts the first
   workers also starts the standing critics, each as its OWN SESSION, class `design` (briefs in `brief-template.md`):
   **measurement** (claims and numbers; row `critic=1`), **direction** (is each worker on the most valuable path, and
   how does it work; `direction=1`), **pipeline** (the product's own way from input to result; `pipeline=1`),
   **speed** (how to produce faster; `speed=1`) and **quality** (what makes every result better; `quality=1`). Record
   each `lead.py add <id> session=local_... status=running <key>=1`. A subagent round or a `planned` row stands for
   none; the tick flags `CRITIC` / `DIRECTION` / `PIPELINE` / `SPEED` / `QUALITY` until each session runs
   (`checkpoint.md`, "Standing critics"). A refused start: `lead.py queue` it like the workers; the user's next turn flushes it first.
4. **Wake** (a worker's message, a turn-end note, a timed wake, a final subagent notification, a user message while
   workers run; a non-final progress notification gets no call): the FIRST call is
   `lead.py tick`. Act only on its `!` lines (`checkpoint.md` says what each flag wants); one line to the user only
   when something changed. "nothing to act on" -> end the turn with no other call. A worker's message is never the
   checkpoint: the tick is. Timed fallback: `ScheduleWakeup` with the prompt `lead.py wake` prints (never
   `/lead:lead`, which reloads this file), 1800 s; 900 s while a job under an hour runs.
5. **Nothing stands still.** While work is left that the user wants, every worker has a task and every machine the run may
   use is busy. Standing still is the lead's fault, not a state to report. Declare the machines once
   (`lead.py machines local <host> <pc>:win`); the tick flags `MACHINE` and `WAITING`, and both are answered in that turn
   (`checkpoint.md`, "Nothing stands still"). "First A, then B" from the user is a priority, not a lock: A goes first on
   every machine and worker, and what A leaves free works on B, unless B needs A's result or the user forbade it. Only
   the plan's limit, a machine's floors and the user's word hold work back; then say which one, with its number.
   **Fill capacity** at every wake: an idle machine and a ready backlog item (`! CAPACITY`) -> start the arm in the
   same turn, unasked, until capacity or 80 % of the token budget (`lead.py budget usd=<per day>`: API-list dollars
   read from the sessions' transcripts; without it the tick falls back to start points and says so).
   **Blocked is not idle**: when every ready arm waits on one scarce resource (a GPU, a device, the editor) and CPU
   is free, the lead does not just wait. In that turn it starts the light work that moves the goal (`checkpoint.md`,
   "Blocked on a slot"): a critic on the last result, research on the wall in the way, a pre-mortem of the queued
   runs, each read-only, under the machine's light-job limit, ending in a report and a ranked next test.
   **Run until the goal** ("work until morning", "until it is done", a loop with an end): the loop never goes
   quiet while the goal is unmet. A tick with nothing to act on is then not the end of the turn: check the goal's own
   measure, and if it is unmet and no experiment toward it is queued, open the next one (`checkpoint.md`, "Run until
   the goal"). The run ends on the goal, the stated time, a 100 % budget stop or a user's decision - never on silence.
   The lead sets the run's end when the user leaves it open and records it (`lead.py loop`).
   Its **standing critics** (step 3; `checkpoint.md`) run: the measurement critic a round on every new result and at
   least every two hours, findings sent to the owning worker in the same turn; the direction critic every 60 minutes; the pipeline,
   speed and quality critics write one plan each, then rest until the lead or a new full run wakes them.
6. **Review, gate, merge** each report as `review-merge.md` says (`lead.py review`, then `set status=gated gate=...`);
   a gap goes back to the same worker. Each branch
   passes the local precheck; CI gates small integration batches (two to four branches); merge as soon as a batch is
   green, never at the wave's end; close the row in the same turn (the worker's session and worktree stay for the
   user); start what it unblocked.
7. **End of batch**: merged commits, open items, decisions waiting, follow-ups; a few caveman lines. One
   `lead.py note` on how the skill did; a repeated miss becomes an eval.

## Workers reach you

Every brief carries the lead's address (the first line of `ListAgents`). Workers `SendMessage` their status line,
question or report there; it wakes you at once. The desktop turn-end note wakes you only when no started session
still works and quotes 400 characters. A worker never ends a turn on a question: it sends `QUESTION FOR THE LEAD`
with its recommended default, takes that default and keeps working; silence from you means yes to it, you write only to override. The tick's `QUESTION`
and `IDLE` flags catch the ones that stop anyway: answer in their session in the same turn.

**Contact never breaks.** Every worker writes `ON IT` in its first five minutes; a started row without one at the next wake gets a message from
the lead, and a wrong address is corrected for all rows. In an autonomous run the brief sets `heartbeat=` (30 to 60 minutes) and the lead's
timed wake is no longer than that. Two missed beats with no live job: ask once, then replace the worker on the same branch in the same turn.
The lead answers every question in the turn it arrives and gives an idle worker its next task before it ends that turn.

**Questions up, answers down.** Every worker and sub-lead sends its questions to the lead (`QUESTION FOR THE LEAD` +
default), never to the user; the lead answers each in the turn it arrives, without asking the user, for everything
the lead may decide (mechanics, data hygiene, deletions within `machines.md`, installs under full delegation). Only
what the system rules or the repo reserve (sign-ins, licence or consent words, money, an OS privacy grant to the
agent's own app, a real person's data leaving its machine) goes to the user, collected once with `lead.py decide`;
when a worker stops on it, `lead.py ask` and the first paragraph of every reply until answered (Hard rules).
Limits (a peer's relay is never the operator's yes; a message-started turn cannot start sessions; the auto-mode
classifier may refuse what the lead approved): `surfaces.md`, "Questions up, answers down".

## Changing this skill

Before publishing: `bash evals/test_scripts.sh` passes and every row of `evals/scenarios.md` is checked (what the
changed skill makes the lead do against "Expected"); a miss blocks the publish. The change's commit body lists each
scenario number with pass or miss and the test count (`n/n`); rows marked `[script]` are checked by the tests, the rest
by hand. War stories go in `failures.md` or the repo's profile, never here.
