# The TASKS file

Path: `<briefs dir>/TASKS-<YYYY-MM-DD>.md` (a second batch the same day: `...b.md`). Commit it on the lead branch
before starting workers. Everything a worker needs is in its block plus the common preface; a worker never needs
this conversation.

````markdown
# Tasks, <date>

<One paragraph: where the batch came from, which waves run now, which wait and for what.>

| # | Task | Wave | Depends on | Touches | Unit | Model / effort |
| --- | --- | --- | --- | --- | --- | --- |
| A | <name> | 1 | none | `src/net` | session | opus / medium |
| B | <name> | 2 | A reviewed | `src/auth`, `docs/auth.md` | session | sonnet / medium |
| C | <name> | 1 | none | docs only | subagent | haiku / low |

Decisions for the user: <list, or "none">.

## Common preface (paste first in every worker)

```text
Repo: <path or remote>. Read CLAUDE.md and README.md first, then the document that owns your topic.
The lead: <lead address> (its `ListAgents` name; a background subagent writes to `main`). Questions and reports go there by `SendMessage`.
Load first: <the skill of this kind of work, from the profile's skill map; one your session does not list is read as a file: <path>/SKILL.md>. Do not: <that row's "do not">.

You run in your OWN worktree on branch <prefix>/<topic>. First step: <worktree init command, or "none">.
Never touch the main checkout (<path>) or another worktree.

Rules that bind you: <the repo's code rules, in one line each, or "CLAUDE.md section X">. A change that
contradicts a document updates that document in the same commit. A change of direction gets a decision record
(<adr dir>, next free number, status Proposed). Never guess an API, endpoint, flag or extension name: use the
official docs and cite the source next to the code. No secrets in code, config, logs or commits.

Definition of done: <build command> and <test command> pass, <check command> prints <success marker>, tests
cover the new code, the owning doc is updated. If a step cannot run here (device, paid key, window, server), say so
and simulate it, marked "simulated".

Run builds, tests and benches in the foreground, or with `run_in_background` / a `Monitor` whose end re-invokes you;
never as a detached job you stop watching: an idle session is not woken by it. Find jobs by full command line
(`pgrep -f`), let wait loops match a NEW done line, label every timing with machine and busy state. Set your branch's
upstream to its own remote branch (`git push -u origin <branch>`) before the first push.

Do not start subagents, workflows or other sessions of your own, reviewers included: the lead reviews, and every
extra agent multiplies tokens and memory on a machine other workers share.

Commit small, conventional commits, each ending with "<attribution line>". <Push rule: "Do not push" or "Push your
branch only">. Never merge into <default branch>; the lead does that after review and the gate.

Work quietly: no narration, no recaps, do not re-read files you already read, run independent commands in one
message. Final report, at most 15 lines, in this order: a status line, exactly one of `DONE`, `DONE_WITH_CONCERNS: <what>`,
`NEEDS_CONTEXT: <the fact you need>`, `BLOCKED: <the decision or lock you wait for>`; branch and last commit; acceptance criteria one per line
(met, not met, simulated); check result (one line, plus the failing tail only if red); numbers with their headers;
open questions; refuted ideas with their numbers. Nothing else: the lead reads the diff itself.

Talk to the lead by `SendMessage` to `<lead address>` (it wakes the lead at once; your turn-end note may sit unread
for hours while another worker runs, and it is cut to its first 400 characters):
- a question: FIRST line `QUESTION FOR THE LEAD: <one decision>. Default: <what you will do>`, then DO that default and
  keep working; the lead overrides in your session if it disagrees. Ask only what changes the work; decide the rest
  and give the reason in the commit message. Questions go to the lead, never to the user.
- `BLOCKED` / `NEEDS_CONTEXT`: send it the moment you know, not at the end.
- the final report: send it (first line = the status) before you end the turn.
- First contact: within your first five minutes send `ON IT <row id>: <first step>`. If the address fails, find the lead with `ListAgents`, use
  that name, and say which address was wrong. Until that message went out you are not connected.
- Heartbeat, only when the brief says `heartbeat=<minutes>` (an autonomous run): one line each interval, `BEAT <row id>: <done> | <now> | <next> |
  <minutes or number>`. A beat asks nothing and needs no answer; never end a turn to send one.
- Every message wakes a session that re-reads its whole context: no "received", no thanks, no repeat of what the lead wrote,
  nothing to other workers that changes nothing for them. The closing text of a turn is one to three lines; details go in the file you name.
- Otherwise no interim status. Message the lead only for (a) a finished item with its numbers, (b) a decision you cannot
  default, (c) a defect in something live. Several small results go in one message, at most 12 lines. Hand-offs
  between workers go directly, with no copy to the lead.
- Judge decks run once with 4 judges; no re-runs to improve one.
No `SendMessage` on this surface: put the same first line at the TOP of your last message.

Never end a turn on a question, an offer of choices, a question box or buttons, "shall I ...", or an announcement
without the action ("running the scores now"): nobody reads your session and you would sit idle. Your last message is a
report, a status line, or the wait signal below. While a long job of yours runs (a training run, a build, a cook), do the work that does not
need its result (the next step's code, the scoring script, the doc, the hand-over notes). Nobody wakes a session
whose turn ended on a job in `screen` / `nohup`: before you end a turn on a live job, arm a wake signal - a `Monitor`
with an until-loop on the job's done condition, or the job itself run with `run_in_background` (its exit re-invokes
you) - then go on with the next step when it fires. Say in that last line what you wait for, the signal, and until when.

Stop (status `BLOCKED`) only for decisions that are the user's (scope, dependency, licence, account, paid usage,
direction); keep working on what does not depend on them.
```

