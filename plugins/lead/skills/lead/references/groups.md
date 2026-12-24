# Box, lists, claims, groups

Every message wakes its reader, and a wake re-reads that reader's whole conversation: most of a run's cost. More workers and better control
come from fewer messages, not from fewer workers.

## The box (`scripts/box.sh`, over `ssh` from another machine)

| Command | What it does |
| --- | --- |
| `put NAME "<true now, with its number> \| <next step> \| needs: nothing / yes to X / $N for X"` | the report, at most 250 characters; it is the diary line too (`.lead/diary.md`, never by hand) and prints changed rules and NAME's unread lines |
| `to NAME ME "<line>"` | to a colleague, a reader, a critic, or your answer to a worker: read at its next put, `mine NAME` reads it without one |
| `news "<rule, and its file>"` | a rule for everybody, once, never a message to each |
| (nothing) / `LEAD <head> ...` / `<HEAD> <member> ...` | what is new since the reader's last round; names those who do not read |

- **Round**: every 30 minutes on the timed wake, box first, then the tick; everything answered in one go. "needs: nothing" gets no answer.
- **A message (`SendMessage`), to anybody, only when it cannot wait for the round**: it starts `QUESTION`, `BLOCKED`, `MONEY`, `USER` (only they can
  unblock) or `READY`, at most 300 characters: a run or a promise would break, one stands still without a default, a machine is needed now. And to wake
  one that is idle.
- **No answer is a yes** to the worker's own default. Never for money, deleting, privacy, or what the user or the repo reserved: there it waits.
  Another worker's outputs: the lead decides by `machines.md`, after asking their owner.
- **Straight to the colleague** who owns the thing, once, with everything in it: not by way of the lead, no thanks, no copy.

## Lists and claims

- **The next piece is pulled, not sent**: each group has `.lead/lists/GROUP.md`; its head keeps it ranked, most cases first ("n of m have it"), each line with
  its mark (`box.sh add GROUP "<piece> | <mark>"`). Whoever is done runs `box.sh next GROUP NAME "<what is finished>"` in the same turn: that closes its piece,
  reports it and hands out the next; without the text an unfinished piece waits and stays yours. No free piece: own jobs stopped, the turn ends, no waiting work invented. The tick prints the free lines.
- **What only one may use**: `claim.sh run <thing> -- <command>` holds it while the command lives; taken: it says by whom, do other work (`wait=MIN` waits). Only the
  lead holds a machine for a quiet hour: `claim.sh hold <machine> until=HH:MM "<why>"`. Never remove another's claim by hand.
- **Machines**: `look.sh local <host> <pc>:win` once, then `look.sh`: load, memory, disks, GPU, the busiest jobs of all, and a diary line. No hand-typed looks.

## Groups: above about eight workers

The user wants more workers: open them (above the plan's pace: SKILL.md, with the number), in groups by subject or order (4 to 6), each with a head who knows
the subject and goes on working. An order of three or more sessions is its own group. Write the table (group, head, members) into the common brief.

- **The head decides without asking**: order of work, the next pieces, dropped trials, who helps whom, disagreements inside, its card's pass marks. It takes to
  the lead: money, deleting, privacy, a machine for more than an hour, the version about to run, another group that says no.
- Members write their own lines; the head reads them and writes ONE for the group every 30 minutes. The lead reads a member only when a head points to it.
  The tick covers every row.
- **More hands**: up to two background subagents a member (reading, counting, a test, code in its own worktree), narrow brief, cheap model.
- **Reviews are the narrow place**: the code reader reads what goes into a running version itself, the rest by subagents in parallel. The lead still sees the
  diff and the gate before a merge.
- **Life**: a session past its third compaction hands over to a fresh one on its branch, between two pieces; the lead too, at the user's next turn.
- A head silent for two rounds is asked once, then replaced by a member. The critics are a group of their own; no critic heads those it judges.

## Is it working?

Per hour, before and after a change: finished pieces (list lines closed, merges), wakes and weighted tokens of lead and workers (`usage.py`, the
transcripts). Tokens down with pieces down is no gain. Not a third fewer wakes: list what still wakes, by kind.
