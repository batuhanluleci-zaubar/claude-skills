---
name: mini-ops
description: "Run a job on the AachenUnreal Mac mini (ssh aachen-mini) the safe way: check disk, memory and who holds the GPU and the editor, start it in a detached screen, arm a wake-up on its done line, and take the lock order from the day's TASKS file. Use before any capture, train4d, refine, pack or build on the mini, or when asked whether the mini is free. · v2026-12-05 17:23"
---

# Mini ops: one GPU, one editor, 48 GB

The machine: Mac mini ZAUBAR-RENDER, M5 Pro 48 GB, `ssh aachen-mini`. Runbook `docs/tooling/37-build-machine.md`; the
machine rules of the splat work are in `docs/splat/131-one-machine-4d-roadmap.md` section 1.1 and "Rules that bit" in
the newest `docs/splat/HANDOFF-*.md`. Today's lock order on the mini is in the newest `docs/splat/TASKS-*.md`.

## Before starting anything

Run one read-only check and keep its output for the report:

```bash
ssh aachen-mini 'df -h ~; memory_pressure | tail -1; pgrep -fl "train4d|train.py|clod|UnrealEditor|cook" ; screen -ls; ls ~/UnrealEngineProjects/AachenUnreal/Saved/_coord/ 2>/dev/null'
```

- **Disk:** `df -h ~` before every capture (stills are ~3 GB per camera pass; delete them after the dataset is built).
- **Memory:** keep >= 25 GB free for a new stage; refine preps are ~8 GB each, so `REFINE_WORKERS=3` on this machine,
  never 6.
- **GPU:** one `train4d` / `train.py` / `clod` at a time. Find jobs by full command line (`pgrep -fl`), not by `ps`
  names: a train4d under a long venv path hides from a short grep.
- **Editor:** one editor per machine. The twin lock is `Saved/_coord/twin.lock`; capture scripts wait for it. Leases:
  `python3 Scripts/shared/coord.py status` / `check` / `lease`.
- **Lock order:** take the slot the TASKS file gives; a job outside it asks the lead for a slot first (owner, start,
  end in the ledger).

## Starting a long job

- `ssh aachen-mini 'mkdir -p ~/logs; screen -dmS <name> zsh -lc "<command> > ~/logs/<name>.log 2>&1; echo DONE-<name> >> ~/logs/<name>.log"'`.
  `nohup` / `( cmd & )` from a Claude session dies when the session restarts; `screen -dmS` survives.
- Before ending a turn on a live job, arm a wake-up: a `Monitor` until-loop on a NEW done line
  (`ssh aachen-mini "grep -q DONE-<name> ~/logs/<name>.log"`), or run the wait with `run_in_background`. Match a line
  the job writes at the end, never a word like "done" that an earlier line may hold.
- A timing taken while another job used the GPU is labelled with the machine and the busy state, and is not quoted as
  the machine's speed.

## Never

- Switch the mini's build tree under its open editor (`build_tree.sh` refuses; 2026-10-19 left 272 files
  half-switched). No session edits in `~/UnrealEngineProjects/AachenUnreal`; work happens in a worktree.
- Restart the GitHub runner over SSH: `open ~/aachen_runner_restart.command` on the mini.
- Start a second editor, or a GPU job beside a capture, to "save time".

## Report

Machine, the check's output (disk free, memory pressure, GPU and editor holders), the screen name, the log path, the
armed wake-up, and the slot it took.