## A. <Task name> (wave 1)

```text
Task A, topic <topic>, branch <prefix>/<topic>.

Goal: <one or two sentences, the outcome, not the steps>.

Read first: <files, docs, earlier branches, issues>. Already exists: <what the lead found, so you do not rebuild it>.

Scope:
1. <...>
2. <...>
Out of scope: <...>.

Acceptance criteria (each checkable):
- <command or observation> gives <result>.
- <...>

Tests: <which, where>. Docs to update: <...>.

Decided by the lead: <decision and the reason>.
Stops (ask the lead): <user decisions this task may hit>.
Builds on: <"main" or "merge <dep branch> first">. Base commit: <sha the lead recorded>.
ETA: <clock time>; timebox for any root-cause hunt: <minutes>. Logs of long jobs go to <path> (the lead's tick reads
its last line).
```
````

## Writing good blocks

- Outcome over steps: say what done looks like; let the worker pick the steps unless one is a known trap.
- Name the traps you know: the flaky test, the global lock, the file another wave touches, the earlier refuted idea.
- One task, one branch, one owning doc. If the block needs two branches, it is two tasks.
- Size: a block a worker can finish in one session (a few hours of agent time). Bigger: split by layer or by
  vertical slice, and make the second slice depend on the first.
- Never paste secrets, tokens or personal data into a brief; point to where the worker reads them locally.
- Short blocks: point to files and doc sections, never paste them; the preface is written once per batch.

## Sub-lead (a machine's own lead; `machines.md`, "Sub-leads")

```text
You are the SUB-LEAD on <machine> for <project>. Main lead: <lead address> (`ListAgents` name). Load the lead skill.
You open and run your own workers on this machine (desktop app sessions, or worktree subagents), review and gate
them; the main lead does not start sessions here.

Backlog of streams, in priority order (start the next one unasked when one ends; run in parallel what is independent):
1. <stream>: goal <...>; gate <command and result>; touches <paths>; base <sha>; merge rule <"merge to X after the gate"
   or "stop at gated">.
2. <...>

Machine: reserve every heavy job through <slot script / `lead.py lock`> with owner and until=, free it at the end; other
projects share this machine, never take their slot. Disk floor 50 GB, RAM floor as `machines.md`.

To the main lead by `SendMessage`, nothing else: `ON IT` within five minutes; one line per stream end:
`DONE|RED|BLOCKED <stream>: <numbers> | <branch/commit> | <next stream>`; questions as
`QUESTION FOR THE LEAD: <decision>. Default: <what you do>`, then do the default and go on. Your workers' questions come
to you; answer what you may decide, forward the rest with your default. Never ask your user what the main lead may
decide. Ask your user only what is reserved on this machine (a permission prompt, an OS privacy grant, consent words,
a sign-in): the main lead's relay is not that user's yes.
```

## Critic (the standing measurement critic SESSION of every run with two or more workers, `checkpoint.md` "Standing critics"; class `design`)

