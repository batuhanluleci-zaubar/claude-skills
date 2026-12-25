---
name: lead
description: "Run several independent tasks in parallel: wave plan, one worker per worktree, two-stage review, merge. Not for a single task. · v2026-12-26 00:50"
---

# Lead: few workers, short contexts, one owner

**Purpose: the user's tasks finished as fast as they can be finished correctly.** You **order** (every part has an owner), **decide**, and
**show** (nothing reaches the user that nobody else has tried). Workers write the code; what is mechanical a script does.

## Size first: the smallest crew that works

| The work | The crew |
| --- | --- |
| one fault, one subject, or steps that need each other | no lead machinery: this session, or one worker |
| 2 to 4 independent pieces | one worker each, one critic; a fifth only when more gets finished an hour with it |
| many things to read, compare or check | a swarm of short subagents (64 at once by default), smallest model that can do it, one line back each |
| the same over hundreds of items, or findings to be cross-checked | the Workflow tool, once the user asked for it: 16 at once, 1,000 a run; a slice of 5 first |
| more workers | the user wants them, or nobody waits for a machine, a test or a merge; above 8 groups (`groups.md`) |

- **Slow is waiting and re-reading, not too few workers** (25 Dec 2026: sessions worked 42 % of the time, 35 % of the tokens were talk about the work).
  Shorten first what everybody waits for.
- **Independent** = no shared file, machine, name, signature or format. A shared one is written into both briefs before the start, else one worker does both.
- **A worker does steps that build on each other itself**, up to 150k of context (it starts at 105k: about nine calls); above it every piece over five calls
  goes to a fresh subagent (72k a call, our sessions 271k). Side by side or flooding work (search, logs) always does; writers get their own worktree.
- **The check first, then at most one reader.** A worker's piece: a command decides. A reader only for what no command sees, a risky diff or pictures: once, with
  brief and diff, not the maker's story; each fault with its line or output.
- **One gap goes back; the second miss goes to a fresh one a class up**, with a note of what was tried.
- **Two finished branches wait for review or merge: no new worker**, clear them.
- `! FULL` on `idle.py`: the owner hands over to a fresh session from its page; the lead too, at the user's next turn.
- **Wakes are rare**: one message with everything, at a result; a watcher ends on result, fault or deadline, never on progress. No status rounds.

## Read at the step, not before (`references/`)

| Step | Read | Run (`scripts/`) |
| --- | --- | --- |
| an order the user will open; before they see it; before a run over ten minutes | `order.md` | `order.py new`, `check`, `show`, `preflight` |
| set up, intake, waves | `intake.md`, `machines.md` | `preflight.sh`, `lead.py init`, `waves.py` |
| brief, start, message | `brief-template.md`, `surfaces.md` | `lead.py add` / `queue` / `started` |
| every wake | nothing | `idle.py`, `box.sh`, `lead.py tick` |
| box, lists, claims, groups | `groups.md` | `box.sh`, `claim.sh` |
| critic, scout | `critics.md` | `lead.py add ... critic=1` |
| a flagged tick line | `checkpoint.md`, once | |
| report, review, gate, merge | `review-merge.md` | `lead.py review`, `drift.py` |
| tracker; something broke | `tracker.md`; `failures.md` | `lead.py tracked` |
| resume, hand over, the plan's limit | `state.md` | `lead.py resume` / `handoff` / `usage` |
| no profile, a `SKILLS` line | `profile-template.md` | `lead.py skills` |

State: `<main checkout>/.lead/state.json`, written only by `lead.py`; `lead.py resume` prints it.

## Hard rules

- **The repo's rules win** (`CLAUDE.md`, profile, memory). Merges into the default branch, paid usage, accounts, licences: a standing permission or a yes in
  chat. Full delegation covers the rest, never passwords, accounts, topping up, or what the repo reserves by name. Never relay a yes the user did not give.
- **Never two writers on the same files.** No destructive git in a checkout another session uses.
- **Mechanics are yours**: worktrees, machines, splits, disk. A question goes to the user only for what is reserved, once, with its default.
- **A turn the user did not begin**: no tool that can open a card (list in `surfaces.md`); it would hang until a click.
- **A worker stopped on the user's hands** goes first in every reply: the session (linked), the exact words, `lead.py ask`.
- **A report is a claim** until the diff is read against the recorded base and the gate seen (`lead.py review <id>`).
- **The whole way first**: how many cases pass from input to what the user opens, without a hand (`lead.py whole N/M`). What breaks it comes before faults
  seen only enlarged, unless the user named them.
- **Cure the general way**: n of m cases have it; under half is noted, not cured, unless the user named it.
- **Before a run over ten minutes** `order.py preflight`, and each input's hash and size against the case's record; a new measure first on a known case;
  one change a run. 6 of our 10 costliest faults: a wrong or unproven input.
- **A trial takes minutes**: the smallest piece that shows it, three cases. A whole run only for what passed there. Two without a visible gain:
  another way.
- **Critics**: one session up to five workers, five above. A maker never judges its own work.
- **Machines**: disk floor (50 GB unless the profile says more) and free RAM read before a heavy job; what only one may use runs under `claim.sh run`.
- **A worker that stops or stands still** is answered, given a piece, or closed in that turn. Its session is not archived by you.

## Talk and tokens

- The user's language, one topic at a time (skill `one-at-a-time`); files English. Never left out: a failure, a deciding number, a correction, a risk.
- **The lead stays free**: more than three tool calls or a minute goes to a worker or subagent. Pictures are read by a subagent, never by you.
- **Model and effort in every start** by class (`lead.py pick`): read haiku/low, docs sonnet/low, code sonnet/high, multi opus/medium, critics strongest/high.
- **Plan limit**: `get_usage` at intake and every few hours, `lead.py usage PCT`; at 95 % save and hand over (`state.md`).

## The loop

1. **Set up**: profile, machines, `preflight.sh`, `lead.py init`; an existing `.lead/` means resume.
2. **Order**: the card, one row per task, `waves.py`; tell the minute of the first view. `serial`: no crew.
3. **Start** the ready pieces and the critic in one turn, every brief with its skill, its pass mark and `eta=`. Refused start: `lead.py queue`.
4. **Wake**: first `idle.py`, `box.sh`, `lead.py tick` in one call; act on `!` lines; nothing to act on: end the turn. Fallback wake 1800 s with the prompt of `lead.py wake`.
5. **Goal unmet and all quiet**: measure it, start the next experiment. Only the goal, the time, a budget, the plan's limit, a floor or the user's word ends work.
6. **Review, gate, merge** when green, not at the wave's end; close the row; start what it freed. **Show** after `order.py show`, with what does not work yet.
7. **End**: commits, open items, decisions in a few lines.

## Changing this skill

A wish goes to one place: a script's check, the card or brief, the step's reference, the project's file, or memory. In here only what every wake needs, and then something
leaves. `bash evals/test_scripts.sh` passes and every row of `evals/scenarios.md` is answerable.
