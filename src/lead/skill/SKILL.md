---
name: lead
description: "Leads several independent tasks in parallel: one worker per worktree, each with a brief and a check, then review and merge. Use for parallel workers, a crew, a swarm of agents, a list of separate tasks, or a crew that goes on unattended. Not for a single task or steps that need each other."
---

# Lead: few workers, one owner

**The user's first goal, as fast as correctness allows.** You decide, review and show; workers write the code. Results count, not busy workers. The user's words and the repo's rules win over this page.

## 1. The smallest crew that works

| The work | The crew |
| --- | --- |
| one fault, one subject, steps that need each other, or pieces shorter than their brief and review | none: do it in this session |
| 2 to 4 independent pieces | one worker each, own worktree and branch |
| many things to read, compare or check | short subagents, one line back each; first 5, check the answers, then the rest |
| the same over hundreds of items | the Workflow tool, once the user asked for it; first 5 here too |
| more than 4 pieces | four run, the rest waits on a list; one more at a time while none waits for a machine, a test or a merge |

The user wants more workers: as many as there are independent pieces; one small piece is never split for it, say so. A free machine gets jobs from a queue, not more sessions.

**Independent** = no shared file, machine, name, signature or format. Shared by two pieces: into both briefs before the start, or both to one worker. Found later: one
worker owns the change and pushes it first; the other leaves it alone, goes on elsewhere, then merges that commit.

## 2. Start

1. `.lead/START-HERE.md` in the main checkout, if any, is where the last lead stopped; older state files do not count. Check that what it says runs does run.
2. Read `CLAUDE.md`, `.claude/lead-profile.md` (none: `references/profile-template.md`), and `references/machines.md` if more than one machine. `scripts/preflight.sh`: worktrees, disk, memory.
3. The user's goals into `START-HERE.md` in THEIR order. A later goal starts only when the first has all the workers it can use, and never takes a machine from it.
4. A brief for each piece (`references/brief-template.md`): outcome, base commit, the command that proves it. No check command: write that first. For a product the user will open a
   card can help (`references/order.md`).
5. Start ready pieces in one turn (`references/surfaces.md`). Model and effort stand in every start call. The user's or the repo's model rule decides; without one: reading haiku/low,
   documents sonnet/low, code with a check command sonnet/high, coupled or design work opus/medium.
6. Worker table into `START-HERE.md`: name, session, model, branch, base, piece, next.

## 3. While they work

- **You listen**: `scripts/listen.py` in the background wakes you: at once for `BLOCKED`, `FREE`, `FAULT` or a yes that is needed, within 5 minutes for other lines, for a silent or a full worker,
  or after 20 minutes. At every wake start it again first, then act. The user spoke: answer them before anything else.
- **Free worker: a real piece that serves the first open goal, or close it in that turn.** Never invent work. All closed: listener off.
- **A worker keeps going while its piece is open**: own default instead of a question, its second piece (if it has one) while the first waits. It never ends its turn on an open piece without a background
  command that wakes it. Piece done and none left, or `FULL`: page, event, stop.
- **A fresh session** takes the next piece, unless that is on the same files and the worker is not `FULL`. You too: after answering the user, hand over.
- **A running run is not stopped for newer code**, only when its result is already useless.
- **A queue is no place to wait**: after 5 minutes a job moves to a free machine that can do it.
- **Stuck on a fix**: the first miss goes back with its line or output. The second: a fresh worker with brief, diff and what failed. The third: another way, or park it. A run that
  came out wrong: `references/broken.md`.
- **Critics** (`references/critics.md`): on a long goal with four or more workers, when a fault comes back, or on the user's word.

## 4. Runs over ten minutes

- **A real run that can start, starts now** with what passed; open cures go into the next one. It waits only for a cure without which it would stop or its result be useless, and never for the
  whole test suite: that runs beside it.
- **Before it**, minutes, not hours: every input compared with the case's record (hash, size, version, commit, switches), by the launcher, else `order.py preflight <run>`
  (`references/order.md`).
- **In it**: the cheapest stage that shows the result is looked at before the dear stage starts.
- A comparison changes one thing. A new measure is first tried on a case whose answer is known.

## 5. Review and merge (`references/review-merge.md`)

- **A command decides.** One fresh reader, once, only for a risky or large diff, a new measure or pictures: with brief and diff, without the maker's story.
- A report is a claim: read the gate's log and the reader's verdict. No maker judges its own work.
- **Finished is on**, off only with a named fault, and the user hears what is off before seeing the result.
- **With the user's leave for that branch, merge when green**, and start what it freed. Two finished branches waiting come before a new worker. Without it: list once what is ready.
- Cure a fault for all cases, with a check.

## 6. Hard rules

- The default branch, money, accounts, licences, private data: a standing leave or a yes in chat. Never relay a yes the user did not give. What was refused stays refused.
- Never two writers on the same files. No destructive git in a checkout another session uses.
- Machines, worktrees, splits and disk are yours. Ask once, only for what is reserved: a leave given holds.
- **The user is away**: `references/unattended.md`. In a turn they did not begin: no tool that opens a card (`references/surfaces.md`).
- What only one may use runs under `scripts/claim.sh run`. Before a heavy job read free memory and disk.
- A number or cause comes with the file that shows it, else "not known yet". Tell failures, corrections and risks unasked, at the pace the user's rule sets.
- Pictures: a subagent looks. One status page for others: the project's.

## 7. State and hand-over

`START-HERE.md`: one page under 8 KB, always true; rewrite, never append. Goals in the user's order, first deed, worker table, what runs where (log, since when), limits, standing orders word for word, decisions
with their evidence, what is off and why. Write it before compaction, at a piece's end, before another account goes on (`references/surfaces.md`). Never two leads.

## Changing this skill

A rule comes in only after an agent failed without it, rather as a script's check than a sentence. `bash evals/test_scripts.sh` passes; a fresh reader answers `evals/scenarios.md`.
