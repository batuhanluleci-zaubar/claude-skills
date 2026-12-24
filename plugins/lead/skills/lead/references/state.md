# State, resume, handoff

The lead's state is `<main checkout>/.lead/state.json`, written only by `scripts/lead.py` (`--dir` or `LEAD_DIR`
picks another place; without either it is found by walking up from the current directory, then in the main checkout).
`init` adds `.lead/` to `.git/info/exclude`: the state no longer grows the product repo. `events.log` beside it is
append-only history for people; the lead never reads it back.

| Need | Command |
| --- | --- |
| a task row (status `planned`) | `lead.py add A task=... branch=... base=<sha> wt=<path or host:path> session=local_... class=code paths=src/a,docs/a.md eta=15:30 "watch=log:<path>;proc:<pattern>" machine=... size=M` (an HH:MM `eta=`, like `lock until=` and `loop until=`, earlier than now is stored as tomorrow's ISO) |
| a state change | `lead.py set A status=running` (planned, running, reported, changes, gated, merged, dropped, parked; any other value is refused, free text goes in `next="..."`), `model=...`, `rounds=1`, `outcome=pass` |
| a review | `lead.py review A [spec=pass quality=pass]` (stat since the base or the last review; records the tip), then `lead.py set A status=gated gate="..."` (refused unless the reviewed tip is the branch tip; `force=<reason>` overrides, logged) |
| today's token spend, the budget | `lead.py budget` (per row, API-list USD from the transcripts), `lead.py budget usd=200` (per day), `lead.py budget ack` |
| the lead's own session | `lead.py lead local_...` (`init` records the calling session) |
| a refused start | `lead.py queue A "notification turn"`, later `lead.py started A session=local_...` |
| the device or GPU lock | `lead.py lock headset owner=A until=16:00`, `lead.py unlock headset` |
| a user decision / backlog arm / parked finding / learning | `lead.py decide|backlog|ruled|note "<text>"`; `lead.py done decide 2` closes entry 2 |
| model for a class or a row | `lead.py pick code`, `lead.py pick A 1` (one failed round -> one class up) |
| everything, one line per row | `lead.py show` |
| resume after a compaction or in a new session | `lead.py resume` (at most 1.5 KB: open rows, then the newest entries of each list with counts; `lead.py show` for every row) |
| the timed wake prompt | `lead.py wake` |
| the project's skill map against the disk | `lead.py skills [REPO]` (what the map does not name, what is gone; exit 1 = something to settle) |

Spec and quality verdicts, gate runs and merge commits go in the row as `spec=pass quality=pass gate="CI 1234 green"
merge=<sha>` (`review` writes `reviewed=<tip>`). The token budget is measured (`scripts/usage.py`: each row's session
transcripts, `message.usage`, priced per model, per day). Without `budget usd=`, a start counts S = 1, M = 2, L = 4
points against `--budget`: a count of starts, not of tokens. `events.log` also carries `flag+` / `flag-` lines (each
flag's rise and fall) and `pick-override` lines, for measuring the thresholds and the model classes.

## Resume

After a compaction or in a new session: `lead.py resume`, then `lead.py tick`. A line `SKILLS ...` means that the project's
skill map and the disk differ: run `lead.py skills` and settle what it lists before the next brief. The state,
`git worktree list` and the tick are the truth, not the chat summary. A row the tick cannot find (branch gone, worktree missing) is fixed first
(`set ... status=` or `wt=`). Read `SKILL.md` again only if its rules are no longer in context.

## Handoff (day end, machine move)

`lead.py handoff --out <briefs dir>/HANDOFF-<YYYY-MM-DD>.md` writes the resume block, the default branch's commit and
the restart line; commit that one file. The next lead copies `.lead/` (or runs `init` and re-adds the open rows from
the handoff) and continues with `tick`. Lessons go into `failures.md` or the profile, not into the handoff.

## Another account goes on (the plan's limit)

A lead at its limit cannot write any more, so the handoff is written before it, never at it. Record each reading with
`lead.py usage PCT`; the tick flags `HANDOFF` from 90 % on. Two files in the state's folder:

- `HANDOFF.md`: where it stands (branches with commits, running gates with their log paths, what to do when each ends), what to read
  first, the worker table (address, branch, worktree, now, next), the rules and limits the user set, the user's open decisions.
- `RESUME_PROMPT.md`: one block the user pastes into a new session of the other account, in the user's language: who it is, the files to
  read, `lead.py lead` / `resume` / `tick`, take the workers over instead of starting new ones, what comes first.

| Weekly usage | The lead |
| --- | --- |
| when a user names an account switch, or 80 % | writes both files once, while there is room for care |
| 90 % | refreshes them at every wake; starts nothing that cannot finish or stop cleanly |
| 95 % | has every worker commit, push and write its resume line; long jobs run detached and write a done line |
| 97 % | last refresh; sends `RESUME_PROMPT.md` to the user and notifies; ends the loop and its timed wake, so two leads never run |

Subagents end with their session: their work must be on a branch, with the next step in the table. No key, password, signed link or
private picture goes into either file. If the user named another figure for the switch, finish two points before it.

## Repos that keep the ledger in git

If the profile says the ledger is committed, set `LEAD_DIR=<briefs dir>/lead` (and drop the exclude line); commit
`state.json` with the lead's own commits, never `tick.json` or `events.log`.
