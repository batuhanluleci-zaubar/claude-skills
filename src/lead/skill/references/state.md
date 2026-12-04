# State, resume, handoff

The lead's state is `<main checkout>/.lead/state.json`, written only by `scripts/lead.py` (`--dir` or `LEAD_DIR`
picks another place; without either it is found by walking up from the current directory, then in the main checkout).
`init` adds `.lead/` to `.git/info/exclude`: the state no longer grows the product repo. `events.log` beside it is
append-only history for people; the lead never reads it back.

| Need | Command |
| --- | --- |
| a task row (status `planned`) | `lead.py add A task=... branch=... base=<sha> wt=<path or host:path> session=local_... class=code paths=src/a,docs/a.md eta=15:30 "watch=log:<path>;proc:<pattern>" machine=... size=M` |
| a state change | `lead.py set A status=running` (planned, running, reported, changes, gated, merged, dropped, parked), `next="..."`, `model=...` |
| a refused start | `lead.py queue A "notification turn"`, later `lead.py started A session=local_...` |
| the device or GPU lock | `lead.py lock headset owner=A until=16:00`, `lead.py unlock headset` |
| a user decision / backlog arm / parked finding / learning | `lead.py decide|backlog|ruled|note "<text>"`; `lead.py done decide 2` closes entry 2 |
| model for a class or a row | `lead.py pick code`, `lead.py pick A 1` (one failed round -> one class up) |
| everything, one line per row | `lead.py show` |
| resume after a compaction or in a new session | `lead.py resume` (under 1.5 KB: open rows, queue, locks, decisions, backlog, last notes, the wake prompt) |
| the timed wake prompt | `lead.py wake` |

Spec and quality verdicts, gate runs and merge commits go in the row as `spec=pass quality=pass gate="CI 1234 green"
merge=<sha>`. A started row counts S = 1, M = 2, L = 4 against the budget.

## Resume

After a compaction or in a new session: `lead.py resume`, then `lead.py tick`. The state, `git worktree list` and the
tick are the truth, not the chat summary. A row the tick cannot find (branch gone, worktree missing) is fixed first
(`set ... status=` or `wt=`). Read `SKILL.md` again only if its rules are no longer in context.

## Handoff (day end, machine move)

`lead.py handoff --out <briefs dir>/HANDOFF-<YYYY-MM-DD>.md` writes the resume block, the default branch's commit and
the restart line; commit that one file. The next lead copies `.lead/` (or runs `init` and re-adds the open rows from
the handoff) and continues with `tick`. Lessons go into `failures.md` or the profile, not into the handoff.

## Repos that keep the ledger in git

If the profile says the ledger is committed, set `LEAD_DIR=<briefs dir>/lead` (and drop the exclude line); commit
`state.json` with the lead's own commits, never `tick.json` or `events.log`.
