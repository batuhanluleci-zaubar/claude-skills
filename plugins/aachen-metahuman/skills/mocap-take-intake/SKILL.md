---
name: mocap-take-intake
description: "Bring new performance-capture takes off the iPhones and prove their sync BEFORE any MetaHuman solve - pull every Live Link Face take from the helmet and tripod phones over USB, pair helmet with tripod by the voice, measure the clap, the offset, drift, both video clocks, voice levels and a transcript, and review the pair side by side clap-aligned in Unreal. Use when the operator says new takes are on the phone(s), connects an iPhone, asks to bring in / import / pull MySlate takes or Live Link Face / Live Link Hub videos, mentions the helmet + tripod (two-phone) system, the clap, sync between the phones, or asks to analyze a take's audio before processing. Runs before the metahuman-mocap skill, never after. · v2026-12-04 11:58"
---

# Mocap take intake: phones → pairs → sync proof → review, then the solve

The operator's rule (2026-10-15): **nothing is ingested or solved straight off the phone, and the sync
must not slip anywhere.** Doc: [docs/rotrud/37-two-phone-take-intake.md](../../../docs/rotrud/37-two-phone-take-intake.md).
Tool: `Scripts/rotrud_perf/take_intake.py` (runs itself in `Saved/TakeIntake/venv`).

## The order — every time

1. **Pull** — `python Scripts/rotrud_perf/take_intake.py pull`. Every USB iPhone, every take in Live
   Link Face → `Data/rotrud_capture/<take>/`. Ask the operator to plug in each phone, unlock it and tap
   *Trust*. Takes already pulled are skipped. Commit them (the `.mov` and `depth_data.bin` are LFS).
2. **Pair** — `... pair --prefix <yyyymmdd>`. Helmet = has `depth_data.bin`. Paired by the voice, so a
   wrong pairing shows as a low r. Each helmet needs a tripod partner.
3. **Analyze** — `... analyze <helmet take> --transcribe`. Read the `.md` it prints and report it in a
   short table: verdict, offset helmet − tripod, drift, clap times, both fps, voice SNR / clipping, what
   is said. **FAIL = stop**: wrong pair, or not one performance (then `speech_dtw.py` + `combine_takes.py`,
   doc 29 §4). WARN = say which gate and what it costs.
4. **Review** — `... review <helmet take>`. No ingest, no freeze, but it switches the editor's level, so
   never during a solve. Tell the operator where it is (`/Game/Aachen/Maps/L_Review_<name>`,
   Sequencer parked on the clap, Space plays) and look together: the clap frame, the start, **lips vs voice**.
   Verify it yourself first with `EditorAppToolset.CaptureEditorImage` at the clap frame.
5. **Process** only after the operator's go: skill `metahuman-mocap` (doc 29). Face + voice from the
   helmet (depth, `--identity`), body from the tripod; the body goes on the helmet's clock with the
   report's offset; the tripod's body anim MUST be retimed from its own `frame_log`. Announce the editor
   freeze before queuing (ingest ~1.9 frames/s, solve ~2 s/frame with body). After the solve:
   `probes/eye_vergence.py` on the helmet face.

## Measured facts that decide arguments (2026-10-14 takes)

- **Tripod iPhone17,1 = 59.973 fps with a 66.7 ms first-frame gap**: played at a flat 60 the body is
  50 ms early at the start, 73 ms by the end of 52 s. The helmet (iPhone16,1, 30 fps) is within 1.8 ms.
- **Audio clocks agree** (1-146 ppm): one constant offset per pair is enough when drift ≤ 8 ms.
- **.mov video pts follow `frame_log`; the .mov's AUDIO start time does not** (tripod clap 65-82 ms late
  with it, within a frame without it). Use raw audio, sample 0 = `V,0`. ⚠️ `mh_mocap.stages.audio_delay`
  still applies the container value (0 on MySlate_12, 33 ms on 9/10) — open item, check lips first.
- **Timecodes are useless across the phones** (1 h 04 min apart). Sync = clap + voice (GCC-PHAT).
- **Voice comes from the helmet** (SNR ~61 dB vs ~40 dB on the tripod).

## Traps

- A zip in the iPhone's **Files › Downloads** cannot be read over USB — pull from Live Link Face itself.
- Windows needs the **Apple Devices** app running (usbmuxd on 127.0.0.1:27015); `pull` starts it,
  `winget install 9NP83LWLPZ9K` installs it. Windows' own "Apple iPhone" device only shows DCIM.
- Never read a take into memory: a 1.3 GB `get_file_contents()` raised MemoryError and the open editor
  died at the same moment. The tool streams 4 MB reads and checks every size.
- The review's `FileMediaSource` paths are absolute and media playback is not frame-locked: it is the
  eye check, not the deliverable.
- Every number reported names its source take and is read off the report, never estimated.
