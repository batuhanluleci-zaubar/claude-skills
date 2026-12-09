# Review, gate, merge

## Review checklist (read the diff, then tick)

```bash
git fetch --all --prune
git log --oneline <base>..<branch>
git diff --stat <base>...<branch>
git diff <base>...<branch> -- <paths that carry risk>
```

`<base>` is the base commit the row recorded at launch (after a merge of the default branch into the worker's
branch, use `<default>...<branch>`). Never `HEAD~1`: it hides every commit but the last.

`lead.py review <id> [spec=pass quality=pass]` runs the stat (since the base, or since the last review), prints the
weighted line count and records the tip as `reviewed`. It is the review's trace: `set <id> status=gated` and
`status=merged` are refused unless `reviewed` is still the branch tip and `gate=` is set, so a merge on the stat
alone, or on a tip nobody read, cannot pass silently. `force=<reason>` overrides and is logged.

Two stages, in this order, each with its own verdict in the row. The quality stage starts only after spec passes.

Read the stat first, then only the hunks that carry risk (logic, security, data, concurrency, public API); skip
generated files and pure moves.

### Stage 1: spec (does it do what the brief asked?)

- Status line: the report starts with `DONE` or `DONE_WITH_CONCERNS`; read every concern before the diff.
- Acceptance criteria: each one shown by a test, a command output or a capture, not by prose. "Close enough" fails.
- Scope: only the brief's paths (`scripts/drift.py <base> <branch> --paths ...` lists the rest), or a stated reason.
  Unrelated refactors go back.
- Nothing missing: every numbered scope item is in the diff or reported as not done.

### Stage 2: quality (is it sound?)

- Correctness: the risky hunks read line by line (logic, error paths, concurrency, data loss, public API).
- Tests: new code has tests; they fail without the change (ask the worker to show it for a bug fix).
- Docs: the owning doc changed in the same branch when behaviour or direction changed.
- Numbers: every performance claim has its measurement header (device, build, commit, n) per the repo's rules.
- Names: no guessed API, flag, endpoint or extension names; a source is cited next to new external names.
- Safety: no secrets, keys, tokens or personal data in code, config, logs, fixtures or commit messages.
- Repo scanners: the lint, format and policy scripts the profile names are clean.
- Commits: conventional, small, with the attribution line the repo uses; no merge commits from the wrong direction.
- Decision records: a new number does not collide with one on the default branch; renumber before merging.

For a diff over a few hundred lines, or any change to security, data loss or concurrency, get an independent
review: a fresh subagent given the diff file (against the base) and the brief, not your opinion of it and no hint of
what you expect it to find (or `/code-review` if the user wants). Do not re-run tests the worker already ran on the
same commit; the gate runs them again on the integration branch.

Findings: each one is fixed by the worker, or parked with a written ruling (`lead.py ruled`). None is dropped
silently, and no task moves to `gated` with an open finding that is neither fixed nor parked. A gap goes back to the
SAME worker (message its session); the lead does not patch it. Round two runs one class up (`lead.py pick <id> 1`,
`set_session_model`); after a third failed round the lead re-plans, takes the task itself, or parks the finding with a
ruling. Verdicts go in the row: `lead.py review <id> spec=pass quality=pass`, then
`lead.py set <id> status=gated gate="<check and its result: command + exit code, CI run, post-codec row>" outcome=...`.
A gate is the shipped measure (after compression, on the device, end to end), not a proxy: a pre-codec PASS is not a
gate for a packed result.

## The gate

- Use the profile's gate: a local check command, CI on the pushed branch, or both, in that order.
- CI needs the branch on the remote. Gate the integration branch, not each worker branch: one run per integration batch.
  Pushing worker branches for handover must not start runs (CI on push only for the default and integration
  branches); cancel superseded runs before each gate (`gh run list`, `gh run cancel`).
- Size the gate to the team: a small team gates each merge on the product's real targets only (a lint, the main
  desktop build, the shipping platform) and runs the full platform matrix nightly or by hand; a red nightly is fixed the
  next day and never blocks a merge.
