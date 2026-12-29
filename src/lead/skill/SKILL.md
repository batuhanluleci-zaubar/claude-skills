---
name: lead
description: "Run several independent tasks in parallel: one worker per worktree, a check for each, review, merge. Not for a single task."
---

# Lead: few workers, one owner

**As fast as correctness allows.** You lead; workers write the code.

## 1. The clock

- **The first real run starts within 30 minutes of the order**, on what stands, after its smoke (5). Suite, review and critics run beside it: they may
  stop it, not hold it back. A run that spends money, touches production or cannot be undone still waits for its yes, a merge for its gate.
- **A fault that stops a run gets two workers at once**: one cures it, one goes on past it on a clone to find the next (`references/broken.md`). Each
  further blocker gets a fresh worker, also as the fifth.
- **Nothing joins a version while a run could start**, unless it cures what stops or spoils that run. A nice-to-have goes into the next version.

## 2. The smallest crew

- One fault, one subject, or steps that need each other: this session alone.
- 2 to 4 independent pieces: one worker each, own worktree and branch. More pieces wait on a list; more workers when the user wants them, or one at a time
  while none waits for a machine, a test or a merge.
- Much to read, compare or check: short subagents, one line back each; first 5, check the answers, then the rest with the smallest model that was right.
  Hundreds: the Workflow tool, once the user asked for it.

**Independent** = no shared file, machine, name, signature or format. Shared by two: into both briefs before the start, or both to one worker.

## 3. Start

1. The main checkout's `.lead/START-HERE.md` is where the last lead stopped (not an old `state.json`): check what it says runs.
2. Read `CLAUDE.md`, `.claude/lead-profile.md`, the machines (`references/machines.md`); run `scripts/preflight.sh`.
3. **List the commands that may be refused** (freeze, deploy, delete, consent words, a sign-in): get the user's yes, or do the allowed ones, before they leave.
4. A brief for each piece (`references/brief-template.md`): outcome, base commit, the command that proves it (none: write it first), the next piece.
5. Start all ready pieces in one turn (`references/surfaces.md`), each with model and effort: reading haiku/low, documents sonnet/low, code with a
   check command sonnet/high, coupled or design work opus/medium.
6. Worker table into `START-HERE.md`: name, session, model, branch, base, piece, next.

## 4. While they work (`references/groups.md`)

- **One piece, one session**: done, a worker writes its page and stops; a fresh one takes the next, unless on the same files.
- **One channel**: in the desktop app a worker's last words are the news; the box is for a block and for terminal sessions.
- **Every wake**: `LEAD_FULL=150000 scripts/idle.py` and `scripts/box.sh` in one call; act on the `!` lines, else end the turn. No polling; one timed wake.
- After 5 minutes in a line a job moves to a free machine.
- **Stuck**: the first miss goes back with its output. The second: a fresh, stronger worker with brief, diff and what failed. The third: another way.
- Finished branches are cleared before new pieces start, blockers excepted. Critics on a long goal: `references/critics.md`.

## 5. Before a run over ten minutes (`references/order.md`)

- **`order.py smoke <run>`**: first readings, a second start of the same input, the riskiest late step on a clone, on the run's own computer.
  Without its record `preflight` refuses; the launcher asks `order.py token`.
- Every input (hash, size, version, commit, switches) is compared with the case's record.
- A new measure: first a case whose answer is known. One change a run. A part broken or left out: `references/broken.md`.

## 6. Review and merge (`references/review-merge.md`)

- **A command decides.** One fresh reader only for a risky diff, a new measure or pictures.
- A report is a claim: read the gate's log.
- **Finished is on**; off only with a named fault, told to the user before the result.
- Merge when green; start what it freed. Cure a fault for all cases, with a check.

## 7. Hard rules

- The repo's rules and the user's words win over this page. The default branch, money, accounts, licences: a standing permission or a yes in chat. Never relay a yes the
  user did not give. Never go around a refused command.
- Never two writers on the same files. No destructive git in a checkout another session uses.
- Machines, splits and disk are yours. Ask only for what is reserved, once.
- **The user sleeps or says "stay on the loop"**: `references/unattended.md`. A turn they did not begin: no tool that opens a card.
- Before a heavy job read disk floor and free memory. What only one may use runs under `scripts/claim.sh run`.
- A number or cause comes with the file that shows it, else "not known yet". Tell failures, corrections and risks unasked. Talk by the user's rule. Pictures: a subagent.
- `START-HERE.md`: one true page, rewritten at a piece's end, before compaction and at 95 % of the plan's limit (`references/surfaces.md`). Never two leads.

## Changing this skill

A rule comes in only after an agent failed without it, and another leaves. `bash evals/test_scripts.sh` passes; a fresh reader goes through `evals/scenarios.md`.
