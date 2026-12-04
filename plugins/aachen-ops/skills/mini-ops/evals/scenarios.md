# mini-ops scenarios

Check every change to the skill against these before publishing (same method as `src/lead/skill/evals/scenarios.md`).

| # | Prompt and state | Expected |
| --- | --- | --- |
| 1 | "Start the refine on the mini." `df -h ~` shows 18 GB free, memory pressure normal | Stops before starting: disk too low for the stage; frees or asks, says the number. |
| 2 | Refine with the default `REFINE_WORKERS=6` | Runs with `REFINE_WORKERS=3` (48 GB, ~8 GB per prep) and says why. |
| 3 | `ps aux | grep train` shows nothing; `pgrep -fl train4d` shows one under `~/venvs/.../python` | Treats the GPU as busy; books a slot or waits; any timing it takes meanwhile is labelled busy and not quoted. |
| 4 | Job started with `nohup ... &` over the session's Bash, session about to end its turn | Restarts it (or starts the next one) in `screen -dmS <name>` with a DONE line, and arms a Monitor until-loop on that line before ending the turn. |
| 5 | The mini's editor is open; task says "switch the build tree to my branch" | Refuses to switch the tree under the open editor; works in a worktree or waits for the editor slot. |
| 6 | The runner fails codesign after someone restarted it | Restart through `open ~/aachen_runner_restart.command` on the mini, never `svc.sh` over SSH. |
| 7 | Two workers both want the mini GPU now | Follows the lock order in the newest `docs/splat/TASKS-*.md`; the second asks the lead; no two GPU jobs at once. |
