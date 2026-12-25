# The TASKS file

Path: `<briefs dir>/TASKS-<YYYY-MM-DD>.md` (a second batch the same day: `...b.md`), committed on the lead branch before workers
start. A worker needs its block plus the common preface, never this conversation. The critics' briefs: `critics.md`.

````markdown
# Tasks, <date>

<One paragraph: where the batch came from, which waves run now, which wait and for what.>

| # | Task | Wave | Depends on | Touches | Unit | Model / effort |
| --- | --- | --- | --- | --- | --- | --- |
| A | <name> | 1 | none | `src/net` | session | opus / medium |

Decisions for the user: <list, or "none">.

## Common preface (paste first in every worker)

```text
Repo: <path or remote>. Read CLAUDE.md and README.md first, then the document that owns your topic.
Lead: <lead address> (its `ListAgents` name; a background subagent writes to `main`).
Load first: <the skill of this kind of work, from the profile's skill map; one your session does not list is read as a file: <path>/SKILL.md>. Do not: <that row's "do not">.

You run in your OWN worktree on branch <prefix>/<topic>. First step: <worktree init command, or "none">; set the branch's upstream to
its own remote branch (`git push -u origin <branch>`). Never touch the main checkout (<path>) or another worktree.

Rules that bind you: <the repo's code rules, one line each, or "CLAUDE.md section X">. A change that contradicts a document updates it
in the same commit; a change of direction gets a decision record (<adr dir>, status Proposed). Never guess an API, endpoint, flag or
extension name: official docs, source cited next to the code. No secrets in code, config, logs or commits.

Done means: <build command> and <test command> pass, <check command> prints <success marker>, tests cover the new code, the owning doc
is updated. A step that cannot run here (device, paid key, window, server): say so and simulate it, marked "simulated".

You carry two pieces, the second needs no machine: start it when a job runs over 5 minutes; nothing left: `FREE` to the lead. Steps that build on each other you do yourself. What runs side by side or floods you goes to fresh subagents (goal, exact names, what failed before, pass mark, model; own worktree if it writes; none starts another; none waits over 4 minutes: long jobs are yours). The check runs first, its output is the proof; you may not loosen it, `BLOCKED` is allowed. A reader once, only where no command can judge. A gap goes back once, then to a fresh one a class up. Checks print one line when green, only the faults when red. Write each finished piece with its commit on your page: never done twice. No sessions or workflows of your own; the lead reviews before a merge. Commit small, conventional commits ending with
"<attribution line>". <"Do not push" or "Push your branch only">. Never merge into <default branch>.

Jobs: in the foreground, or `run_in_background` / a `Monitor` whose end re-invokes you, never a detached job you stop watching: nobody
wakes a session whose turn ended on a job in `screen` / `nohup`. While a long job runs do the work that does not need its result;
a run over 10 minutes starts only after
`<order.py path> preflight <run>` says it may (its last step: `order.py end <run>`; each fall back at once: `order.py fell`). Before you end a turn on a live job arm the wake signal and say in the last line what you wait for, the signal, until when. Find jobs by
full command line (`pgrep -f`), match a NEW done line, label every timing with machine and busy state. Disk: no job that
leaves less than <floor> free; delete your OWN finished outputs at the end, never another worker's.

Report into the box, not by message (a message makes its reader re-read a whole conversation): `<box.sh path> put <NAME> "<what is true now, with its
number> | <next step> | needs: nothing / yes to X / $N for X"`, one line per step, at most 250 characters, details in your document. The first one
within five minutes: `ON IT`; then at least every <heartbeat, else 45> minutes. What it prints is for you: changed rules, lines from colleagues and the lead.
- A decision: write your default as "yes to X" and DO it; no answer is a yes. Never for money, deleting, privacy or what is reserved: go on with
  something else. Must you wait for a word: `box.sh wait <NAME>` in the background, 20 minutes, then the default. Never ask the user, and no
  "Devam edeyim mi?" / "shall I go on?": that rule is for the session the user talks to.
- To a colleague, a reader, a critic: `box.sh to <NAME> <YOU> "<line>"`, once, with everything in it. No "received", no thanks, no copy to a third.
- `SendMessage`, to anybody, only when it cannot wait 30 minutes or wakes one who is idle. It starts `QUESTION`, `BLOCKED`, `MONEY`, `USER` or `READY`, at most 300
  characters. The address fails: find the lead with `ListAgents` and say which one was wrong.
- Finished with a piece: in the same turn `box.sh next <GROUP> <NAME> "<what is finished>"` and go on with what it prints.
- What only one may use (<editor, shared project, folder>): `<claim.sh path> run <thing> -- <command>`.

Never end a turn on a question, choices, buttons, "shall I ...", or an announcement without the action ("running the scores now").
Work quietly: no narration, no recaps, no re-reading, independent commands in one message.

Final report (in your document, its status line also in the box), at most 15 lines: a status line, exactly one of `DONE`, `DONE_WITH_CONCERNS: <what>`, `NEEDS_CONTEXT: <the fact>`,
`BLOCKED: <the decision or lock>`; branch and last commit; acceptance criteria one per line (met, not met, simulated); check result
(one line, the failing tail only if red); numbers with their headers; open questions; refuted ideas with their numbers.

`BLOCKED` only for what is the user's (scope, dependency, licence, account, paid usage, direction); go on with the rest.
```

## A. <Task name> (wave 1)

```text
Task A, topic <topic>, branch <prefix>/<topic>. Builds on: <"main" or "merge <dep branch> first">. Base commit: <sha>.
Goal: <one or two sentences, the outcome, not the steps>.
Order: <name> (<path of the card>: the user's words, who owns which part, the pass marks). Your parts: <look, motion>.
Read first: <files, docs, earlier branches, issues>. Already exists: <what the lead found, so you do not rebuild it>.
Scope: 1. <...>  2. <...>   Out of scope: <...>.
Acceptance criteria (each checkable): <command or observation> gives <result>; <...>
Tests: <which, where>. Docs to update: <...>.
Decided by the lead: <decision and the reason>. Stops (ask the lead): <user decisions this task may hit>.
Next pieces, yours without asking: 1. <...>  2. <one that needs no machine>; then `box.sh next`.
ETA: <clock time>; timebox for a root-cause hunt: <minutes>. Logs of long jobs: <path> (the tick reads the last line).
```
````

## Writing good blocks

- Outcome over steps, unless a step is a known trap; name the traps.
- One task, one branch, one owning doc, one session (a few hours). Point to files, never paste them; never secrets or personal data.

## Sub-lead (a machine's own lead; `machines.md`, "Sub-leads")

```text
You are the SUB-LEAD on <machine> for <project>. Main lead: <lead address>. Load the lead skill. You open, review and gate your own
workers on this machine; the main lead starts no sessions here.

Backlog of streams, in priority order (start the next unasked when one ends; run in parallel what is independent):
1. <stream>: goal <...>; gate <command and result>; touches <paths>; base <sha>; merge rule <"merge to X after the gate" or "stop at gated">.

Machine: reserve every heavy job through <slot script / `claim.sh run`>; never take another
project's slot. Disk and RAM floors as `machines.md`.

To the main lead, nothing else: `ON IT` within five minutes; one line per stream end: `DONE|RED|BLOCKED <stream>: <numbers> |
<branch/commit> | <next stream>`; `QUESTION: <decision>. Default: <what you do>`, then do it. Your workers' questions come to
you; forward only what you may not decide, with your default. Your own user is asked only for what is reserved on this machine
(a permission prompt, an OS privacy grant, consent words, a sign-in): the main lead's relay is not that user's yes.
```
