# Review, gate, merge

## Review

The base is the commit in the worker table, never `HEAD~1`; after a merge of the default branch into the branch: `<default>...<branch>`.

1. **The check command first**, on the pushed commit; its own log, not the report. It must fail without the change. A gate is the shipped measure (after
   compression, on the device, end to end), never a stand-in, and never a pass from zero cases.
2. **What was asked**: `git diff --stat`, then `scripts/drift.py --base <sha> --branch <branch> --paths ...`: only the brief's paths; each criterion shown by a test, an output or a picture.
3. **The risky part** (security, data loss, concurrency, a public name, a new measure, a few hundred lines): one fresh subagent with brief and diff, without your opinion, returns
   faults with line and output. You read its verdict. Small and covered by the check: nobody reads again.
4. **Pictures**: a subagent, two unlabelled, asked in both orders, faults as yes or no. The answers differ: no verdict.

Each fault goes back once, with its line, or is parked with a written reason. A cure is proved by its check, not by a new full reading.
Two misses: a fresh worker with brief, diff and what failed; three: another way or park. Two readers disagree: a measurement decides.

## The gate

- The profile's gate. One integration branch; worker branches do not start whole test rounds.
- **A version's list closes before its first whole round.** Later commits wait for the next; a newer hash ends the older ticket. Single commits run the touched tests.
- One branch when nothing else waits, two to four together when many do. Red: halve the batch.
- Red: one rerun; red twice goes back with the failing tail. Runner, cache, quota or token: not the worker's fault.
- One watcher per commit, in the background. A ticket not started after 15 minutes: look. No decision is never green.

## On

- **The yes opens the switching on**: name who makes it the default and when. A commit that turns something on goes alone.
- **Off needs a reason**: a named fault with its file. "Not looked at yet" is a reader to start now, not a reason.
- Low risk (documents, tests, isolated) goes in on a green gate and is read the same day. Never security, data or a reserved branch.

## Merge

Only with the user's permission (profile, `CLAUDE.md`, memory, or a yes in chat); without it list once what is ready.

1. The main checkout is clean and has no `MERGE_HEAD`. Somebody else's state there: wait, or merge in an integration worktree; never commit, abort or reset it.
2. `git pull --ff-only`. The branch is behind: its worker merges the default branch in, tests, pushes.
3. `git merge --no-ff <branch>`. A conflict: `--abort` at once, the worker resolves it.
4. Push if allowed; write the merge into the worker table; start what it freed.
5. Where a device exists, the default branch moves only on a build of the whole tree that ran on it.
6. **A pull request** with green checks and a review of its exact head without faults: with the user's word for it you merge, or arm auto-merge pinned to that commit
   (`gh pr merge --auto --match-head-commit <sha>`), and tell after. A new commit needs a new review. Reserved branches stay reserved.

## Clean up

A worker's session is never archived by you; its worktree stays while the session does. A subagent's worktree goes after the merge, when nothing in it is uncommitted or unpushed.
Every idea that failed goes, with its number, into the repo's learnings.

## One page for everything that was tried

The user wants to see, not to be told. Where the work makes the same kind of thing again and again (characters, renders, models), one page holds every try: a list to choose from, and for each try its input, each step with the picture
or number that went in and came out, the time, the verdict, the faults with cause and cure. It is generated from the try's own records by one command, keeps its address, and gets the new try before the user hears of it. What was not recorded
is shown as missing. The project's `CLAUDE.md` names the page and the command; a project without one gets it with the third try.
