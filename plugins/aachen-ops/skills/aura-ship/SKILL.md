---
name: aura-ship
description: "Ship an AachenUnreal build to the XREAL Aura puck the project's way: archive through the release store, deploy with smoke, one batched device pass, distribute to testers, roll back by name. Use for put it on the puck, deploy, device pass, cook and deploy the flipbook, distribute to Firebase, or go back to the old build. · v2026-12-05 17:23"
---

# Aura ship: release store, deploy, device pass, distribute, rollback

The authority is `docs/androidxr/41-aura-releases.md` (section 0 is the one-screen table). For a 4D splat book the
stages are in the header of `Scripts/rotrud_splat/flipbook_runner.sh` and `docs/splat/114-oracle-flipbook.md`. Read
those; this skill is the order and the rules that bit.

## Before touching the puck

1. `adb devices -l`: take the USB serial (`Android_XR_Puck`, product `axros`), not the `ip:5555` line. Note battery
   and thermal status (`adb shell dumpsys thermalservice | head`); a puck already at thermal status >= 3 gets its number
   labelled, not a soak.
2. Who holds the device: `python3 Scripts/shared/coord.py status`. A live foreign Aura lease means ask that session
   (or the lead) for a slot; never deploy into another session's timed run. `deploy` checks the lease itself (exit 3
   names the holder).
3. `python3 Scripts/androidxr/release/aura_release.py status` tells what the puck runs (APK + OBB hashed on the device).

## Build into the store, never into a bare slot

- Every puck build goes through the store (`Saved/AuraReleases`): `build_code_only.sh` / `cook_rotrud2.sh` archive by
  themselves (never `ARCHIVE=0` for a build that may reach the puck). A 4D book: `flipbook_runner.sh <stages>`
  (`segments` with `SEGVAR` / `SEGNAME`, `git`, `cook` with `KILL_EDITOR=1`); the editor must be closed for `cook`.
- No MacBook build while a timed run measures on the MacBook. Merge C++ / `.usf` only with no editor on the main
  checkout.

## Deploy and the device pass

1. `aura_release.py deploy <id|latest|v1.x.y> --serial <usb serial> --smoke`. A failed smoke marks the build bad;
   `previous` then skips it.
2. ONE integrated device pass per wave, not one per change. Stream logcat to a file for the whole pass
   (`adb -s <serial> logcat > Saved/<dir>/logcat_<stamp>.txt`), drive scenes from the app menu, and report per scene:
   plays yes / no, fps median, ms, and the build id.
3. Never: the FPS panel, a leftover `AuraBench/suite.json` (it quits the app), a thermal soak unless asked, flashing the
   demo puck. 72.0 fps is the bar; 71.7 is not 72.

## Distribute and roll back

- Only after a clean pass: `aura_release.py distribute <id>` (Firebase App Distribution, project `aachen-sync-zaubar`,
  group `qa`). Report the build id and the numbers.
- "Go back to the old build" = `aura_release.py rollback` (or `--to <ref>`), or Aura Admin > Builds. Never rebuild an
  old commit first.
- Moving `main` ("merge et", `Scripts/shared/git_flow.py merge-main`) is the lead's or the operator's word, after the
  integrated tree passed on the device.

## Report

Build id, deploy result (smoke yes / no), per-scene plays + fps median + ms, battery and thermal at start and end, the
logcat file path, distribute yes / no. A number without its build id and device state is not a result.
