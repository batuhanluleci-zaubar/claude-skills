# Review, gate, merge

## Review

The base is the commit in the worker table, never `HEAD~1`; after a merge of the default branch into the branch: `<default>...<branch>`.

1. **The check command first**, on the pushed commit, by `scripts/gate.py`; read its log, not the report. It must fail without the change. A gate is the shipped measure (after
   compression, on the device, end to end), never a stand-in or a pass from zero cases.
2. **What was asked**: `git diff --stat`, then `scripts/drift.py --base <sha> --branch <branch> --paths ...`: only the brief's paths; `CHECK CHANGED` (an old test or gate edited): read that diff yourself; each criterion shown by a test, an output or a picture.
3. **The risky part** (security, data loss, concurrency, a public name, a new measure, a few hundred lines): one fresh subagent with brief and diff, without your opinion, returns
   faults, and lists what it could not judge. One blocks only with a failing test, a command or an exact code path, else it is a note; a security, race or design fault no test shows: you settle it in writing before the merge. No style; none is a good answer. You read its verdict.
4. **Pictures**: a subagent, two unlabelled, asked in both orders, faults as yes or no. The answers differ: no verdict.

Each fault goes back once, with its line, or is parked with its reason. Its check proves a cure, not a new full reading. Misses: SKILL.md 3.

## The gate

- The profile's gate. One integration branch; worker branches do not start whole test rounds.
- **A version's list closes before its first whole round.** Later commits wait for the next one. Single commits run the touched tests.
- One branch when nothing else waits, two to four together when many do. Red: halve the batch.
- Red: that one test again, alone; red twice goes back with the failing tail. Runner, cache, quota or token: not the worker's fault.
- One watcher per commit, in the background. A ticket not started after 15 minutes: look. No decision is never green.

## On

- **A passed check opens the switching on**: name who makes it the default, and when. A commit that turns something on goes alone.
- **Off needs a reason**: a named fault with its file. "Not looked at yet" is a reader to start now, not a reason.
- Low risk (documents, new tests, isolated) goes in on a green gate, unread. Never unread: gates, CI, changed tests, shared formats, security, data, reserved branches.

## Merge

Only with the user's permission (profile, `CLAUDE.md`, memory, chat yes); else list once what is ready.

1. The main checkout is clean and has no `MERGE_HEAD`. Another's state there: wait or merge in an integration worktree; never commit, abort or reset it.
2. `git pull --ff-only` if there is a remote. It moved: gate again. Behind: its worker merges the default branch in, tests, pushes.
3. `git merge --no-ff <gated sha>`. A conflict: `--abort` at once, the worker resolves it.
4. Push if allowed; write the merge into the worker table; start what it freed.
5. Where a device exists, the default branch moves only on a build of the whole tree that ran on it.
6. **A pull request** with green checks and a review of its exact head without faults: with the user's word for it you merge, or arm auto-merge pinned to that commit
   (`gh pr merge --auto --match-head-commit <sha>`), and tell after. A later commit: the gate again, a reader for its diff only if that is risky, and the pin moves to the new head. Reserved branches stay reserved.

## Clean up

A worktree goes when its tree is clean, everything is pushed, its session has ended and no process uses it. Archiving a session is the user's.
Every failed idea goes, with its number, into the repo's learnings.

## One page for everything that was tried

The project's status page, if it has one, is this page.

Where one kind of thing is made again and again (characters, renders, models), one page lists every try to choose from, each with input, each step's picture
or number in and out, time, verdict, faults with cause and cure. One command builds it from the try's records; its address stays; the new try is on it before the user hears of it. The unrecorded
shows as missing. The project's `CLAUDE.md` names the page and the command; a project without one gets it with the third try.
