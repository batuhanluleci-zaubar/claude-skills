# Review, gate, merge

## Review

`<base>` is the row's recorded base (after a merge of the default branch into the worker's branch: `<default>...<branch>`), never `HEAD~1`.
`lead.py review <id>` runs the stat and records the tip; `set <id> status=gated` / `merged` are refused unless that tip is still the
branch tip and `gate=` is set (`force=<reason>`, logged). Stat first, then only the hunks that carry risk (logic, security, data,
concurrency, public API); skip generated files and pure moves.

**Order of reading**: the brief, the diff, the gate's own log; your verdict; only then the worker's report, whose closing words persuade. Then each of its concerns.

**Stage 1, spec** (does it do what the brief asked?): each criterion shown by a
test, output or capture, not by prose ("close enough" fails); only the brief's paths (`scripts/drift.py <base> <branch> --paths ...`),
unrelated work goes back; every numbered item in the diff or reported as not done.

**Stage 2, quality** (only after spec passes): risky hunks line by line (error paths, concurrency, data loss, public API); new code has
tests that fail without the change; the owning doc changed in the same branch; every number has its header (device, build, commit, n);
no guessed API, flag or endpoint names; no secrets, keys or personal data in code, config, logs, fixtures or messages; the profile's
scanners are clean; small conventional commits with the attribution line; decision-record numbers do not collide.

Over a few hundred lines, or any change to security, data loss or concurrency: that review is done by a fresh subagent with the diff
file and the brief, without your opinion, instead of yours. Do not re-run tests the worker ran on the same commit; the gate does.

Each finding goes back ONCE to the same worker, with its line or output, or is parked with a written ruling (`lead.py ruled`), never dropped, never patched by the lead. The second
miss: a fresh worker on the branch one class up (`lead.py pick <id> 1`; no `set_session_model`: a card), then re-plan or park. A fix is proved by its check, not by a new full reading.
**Pictures**: two unlabelled, asked in both orders, faults as yes or no, no scores; the answers differ: no verdict.
Verdicts: `lead.py review <id> spec=pass quality=pass`, then `lead.py set <id> status=gated gate="<log, exit code, commit>"
on="<owner>@HH:MM"`. A gate is the shipped measure (after compression, on the device, end to end), never a proxy.

## The gate

- The profile's gate: local check, CI on the pushed branch, or both in that order. Gate the integration branch; worker branches do not start CI runs.
- **A version's list closes before its first whole test round**; later commits wait for the next. Single commits run the touched test files. A newer hash ends the older ticket.
- **Batch by the queue**: one branch when nothing else waits, two to four, at most eight when many do. Red: halve the batch, never the whole again.
- Before a gate cancel superseded runs (`gh run list`, `gh run cancel`). A newer push cancels that ref's run: push the integration and
  default branch once per round. Run the doc-link check before pushing docs to the default branch.
- Small team: gate on the shipped targets, the full matrix nightly; a red nightly is fixed next day and blocks no merge.
- One fail-fast watcher per commit, in the background, polling every few minutes; read its exit code, no decision is never green. Many
  watchers empty the account's API quota (`gh api rate_limit`).
- Red: one rerun; red twice is real and goes back to the worker with the failing tail. Infrastructure (runner, cache, quota, token) is
  not the worker's fault.

## The yes, and on

- **The yes opens the switching on**: `on=` names who makes it the default and by when; the tick lists it until `on=live`. A commit that turns something on
  goes alone, never in a batch with work that stays off.
- **Low-risk lane** (`lane="low: ..."`): docs, tests, off by default, or isolated go in on a green gate and are read the same day. The permission below holds here too. Never security,
  data, a reserved branch, or where the repo wants a review first.

## Merge

Only with the user's permission (profile, `CLAUDE.md`, memory, or a yes in chat). Without it stop after step 3 and list once what is ready. Never
open a PR unless the rules or the user allow it.

1. Main checkout clean (`git -C <main> status --porcelain`) and no `<main>/.git/MERGE_HEAD`. Another lead's state: wait and retry, never
   commit, abort or reset it; or merge in an integration worktree.
2. `git -C <main> pull --ff-only`.
3. Branch behind the default branch: the worker merges it in, tests, pushes; the gate runs again.
4. `git -C <main> merge --no-ff <branch> -m "merge: <summary>"` (or the repo's style).
5. Conflict: `git -C <main> merge --abort` at once; the worker resolves it, never you in a shared checkout.
6. Push if allowed. `lead.py set <id> status=merged merge=<sha> gate=...`; follow-ups to `lead.py backlog`; start what it unblocked in the
   same turn. Tag a release only if the rules say so.
7. The default branch moves only on a device-tested build of the integrated tree when it holds commits no device has run; stream the
   device log to a file for the whole pass, never clear it unsaved.
8. **A pull request** with every CI check green and a review of its exact head commit without findings: with the user's word for it (chat, memory,
   `CLAUDE.md`) the lead merges it, or arms auto-merge pinned to that commit (`gh pr merge --auto --match-head-commit <sha>`), and tells after.
   A new commit needs a new review. Branches the user reserved (main, production) stay reserved.

## Cleanup

- A worker's session is never archived by the lead and its worktree stays while the session is not archived: the user may go on there. On
  `CLEANUP`: nothing uncommitted or unpushed, no staged or pending build uses its output (read the build manifest's source tree), then
  `git worktree remove`, and delete the branch if allowed.
- Subagent workers (`isolation: "worktree"`): remove `.claude/worktrees/agent-*` and the branch after the merge.
- Every refuted idea, with its number, into the repo's learnings file.