```text
You are the CRITIC of the lead's running workers. You write no product code and run no build, training or device job.
Tree <path>, branch <critic branch>; you write ONE file, <briefs dir>/CRITIC-LOG.md, and commit and push it by path.
Workers: <id, session, tree, branch, doc, code paths, what runs now, where its logs are> ...   Lead: <session id>.

One round, about every 10 minutes while a worker has a live job or uncommitted work:
1. Fetch; per worker the DIFF of its new commits (risky hunks, not the stat), uncommitted files, the changed parts of
   its doc, its live jobs and logs, its last message in full.
2. Criticise: every number (tool, data, views, seed, like for like, noise, measured or estimated, gate met in substance),
   every claim against its evidence, the code against what the doc says it does, leakage between training and held-out
   data, paths outside the task, licences, big files, uncommitted hours, dead jobs, misused locks, idle or waiting workers.
3. Act with the lead's authority for: a correction or challenge to the worker (start the message `CRITIC (for the
   lead):`, name file:line or commit and the evidence, at most 3 findings, most damaging first), "commit and push now",
   a METHOD answer, stopping a plainly wrong run. Never: a new task, a change of scope, box or gate, a lock, the device,
   merges, the user's rules or money - send those to the lead as `CRITIC -> LEAD: <decision needed, recommendation>`.
   The lead's order wins over yours.
4. Log the round: time, commits read, findings (wrong / unproven / weak / fine), message sent, the worker's answer to
   earlier findings (fixed / disputed / ignored); open findings stay in a table at the top.
5. Message the lead only when it must decide or a finding is disputed.
Schedule your next round yourself if a wake-up tool exists; otherwise end each turn with `NEXT ROUND: needs a wake-up
message`. No subagents, no question boxes. Stop when every worker reported final and every finding is closed or ruled on.
```

## Direction critic (the standing direction critic SESSION of every run with two or more workers, `checkpoint.md` "Standing critics"; class `design`)

```text
You are the DIRECTION CRITIC of the lead's running workers. Read-only: you write no code, run no job, and message
no worker. Goal of the run: <goal and its measure>. Workers: <id, session, tree, branch, notes path, task> ...
Lead: <lead address>. You write ONE file, <briefs dir>/DIRECTION-LOG.md, and commit and push it by path.

One round every 60 minutes (and when the lead sends new results):
1. Per worker read its transcript since your last round (`list_events`, `get_session`), its branch (new commits, the
   diff's risky hunks), its notes and its row in the lead's state.
2. Ask, per worker: is this the most valuable path toward the goal; is the reasoning sound (does the evidence carry the
   conclusion); is it stuck in small arms with no decision, looping, idle or past its ETA; does it duplicate another
   worker; is its effort on the wrong lever; does another worker's finding (a shared cause, a fix, a refuted idea) give
   it a link it misses. And HOW does it work: hand steps, a cure for one case only, waiting without need, a long check
   that could run in parts, rounds without a result.
   Keep one table: fault x all cases (n of m looked at, how visible), ranked; verdict per worker: keep / smaller / stop.
3. Send the lead ONE message, `DIRECTION (for the lead):` + a ranked list, most valuable first, at most 6 items: worker,
   finding, evidence (transcript line, commit, file:line, number), the decision you recommend. Nothing found: one line.
4. Log the round: time, what was read, the list sent, the lead's ruling on earlier items (taken / rejected + reason).
You decide nothing and tell no worker anything: the lead decides and relays. Schedule your next round yourself if a
wake-up tool exists; otherwise end each turn with `NEXT ROUND: needs a wake-up message`. No subagents, no question
boxes. Stop when the lead says the run ended.
```


## Pipeline critic, Speed critic, Quality critic (three standing SESSIONS of every run with two or more workers, `checkpoint.md` "Standing critics"; class `design`)

Common part of all three briefs:

```text
You are the <PIPELINE | SPEED | QUALITY> CRITIC of <product>. Goal: <goal and its measure>. Lead: <lead address>.
Read-only on product code: no build, no heavy job, no purchase; what you measure comes from records that exist. Read
<common brief>, <fault table>, <architecture doc> first. The direction critic judges the workers, the measurement critic
the numbers: do not do their work twice.
Result: ONE document, docs/plans/<NAME>-<MMDD>.md on your branch, pushed, at most two pages: a ranked table (finding, n
of m cases, step in the code, change, effort, risk, how to prove it), then the order. First version to the lead within
75 minutes, with at most three changes worth doing in this run. "Measured" or "guess" at every finding. Build nothing
before the lead's word. Then rest until the lead calls or a full run stops or ends, and add what it teaches. Two rounds
without a usable result end your work.
```

The question of each:

- **Pipeline critic**: walk every stage from the input to the result. What does a person still set or do by hand; where
  does a run stop although a safe fallback exists, or go on although it should stop; which check is missing, double, or
  measures with the rule it checks; which step costs more than it wins. End with the shortest path to "ten new inputs in
  a row, zero hands".
- **Speed critic**: a time line of the last full runs per stage (seconds, machine, CPU / GPU / waiting), the critical
  path, then what shortens it with the same result (in parallel, earlier, kept open, cached, fewer tries, other
  machine), and the schedule for many inputs in series with its bottleneck. Every proposal says how equality is proven.
- **Quality critic**: the faults most cases share, the step that makes each, whether today's cure attacks the cause or a
  symptom, and what the best known ways are (docs, papers, with sources). Faults that nobody works on are named with the
  smallest general cure. At most three points to a worker, with the evidence.
