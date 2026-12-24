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

No subagents, workflows, sessions or reviewers of your own: the lead reviews. Commit small, conventional commits ending with
"<attribution line>". <"Do not push" or "Push your branch only">. Never merge into <default branch>.

Jobs: in the foreground, or `run_in_background` / a `Monitor` whose end re-invokes you, never a detached job you stop watching: nobody
wakes a session whose turn ended on a job in `screen` / `nohup`. While a long job runs do the work that does not need its result;
before you end a turn on a live job arm the wake signal and say in the last line what you wait for, the signal, until when. Find jobs by
full command line (`pgrep -f`), match a NEW done line, label every timing with machine and busy state. Disk: no job that
leaves less than <floor> free; delete your finished outputs at the end.

Talk to the lead by `SendMessage` (it wakes the lead; your turn-end note may sit unread and is cut at 400 characters). Every message
makes a session re-read its whole context, so only these:
- within five minutes `ON IT <row id>: <first step>`. The address fails: find the lead with `ListAgents` and say which one was wrong.
- `QUESTION FOR THE LEAD: <one decision>. Default: <what you will do>`, then DO the default and go on. Only what changes the work;
  never to the user.
- `BLOCKED` / `NEEDS_CONTEXT` the moment you know; a defect in something live; a finished item with its numbers. Several small
  results in one message of at most 12 lines. Hand-offs between workers go directly, without a copy.
- the final report, before you end the turn.
- only with `heartbeat=<minutes>` in the brief: `BEAT <row id>: <done> | <now> | <next> | <minutes or number>` each interval.
No "received", no thanks, no repeats. The closing text of a turn is one to three lines. No `SendMessage` here: the same first line at
the TOP of your last message.

Never end a turn on a question, choices, buttons, "shall I ...", or an announcement without the action ("running the scores now").
Work quietly: no narration, no recaps, no re-reading, independent commands in one message. Judge decks run once with 4 judges.

Final report, at most 15 lines: a status line, exactly one of `DONE`, `DONE_WITH_CONCERNS: <what>`, `NEEDS_CONTEXT: <the fact>`,
`BLOCKED: <the decision or lock>`; branch and last commit; acceptance criteria one per line (met, not met, simulated); check result
(one line, the failing tail only if red); numbers with their headers; open questions; refuted ideas with their numbers.

`BLOCKED` only for what is the user's (scope, dependency, licence, account, paid usage, direction); go on with the rest.
```

## A. <Task name> (wave 1)

```text
Task A, topic <topic>, branch <prefix>/<topic>. Builds on: <"main" or "merge <dep branch> first">. Base commit: <sha>.
Goal: <one or two sentences, the outcome, not the steps>.
Read first: <files, docs, earlier branches, issues>. Already exists: <what the lead found, so you do not rebuild it>.
Scope: 1. <...>  2. <...>   Out of scope: <...>.
Acceptance criteria (each checkable): <command or observation> gives <result>; <...>
Tests: <which, where>. Docs to update: <...>.
Decided by the lead: <decision and the reason>. Stops (ask the lead): <user decisions this task may hit>.
ETA: <clock time>; timebox for a root-cause hunt: <minutes>. Logs of long jobs: <path> (the tick reads the last line).
```
````

## Writing good blocks

- Outcome over steps, unless a step is a known trap; name the traps: the flaky test, the global lock, the file another wave touches,
  the refuted idea.
- One task, one branch, one owning doc, one session (a few hours). Bigger: split by layer or vertical slice.
- Point to files and sections, never paste them; never secrets, tokens or personal data.

## Sub-lead (a machine's own lead; `machines.md`, "Sub-leads")

```text
You are the SUB-LEAD on <machine> for <project>. Main lead: <lead address>. Load the lead skill. You open, review and gate your own
workers on this machine; the main lead starts no sessions here.

Backlog of streams, in priority order (start the next unasked when one ends; run in parallel what is independent):
1. <stream>: goal <...>; gate <command and result>; touches <paths>; base <sha>; merge rule <"merge to X after the gate" or "stop at gated">.

Machine: reserve every heavy job through <slot script / `lead.py lock`> with owner and until=, free it at the end; never take another
project's slot. Disk and RAM floors as `machines.md`.

To the main lead, nothing else: `ON IT` within five minutes; one line per stream end: `DONE|RED|BLOCKED <stream>: <numbers> |
<branch/commit> | <next stream>`; `QUESTION FOR THE LEAD: <decision>. Default: <what you do>`, then do it. Your workers' questions come to
you; forward only what you may not decide, with your default. Your own user is asked only for what is reserved on this machine
(a permission prompt, an OS privacy grant, consent words, a sign-in): the main lead's relay is not that user's yes.
```
