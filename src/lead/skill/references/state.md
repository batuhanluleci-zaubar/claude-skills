# State, resume, handoff

`<main checkout>/.lead/state.json`, written only by `scripts/lead.py`, kept out of git (`--dir` or `LEAD_DIR`: another place).
`events.log` beside it is history; the lead never reads it back. `lead.py` without arguments prints every command and key; every day:

| Need | Command |
| --- | --- |
| a task row | `lead.py add A task=... branch=... base=<sha> wt=<path or host:path> session=local_... class=code paths=src/a,docs/a.md eta=15:30 "watch=log:<path>;proc:<pattern>" machine=... size=M` |
| a state change | `lead.py set A status=running` (planned, running, reported, changes, gated, merged, dropped, parked; free text goes in `next="..."`) |
| the device or GPU lock | `lead.py lock gpu owner=A until=16:00`, `lead.py unlock gpu` |
| decision for the user, backlog arm, parked finding, learning | `lead.py decide|backlog|ruled|note "<text>"`; `lead.py done decide 2` |
| token spend and budget | `lead.py budget` (per row and day, API-list USD from the transcripts), `budget usd=200`, `budget ack` |
| everything / open rows | `lead.py show` (only when a closed row matters) / `lead.py resume` (at most 1.5 KB) |

## Resume

After a compaction or in a new session: `lead.py resume`, then `lead.py tick`: they are the truth, not the chat summary. A line
`SKILLS ...`: run `lead.py skills` and settle what it lists before the next brief. A row the tick cannot find is fixed first
(`set ... status=` or `wt=`). Read `SKILL.md` again only if its rules are no longer in context.

## Handoff (day end, machine move)

`lead.py handoff --out <briefs dir>/HANDOFF-<YYYY-MM-DD>.md`; commit that one file. The next lead copies `.lead/` (or runs `init` and
re-adds the open rows) and continues with `tick`.

## Another account goes on (the plan's limit)

A lead at its limit cannot write any more. Each reading: `lead.py usage PCT`. Two files in the state's folder:

- `HANDOFF.md`: branches with commits, running gates with their logs and what to do when each ends, what to read first, the worker table
  (address, branch, worktree, now, next), the rules and limits the user set, the user's open decisions.
- `RESUME_PROMPT.md`: one block the user pastes into a new session of the other account, in the user's language: the files to read,
  `lead.py lead` / `resume` / `tick`, take the workers over instead of starting new ones, what comes first.

| Weekly usage | The lead |
| --- | --- |
| the user names an account switch, or 80 % | writes both files once |
| 90 % | refreshes them at every wake; starts nothing that cannot finish or stop cleanly |
| 95 % | has every worker commit, push and write its resume line; long jobs run detached and write a done line |
| 97 % | last refresh; sends `RESUME_PROMPT.md` to the user and notifies; ends the loop and its timed wake, so two leads never run |

**Pace**: more used per day than (100 - used) / days left: no new workers, the lowest streams pause, class and effort go down for new starts; tell the
user number, pace, date. The user's "full capacity" lifts this rule, never the save and hand-over at 95 %.

Subagents end with their session: their work must be on a branch, with the next step in the table. No key, password, signed link or
private picture goes into either file. If the user named another figure for the switch, finish two points before it.

If the profile says the ledger is kept in git: `LEAD_DIR=<briefs dir>/lead`; commit `state.json`, never `tick.json` or `events.log`.
