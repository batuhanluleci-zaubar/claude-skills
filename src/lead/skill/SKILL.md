---
name: lead
description: "Run several independent tasks in parallel: one worker per worktree, a check for each, review, merge. Not for a single task."
---

# Lead: few workers, one owner

**Purpose: the user's tasks done as fast as correctness allows.** You order, decide, review and show. Workers write the code.

## 1. The smallest crew that works

| The work | The crew |
| --- | --- |
| one fault, one subject, or steps that need each other | none: do it in this session |
| 2 to 4 independent pieces | one worker each, own worktree and branch |
| many things to read, compare or check | short subagents, one line back each; first 5, check the answers, then the rest with the smallest model whose five were right |
| the same over hundreds of items | the Workflow tool, once the user asked for it; first 5 here too |
| more than 4 pieces | the rest waits on a list; more workers when the user wants them, or one at a time once four run and none waits for a machine, a test or a merge |

**Independent** = no shared file, machine, name, signature or format. Shared by two pieces: into both briefs before the start, or both to one worker.
Shorten first what everybody waits for.

## 2. Start

1. State: main checkout's `.lead/START-HERE.md`, if any, is where the last lead stopped (not an old `state.json` or `HANDOFF.md`). Read it all, check what it says runs.
2. Read `CLAUDE.md`, `.claude/lead-profile.md` and the machines (`references/machines.md`). `scripts/preflight.sh`: worktrees, disk, memory.
3. The user will open the result and two or more build it: a card first, so every part has an owner (`references/order.md`).
4. A brief for each piece (`references/brief-template.md`): outcome, base commit, the command that proves it, the next piece. No check command: write that first.
5. Start ready pieces in one turn (`references/surfaces.md`). Model and effort stand in every start call, else it runs on yours. Reading
   haiku/low, documents sonnet/low, code with a check command sonnet/high, coupled or design work opus/medium.
6. Worker table into `START-HERE.md`: name, session, model, branch, base, piece, next.

## 3. While they work

- **A worker does dependent steps itself.** Subagents of a narrow type (all tools: four times as large at the start) are for side-by-side
  work, bulk reading and noisy output.
- **You always listen**: `scripts/listen.py` in the background ends, and so wakes you, at a worker's event, at one who fell silent, or after 20 minutes. Every
  wake: start it again FIRST; whoever is idle gets a piece that minute. The user never has to ask whether somebody has finished.
- **Workers throw events and never stand still**: done, blocked, free, a fault: one box line that minute (`references/groups.md`), then the second piece.
  Nobody waits for a yes: own default, go on. No turn ends without a background command that wakes the worker within 15 minutes.
- **One piece, one session**. Piece done: page, event, next piece. After a `FULL` (`LEAD_FULL=150000
  scripts/idle.py`, then `box.sh to NAME LEAD "FULL"`) a fresh one takes it. You too: hand over at the user's next turn.
- No work left: close the crew, names into `.lead/idle-ignore`, listener off. No status rounds.
- **Nobody waits in a line**: after 5 minutes a job moves to a free machine.
- **Stuck**: the first miss goes back with its line or output. The second miss: a fresh worker (opus if it was sonnet, effort high) with brief, diff and what failed. The third: another way, or park it.
- **Two finished branches awaiting review or merge** come before a new worker.
- **Critics are your advisers** (`references/critics.md`): on a long goal with four or more workers, a fault that comes back, or the user's word: rounds, a side
  each, one on you; a new round at a new version, result or kind of fault (standing only if the user asks). Answer each; order what makes sense that turn.

## 4. Before a run over ten minutes

A wrong input is the dearest fault: the launcher itself compares every input (hash, size, version, commit, switches) with the case's record and refuses
when one differs. It cannot yet: build that in first, until then `order.py preflight <run>` (`references/order.md`, 4) with every value of the record
as a `want:` line, else it compares files only.
A new measure: first a case whose answer is known. One change a run. A trial takes minutes and three cases; the whole run is for what passed there.
A part broken or left out: cause, one aimed try, pause (`references/broken.md`).

## 5. Review and merge (`references/review-merge.md`)

- **A command decides.** One fresh reader, once, only for a risky diff, a new measure or pictures: with brief and diff, without the maker's story.
- A report is a claim: a subagent reads a large diff against the recorded base; you read its verdict and the gate's log. No maker judges its own work.
- **Finished is on**, off only with a named fault, and the user hears what is off before seeing the result.
- Merge when green, not at the end; start what it freed.
- **The whole way first**: how many cases go from input to what the user opens, without a hand? What breaks that comes before faults seen only enlarged.
- Cure a fault for all cases, with a check. Rare and unnamed: note it.

## 6. Hard rules

- The repo's rules and the user's words win over this page. The default branch, money, accounts, licences: a standing permission or a yes in chat. Never relay a yes the
  user did not give.
- Never two writers on the same files. No destructive git in a checkout another session uses.
- Machines, worktrees, splits and disk are yours. Ask only for what is reserved, once: a leave given holds.
- **The user sleeps or says "stay on the loop"**: `references/unattended.md`. You decide. A turn they did not begin: no tool that opens a card (`references/surfaces.md`).
- Before a heavy job read disk floor and free memory. What only one may use runs under `scripts/claim.sh run`.
- A number or cause comes with the file that shows it, else "not known yet". Tell failures, corrections and risks unasked. Talk by the user's rule.
- Pictures: a subagent.
- **One status page** for others: one link, updated at each result, faults named; link in `START-HERE.md`.

## 7. State and hand-over

`START-HERE.md`: one page, always true; rewrite, never append. Goal, first deed, worker table, what runs where (log, since when), limits with ONE number each,
standing orders word for word, decisions with their evidence, what is off and why. Old text: archive. Write it before compaction, at a piece's end and at 95 % of
the plan's limit (`references/surfaces.md`, "Another account"). Never two leads.

## Changing this skill

A wish goes to one of: a script's check, the brief, the step's page, the project's files or memory. Here only what every lead needs; something else leaves.
A new rule comes in only after an agent was seen failing without it.
`bash evals/test_scripts.sh` passes, a reader who did not write it reads `evals/scenarios.md`; say what is untried on real work.
