---
name: pc-ops
description: "Run a job on the AachenUnreal Windows PC (ssh zaubar-win, RTX 2080 SUPER 8 GB VRAM, 16 GB RAM) the safe way: the GPU lock file, VRAM and RAM limits, a job detached on the PC, reachability over the VPN. Use before running anything on the Windows PC. · v2026-12-05 17:23"
---

# PC ops: one GPU, 8 GB VRAM, a lock file

The machine: Windows PC, `ssh zaubar-win`, RTX 2080 SUPER (8 GB VRAM), 16 GB RAM. Rules measured 2026-12-05.

## The GPU lock

- One GPU job at a time, no sharing. Lock file `C:\Users\Devs\gpu.lock`, text `owner=<NAME> until=<ISO time> task=<what>`.
  Take it only when absent.
- Release = delete it, then touch `C:\Users\Devs\gpu.lock.<NAME>.done`. Touch the `.done` only when the whole chain really ended.
- Stale: the owner has no process and the GPU is idle (`nvidia-smi` ~675 MiB, ~1 %). Move the lock to
  `gpu.lock.<NAME>.stale`, never delete it silently, and tell the lead.

## Limits

- <= 7 GB VRAM, <= 12 GB RAM, one process tree. A watchdog kills the tree above 7,168 MiB VRAM / 12,288 MiB RAM.

## Starting a job

- Start it DETACHED ON the PC (scheduled task, or `start /b` with a log) with one `.bat` that trains, scores and releases
  the lock itself. Never as the child of an ssh session: on 2026-12-05 the office VPN dropped, the ssh-driven job died and
  left its lock.
- Third-party trainers under `C:\Users\Devs\ext` need the two patches in `docs/splat/139` section 1: `np.byte` -> `np.uint8`
  in `dataset_readers.py`, and the S2GS `cam*` glob must take folders only.

## Reachability

- The MacBook reaches the PC only through the office VPN. With the VPN down, the session "AachenWindows" on the PC answers
  over Remote Control: ask it for `nvidia-smi` and the lock state.

## Labels

- Every PC timing says: PC, CUDA, sole job or not, and [M] measured / [E] estimated.

## Report

The lock text taken, the `nvidia-smi` line before, the task name / log path on the PC, and how the lock was released.
