# The brief

One file per batch, `<briefs dir>/TASKS-<YYYY-MM-DD>.md`, committed before the workers start. A worker needs its block and the preface, never this
chat. Point to files, never paste them; no secrets, no personal data. The outcome, not the steps; name the known traps.

## Preface, first in every brief

```text
Repo: <path>. Read CLAUDE.md, then the document that owns your topic. Load first: <skill from the profile's skill map>. Lead: <its ListAgents name>.
You work in your OWN worktree. First step: `git fetch`, then `git switch -c <prefix>/<topic> <base sha>` (a fresh worktree may start from another branch), check
that <a file or line only the right base has> is there, then `git push -u origin <branch>`. Never touch the main checkout or another worktree.
Push only your own branch; the lead merges.

Done means: <check command> prints <success marker>, tests cover the new code, the owning document is right, everything is committed and pushed. What cannot
run here: say so, never "passed".
Never guess an API or a flag: official documentation, the source beside the code. No secret in code, config, log or commit.

A trial takes minutes and three cases. A run over ten minutes starts only when every input (hash, size, version, commit, switches) was compared with the
case's record, by the project's launcher, else by `<order.py path> preflight <run>`. A new measure first on a case with a known answer. One change a run.
Heavy jobs: <the project's launcher or queue>; under <floor> GB free disk or too little free memory they do not start. What only one may use:
`<claim.sh path> run <thing> -- <command>`. Waited 5 minutes: another machine, or your second piece. A long job runs detached, with a log and a done line, and
a background command of yours that ends on its done line, fault or deadline: nothing else wakes you.

Steps that build on each other you do yourself. Subagents of a narrow type for side-by-side work, bulk reading and noisy output. Every step reads your whole
conversation again: long output goes into a file, you read the lines you need; several commands in one call.
Report into the box: `<box.sh path> put <NAME> "<true now, with its number> | <next step> | needs: nothing / yes to X"`, at most 250 characters, at a result, a
block or a fault, and once `ON IT` at the start. What it prints is for you.
A decision: take your default and say so; no answer is a yes. Never for money, deleting, privacy, or what is reserved: leave it open, go on with something else.
`SendMessage` only when it cannot wait for the lead's next look. Never end a turn on a question or on an announcement without the action. Never ask the user.

At the end of a piece: your page `<path>` is true (branch, commit, what runs, next step), then `<box.sh path> mine <NAME>`: it says
`FULL`, or the next piece needs other files: `put` "done, fresh session", stop. A fresh one goes on from the page. Else `<box.sh path> next
<GROUP> <NAME> "<what is finished>"`.
Final report, at most 15 lines: DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT or BLOCKED; branch and commit; each criterion met or not; the check's result; numbers with
the file that shows them; what is off and why; ideas that failed, with their number.
```

**A fresh worker on a started piece**: the old one has pushed and stopped; base = the tip of its branch, branch = `<topic>-2` (git refuses a branch
open elsewhere). The worker table names the new one.
Lead: at night replace it by a background subagent in its own worktree; if none can, send `GO ON` before it stops.

## The block

```text
Task <X>: <name>. Model/effort: <...>. Branch <prefix>/<topic>, base <sha>, builds on <nothing / branch>.
Goal: <the outcome in one or two sentences>.
Read first: <files>. Already there: <what the lead found>.
In: <...>. Not in: <...>. Files you may change: <paths>. Shared with <NAME>: <name, format or signature, as agreed>.
Pass marks: <command or observation> gives <result>; <...>
Decided: <decision and its reason>. Reserved for the user: <...>.
Second piece, needs no machine: <...>.
Time: <clock time>; hunt for a cause at most <minutes>, then the workaround.
```

## A machine with its own lead (`machines.md`)

```text
You are the SUB-LEAD on <machine> for <project>. Main lead: <address>. Load the lead skill. You start, review and gate your own workers here.
Streams in order: 1. <goal; check and result; paths; base; "merge to X after the gate" or "stop when reviewed">.
To the main lead one box line per stream end. Questions of your workers come to you; forward only what you may not decide, with your default. A permission prompt,
a privacy grant, consent words or a sign-in here are your own user's, the main lead's relay is not their yes.
```