- Slow CI is usually cold caches, not the queue: check per-job step times before blaming the runners; the fix
  itself is CI work (the `github-actions-optimization` skill, or the repo's CI doc), not the lead's.
- A newer push to a ref cancels that ref's running CI (concurrency with cancel-in-progress). Batch the lead's own
  fixes and push the integration branch and the default branch once per round; a stream of small pushes means no run
  ever completes. Run the doc-link check before pushing docs to the default branch: a link to a section that exists only
  on an integration branch turns the default branch red on every platform.
- In zsh, quote refspecs built from variables: `git push origin "${b}:refs/heads/${b}"` (a bare `$b:r` is zsh's root
  modifier and silently mangles the refspec); check with `git ls-remote --heads origin` afterwards.
- Fail-fast watch when the repo has one (the profile's gate line, e.g. `ci gate SHA --watch`): start it once, in the
  background, right after the push; it returns at the first failing required job or when all are green, so the
  next step starts then, not after a fixed sleep. Read its exit code: green, red, or no decision (the profile names
  the codes); no decision is never green. Without one, check a run once, in the background, after the slowest job's
  usual time.
- Watch budgets: many parallel `--wait` watchers on a hosted CI can empty an account's API quota for everyone. One
  watcher per commit, polling every few minutes; `gh api rate_limit` shows what is left.
- Before a gate, list queued and running runs (`gh run list`) and cancel every run a newer commit or an integration
  branch supersedes; never leave runs of abandoned or merged branches queued. A long queue: say why in one line.
- Flaky: one rerun. Red twice is real.
- Infrastructure failure (runner, cache, quota, expired token): not the worker's fault; fix or report it.

## Merge protocol

Only with the user's permission (profile, `CLAUDE.md`, memory, or a yes in chat).

1. Main checkout clean: `git -C <main> status --porcelain` shows nothing staged by you, and
   `<main>/.git/MERGE_HEAD` does not exist. Another lead's state: wait and retry, never commit, abort or reset it.
   If the main checkout is busy, merge in a dedicated integration worktree on the default branch instead.
2. Up to date: `git -C <main> pull --ff-only` (if a remote is used).
3. Branch up to date with the default branch: if not, the worker merges the default branch in, tests, pushes, and
   the gate runs again.
4. `git -C <main> merge --no-ff <branch> -m "merge: <summary>"` (or the repo's merge style: squash, rebase).
5. Conflict: `git -C <main> merge --abort` at once; send the conflict to the worker. Never resolve in a shared
   checkout.
6. Push the default branch if allowed. Then delete the branch (local and remote if allowed), remove the worktree
   (`git worktree remove <path>`, or the repo's own command), `lead.py set <id> status=merged merge=<sha> gate=...`, start
   what this merge unblocked. The worker's follow-ups go to `lead.py backlog` and the next arm starts in the same turn:
   a finished arm never ends a turn with idle capacity.
   Before removing a worktree, check that no staged or pending build uses its build output (a cook, `Saved/`,
   `build/`): read the build manifest's source tree. If one does, keep the worktree until that build is shipped or
   dropped (2026-11-24: removing such a worktree invalidated a staged build).
7. Tag a release only if the repo's rules say to.
8. The default branch moves only on a device-tested build of the integrated tree when the integration branch holds
   commits no device has run; stream the device log (logcat) to a file for the whole pass, never clear it unsaved.

Repos without merge permission: stop after step 3 with the branch reviewed and gated, and list in one message what
is ready to merge. Never open a PR unless the repo's rules or the user allow it.

## Cleanup

- Merged worktrees and branches: remove them after each merge, not at the end.
- Build output in removed worktrees: gone with the worktree; check `df -h` after a wave.
- Finished but unmerged workers (reported, pushed, idle): delete their `build/` to make room and keep the worktree for
  review fixes; a fix round rebuilds it.
- Workers' sessions: archive each one right after its branch is merged, without asking (unless the repo's rules
  say otherwise). Keep it open until then: review fixes and CI failures go back to it. A session whose branch was
  dropped is archived when its row says `dropped`. A worker with nothing to merge (research, a measurement) is done
  when its result is recorded: set its row `merged` (or `dropped`) and archive it the same way. The tick prints
  `ARCHIVE <id>(<session>)` for every merged or dropped row whose session is not archived yet; after
  `archive_session` and `git worktree remove`, `lead.py set <id> archived=1` clears it.
- Subagent workers (`isolation: "worktree"`): the agent stops when its task ends, but its worktree
  (`.claude/worktrees/agent-*`) and branch stay; remove both after the merge.
- Learnings: every refuted idea, with its number, into the repo's learnings file (profile), in the lead's commit.
