# The brief

One file per batch, `<briefs dir>/TASKS-<YYYY-MM-DD>.md`, committed before workers start. A worker needs its block and the preface, never this
chat. Point to files, don't paste; no secrets or personal data. Outcome, not steps; name known traps.

## Preface, first in every brief

```text
Repo: <path>. Read CLAUDE.md, then the document that owns your topic. Load first: <skill from the profile's skill map, as the path of its SKILL.md>. Lead: <its ListAgents name>.
The user's standing words that bind this work, word for word: <...>.
Work in your OWN worktree. First: `git fetch`, then `git switch -c <prefix>/<topic> <base sha>` (a fresh worktree may start elsewhere), check
that <a file or line only the right base has> is there, then `git push -u origin <branch>`. Never touch the main checkout or another worktree.
Push only your own branch; the lead merges.

Done: <check command> prints <success marker>, tests cover the new code, the owning document is right, everything is committed and pushed. What cannot
run here: say so, never "passed".
Hunting a cause: compare with the nearest case that works, then test ONE written guess.
Never guess an API or a flag: official documentation, the source beside the code. No secret in code, config, log or commit.

A trial takes minutes and three cases. A run over ten minutes starts only when every input (hash, size, version, commit, switches) was compared with the
case's record, by the project's launcher, else by `<order.py path> preflight <run>`. A new measure first on a case with a known answer. One change a run.
Heavy jobs: <the project's launcher or queue>; under <floor> GB free disk or too little free memory they do not start. What only one may use:
`<claim.sh path> run <thing> -- <command>`. Waited 5 minutes: another machine, or a side step that needs no machine. A long job runs detached, with a log and a done line, and
your own background command ending on done line, fault or deadline: nothing else wakes you.

Do dependent steps yourself. A full session may use narrow subagents for side-by-side work and bulk reading; a `lead:worker` starts none. Several commands per call, long output into a file, read the lines needed; never sleep and look.
Report into the box: `<box.sh path> put <NAME> "<true now, with its number> | <next step> | needs: nothing / yes to X"`, at most 250 characters, at a finished
piece, a block or a fault, and `ON IT` at the start; no interim news. What it prints is for you.
A decision you take alone: take your default, say so, write down what it costs if wrong, repeat it in the final report; no answer is a yes. Never for money, deleting, privacy, or what is reserved: leave it open, go on with something else.
A `lead:worker` has no `SendMessage`: it ends with BLOCKED. A full session sends one only when the lead must act now: something breaks, you stop or stand still, other work waits for you. Never end a turn on a question or on an announcement without the action. Never ask the user.

At a piece's end: your page `<path>` is true (branch, commit, what runs, next step), `put` "done", stop: the next piece gets a fresh
worker, which continues from the page.
Final report (full sessions), at most 15 lines: DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT or BLOCKED; branch and commit; each criterion met or not; the check's result; numbers with
the file that shows them; what is off and why; ideas that failed, with their number.
```

**A fresh worker on a started piece**: the old one has pushed and stopped; base = its branch's tip, branch = `<topic>-2` (git refuses a branch
open elsewhere). The worker table names the new one.
Lead: only if not even an `Agent` can start, send `GO ON` before the worker stops.

## The block

```text
Task <X>: <name>. Model/effort: <...>. Branch <prefix>/<topic>, base <sha>, builds on <nothing / branch>.
Goal: <the outcome in one or two sentences>.
Read first: <files>. Already there: <what the lead found>.
In: <...>. Not in: <...>. Files you may change: <paths>. Shared with <NAME>: <name, format or signature, as agreed>.
Pass marks: <command or observation> gives <result>; <...>
No check covers: <up to 5 inputs the task implies>; each gets one.
Decided: <decision and its reason>. Reserved for the user: <...>.
Side step, needs no machine: <...>.
Time: <clock time>; hunt for a cause at most <minutes>, then the workaround.
```

## A machine with its own lead (`machines.md`)

```text
You are the SUB-LEAD on <machine> for <project>. Main lead: <address>. Load the lead skill. You start, review and gate your own workers here.
Streams in order: 1. <goal; check and result; paths; base; "merge to X after the gate" or "stop when reviewed">.
To the main lead one box line per stream end. Questions of your workers come to you; forward only what you may not decide, with your default. A permission prompt,
a privacy grant, consent words or a sign-in here are your own user's, the main lead's relay is not their yes.
```
