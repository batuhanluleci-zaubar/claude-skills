---
name: mac-ops
description: "Run a job on the AachenUnreal MacBook (Apple M4 Pro, 14 cores, 48 GB) the safe way: one heavy job at a time, free-RAM and trainer checks before a start, the lead's memory guard, screen-detached starts. Use before any capture, editor run, training, dataset build or bench on the MacBook, or when asked whether the MacBook is free. · v2026-12-05 17:23"
---

# Mac ops: one heavy job, 48 GB, a sparse-image disk

The machine: the operator's MacBook (M4 Pro, 14 cores, 48 GB), project on `/Volumes/AachenAPFS`. Rules measured 2026-12-05.
The mini has its own skill (`mini-ops`); the PC has `pc-ops`.

## Before a start

```bash
memory_pressure | tail -1; pgrep -fl 'own-trainer/bin/python|UnrealEditor'; screen -ls; df -h ~ | tail -1
```

- Free RAM >= 30 % (`memory_pressure | tail -1`), no other trainer (`pgrep -f 'own-trainer/bin/python'`), editor not in Play.
  Stop a run that falls below 20 %.
- ONE heavy job at a time: the Unreal editor in capture OR one trainer. Editor + anything else does not fit: a 2x1-thread
  CPU prep beside an editor in Play drove free RAM to 13 % (2026-12-05).
- Never pause or resume jobs en masse: the 10:07 watchdog panic (`watchdog timeout: no checkins from watchdogd`, compressor
  at `100% of segments limit`, 23 swapfiles) came from resuming 26 SIGSTOPped trainers at once onto an editor capture at 14 % free.

## The lead's machine guard

- `Saved/lead/mem_guard.sh` under `screen lead_memguard`, log `/tmp/lead_mem_guard.log`: < 15 % free TERMs trainers;
  < 12 % free or swap > 14 GB TERMs the editor too. It fired twice on 2026-12-05 (12:15, 12:24) and held the machine.
- Check it is running before a risky row. A job's own watchdog must fire first (20 %) and poll <= 1 s for editor rows.

## Experiments and starts

- Grow a new GPU / editor experiment from the smallest case, one variable at a time, reading free RAM after each row
  (the one-family atlas leaked ~370 MB per call and ate ~35 GB in under a minute at 16 views).
- Start jobs under `screen -dmS <name> zsh -lc "<cmd> > <log> 2>&1; echo DONE-<name> >> <log>"`; never as children of a
  Claude session, never as a self-starting waiter that begins when another job ends: the lead relays each go.

## Disk

- The internal disk has ~15 GB free, which bounds swap. `/Volumes/AachenAPFS` is a sparse image on the T7: `df` can show
  ~17 GB free while `diskutil apfs list` shows ~300 GB unallocated, so a `df`-based disk guard stops early.
- Volume vanished: `bash ~/.claude/bin/remount-aachen-apfs.sh` from an internal-disk directory, at once.
- Writes to the image run at ~43-68 MB/s and Spotlight (`mds`) competes: big still streams are IO-bound. Drop
  `.metadata_never_index` into the run dir; average jitters in memory instead of writing each.

## Reference speeds (MacBook alone, [M] 2026-12-05)

Cold oracle (65k, 15k steps) 103-118 s; warm frame 20-21 s; 5-frame key at 5000 steps ~230-260 s. A timing taken beside
another job is labelled busy and is not quoted as the machine's speed.

## Never

- Rely on the office VPN (IPSec "Zaubar Office"): it can drop, and a job driven over ssh to the PC or the mini dies with it.

## Report

Free RAM before and after, the check's output, the screen name, log path, whether the guard ran, and the slot the lead gave.
