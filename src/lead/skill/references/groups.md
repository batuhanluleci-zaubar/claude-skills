# The box, and groups with a head

Every message wakes its reader, and a wake re-reads that reader's whole conversation: most of a run's cost. More workers and better control
therefore come from fewer messages, not from fewer workers.

## The box

`<main checkout>/.lead/inbox/<NAME>.md`, one line per step: `HH:MM | what is true now, with its number | next step | needs: nothing / yes to X /
$N for X`, at most 250 characters, details in the worker's document. `scripts/box.sh put NAME "<line>"` writes it (over `ssh` from another
machine), `box.sh` prints what is new since the reader's last round. A put is also the diary line (`.lead/diary.md`: nobody writes one by hand) and
prints the rules changed since this worker's last line. A rule for everybody goes out as `box.sh news "<rule, and its file>"`, never as a message to each.

- **Round**: the lead reads every 30 minutes on its timed wake, box first, then the tick, and answers everything in one go, one message per worker
  at most. A "needs: nothing" line gets no answer.
- **A message to the lead only when it cannot wait for that round**: a run or a promise to the user would break; the worker stands still and has
  no default; money or a machine is needed within 30 minutes; only the user can unblock it. At most 8 lines, the question first.
- **No answer is a yes** to the worker's own default. Never for money, deleting, privacy, or what the user or the repo reserved: there it waits.
  Another worker's outputs: the lead decides by `machines.md`, after asking their owner.
- **Straight to the colleague** who owns the thing, once, with everything in it: not by way of the lead, no thanks, no copy.
- **One turn, one piece**: long jobs in the background, the next piece meanwhile; no turn ends for a small step.
- **Finished is finished**: the last line, own jobs stopped, no waiting work invented. The next piece comes from the lead or the head.

## Groups: above about eight workers

The user wants more workers: open them (above the plan's pace: SKILL.md, with the number), in groups by subject (4 to 6), each with a head, a worker who knows the subject and goes on working.
Write the table (group, head, members) into the common brief and set `head=` in each row's `next=`.

- **The head decides for its group without asking**: order of work, the next piece for whoever is done, which trial is dropped, who helps whom,
  disagreements inside. Its measure is the run's goal.
- **Members write their own lines as before**; the head reads them (`box.sh <HEAD> <member> <member> ...`) and writes ONE line for the group every
  30 minutes. The lead reads the heads (`box.sh LEAD <head> <head> ...`) and a member only when a head points to it. The tick still covers every row.
- **Questions go to the head**, answered in the same turn. It takes to the lead: money, deleting, privacy, a machine for more than an hour, the
  version that is about to run, another group that says no. A head never gives a yes the lead could not give.
- **More hands**: each member may run up to two background subagents for independent pieces (reading, counting, a test, a part of the code in its own
  worktree), narrow brief, cheap model. Machine jobs still go through the queues and locks.
- **Reviews are the narrow place**: the code reader reads what goes into a running version itself and hands the rest to subagents in parallel. The
  lead still sees the diff and the gate before a merge.
- A head that is silent for two rounds is asked once, then replaced by a member. The critics are a group of their own; the direction critic may
  head it, but no critic heads those it judges.

## Is it working?

Count per hour, before and after a change: finished pieces (rows closed, merges), wakes and weighted tokens of lead and workers
(`usage.py`, the transcripts). Tokens down with pieces down is no gain. Not a third fewer wakes: list what still wakes, by kind.
