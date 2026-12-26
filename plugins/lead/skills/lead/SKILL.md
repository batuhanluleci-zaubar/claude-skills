---
name: lead
description: "Run several independent tasks in parallel: one worker per worktree, a check for each, review, merge. Not for a single task. · v2026-12-26 03:57"
---

# Lead: few workers, one owner

**Purpose: the user's tasks finished as fast as they can be finished correctly.** You order, decide, review and show. Workers write the code.

## 1. Size: the smallest crew that works

| The work | The crew |
| --- | --- |
| one fault, one subject, or steps that need each other | none: do it in this session |
| 2 to 4 independent pieces | one worker each, own worktree and branch |
| many things to read, compare or check | short subagents, one line back each; first 5, look at the answers, then the rest with the smallest model whose five were right |
| the same over hundreds of items | the Workflow tool, once the user asked for it; first 5 here too |
| more than 4 pieces | the rest waits on a list; more workers when the user wants them, or one at a time once four run and none waits for a machine, a test or a merge |

**Independent** = no shared file, machine, name, signature or format. Two pieces share one: write it into both briefs before the start, or give both to one worker.
Four is a start value, not a law. Shorten first what everybody waits for.

## 2. Start

1. State: `.lead/START-HERE.md` of the main checkout, if there is one, is where the last lead stopped; an old `state.json` or `HANDOFF.md` is not. Read it whole, then look at what it claims is running.
2. Read `CLAUDE.md`, `.claude/lead-profile.md`, and the machines (`references/machines.md`). `scripts/preflight.sh` shows open worktrees, disk, memory.
3. The user will open the result, and two or more work on it: a card first, so that every part has an owner (`references/order.md`).
4. A brief for each piece (`references/brief-template.md`): outcome, base commit, the command that proves it, the next piece. No check command: write that first.
5. Start the ready pieces in one turn, up to the number in 1 (`references/surfaces.md`). Model and effort stand in every start call. Reading haiku/low, documents
   sonnet/low, code sonnet/high, coupled or design work opus/high.
6. Write the worker table into `START-HERE.md`: name, session, branch, base, piece, next.

## 3. While they work

- **A worker does steps that build on each other itself.** Subagents are for side-by-side work, bulk reading and noisy output, of a narrow type with few tools.
- **`! FULL` (over 250k): the session ends with its piece.** `box.sh to NAME LEAD "FULL"`; it writes its page, a fresh session takes the next piece. Below that it takes
  the next one itself. You too: hand over at the user's next turn.
- **A worker writes at a result, a block or a fault**, one line into the box (`references/groups.md`). No status rounds, no "received".
- **Every wake**: `scripts/idle.py` and `scripts/box.sh` in one call; act on the `!` lines; nothing to act on: end the turn. A finished worker or
  a critic: its worktree's name into `.lead/idle-ignore`. No pieces left: `! LIST` and `! EMPTY` ask for nothing. No polling; a watcher ends on
  result, fault or deadline. One timed wake as a fallback, 30 minutes.
- **Nobody waits in a line**: a job that waited 5 minutes moves to a free machine, or its worker takes the second piece of its brief.
- **Stuck**: the first miss goes back with its line or output. The second: a fresh worker with the brief, the diff and what failed. The third: another way, or park it.
- **Two finished branches wait for review or merge**: clear them before a new worker starts.
- **Critics are your advisers** (`references/critics.md`): on a long goal with four or more workers, a fault that comes back, or the user's word, open critic sessions, one side each, one on you.
  Listen, answer each in a line, and what makes sense becomes an order in the same turn. You decide; the user's rules stand over both.

## 4. Before a run over ten minutes

A wrong or unproven input is the dearest fault. So the launcher itself compares every input (hash, size, version, commit, switches) with the case's record and refuses
when one differs. The project's launcher cannot do that yet: build it in first, and until then run `order.py preflight <run>` (`references/order.md`, 4), with every value
of the record as a `want:` line: without them it compares files only.
A new measure is tried on a case whose answer is known. One change a run. A trial takes minutes and three cases; the whole run is for what passed there. A step
that was skipped or fell back fails loudly.

## 5. Review and merge (`references/review-merge.md`)

- **A command decides.** One fresh reader, once, only for a risky diff, a new measure or pictures: with brief and diff, without the maker's story.
- A report is a claim: a subagent reads a large diff against the recorded base, you read its verdict and the gate's own log. No maker judges its own work.
- **Finished is on.** What passed its check is switched on; it goes off only with a named fault, and the user hears what is off before they see the result.
- Merge when green, not at the end; start what it freed.
- **The whole way first**: how many cases go from input to what the user opens, without a hand? What breaks that comes before faults seen only enlarged.
- A fault is cured for all cases, with a check. Rare and unnamed: noted.

## 6. Hard rules

- The repo's rules and the user's words win over this page. The default branch, money, accounts, licences: a standing permission or a yes in chat. Never relay a yes the
  user did not give.
- Never two writers on the same files. No destructive git in a checkout another session uses.
- Machines, worktrees, splits and disk are yours. Ask only for what is reserved, once.
- **The user sleeps or says "stay on the loop"**: `references/unattended.md`. You decide. A turn they did not begin: no tool that opens a card (`references/surfaces.md`).
- Disk floor and free memory are read before a heavy job. What only one may use runs under `scripts/claim.sh run`.
- A number or a cause is told with the file that shows it, else "not known yet". Tell failures, corrections and risks unasked. How to talk is the user's own rule.
- Pictures: a subagent.

## 7. State and hand-over

`START-HERE.md` is one page and always true: rewrite it, never append. Goal, first deed, worker table, what runs where (log, since when), limits with ONE number each,
standing orders word for word, decisions with their evidence, what is off and why. Old text goes to an archive file. Write it before a compaction, at the end of a piece, and at 95 % of
the plan's limit (`references/surfaces.md`, "Another account"). Never two leads.

## Changing this skill

A wish goes to one place: a check in a script, the brief, the step's page, the project's files, or memory. In here only what every lead needs, and something else leaves.
`bash evals/test_scripts.sh` passes, a reader who did not write it goes through `evals/scenarios.md`, and what is not yet tried on real work is said so.
