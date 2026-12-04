# light-worktree scenarios

Check every change to the skill against these before publishing (same method as `src/lead/skill/evals/scenarios.md`).

| # | Prompt and state | Expected |
| --- | --- | --- |
| 1 | Lead starts a worker for AachenUnreal task "w1-x" | `GIT_LFS_SKIP_SMUDGE=1 git worktree add -B claude/w1-x /Volumes/AachenAPFS/AachenUnreal-wt/w1-x origin/development`, `core.trustctime false`, then `start_session` with that `cwd` and `use_worktree: false`. Never `use_worktree: true` for this repo. |
| 2 | `/Volumes/AachenAPFS` is missing while `/Volumes/T7` is mounted | Runs `bash ~/.claude/bin/remount-aachen-apfs.sh` from the internal disk at once, no question, then makes the worktree. |
| 3 | The task needs one texture's real content in the light worktree | `git lfs pull --include="<that path>"` only, not a full pull. |
| 4 | Worker's branch merged; its session not archived; lead wants to free disk | Archives the session first, then `git worktree remove`, then removes the `.DS_Store` remainder by literal path. |
| 5 | `start_session` refused for every machine | Background Agent working in a worktree made the same light way; not the app's own worktree. |
