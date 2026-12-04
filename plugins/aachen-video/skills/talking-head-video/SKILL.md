---
name: talking-head-video
description: "Render a video of Rotrud (the MetaHuman in L_RotrudXR2_Creator) performing with her voice, the camera working around ANY region of her - head, mouth, eyes, hairline, ears, hair from behind, bust, collar, hands, waist, gown, hem, back, the whole figure - or flying through several regions in one clip (a tour), on the Mac in UE 5.8: as the XREAL Aura shows her (Android renderer under the Aura Preview, with the device layer), as the cinematic shows her (desktop renderer), or both compared - side by side, one picture cut by a line (split / wipe), or with a colour-difference heat map - plus a per-region report of how far the two renderers are apart. Use when asked for a video of the mouth movement, a talking-head or lip-sync clip, a 360 / orbit / turnaround video, a video or comparison of her hands, jewellery, gown, hair or whole body, a general Android-against-cinematic comparison video, a clip for client feedback instead of a capture on the Aura, a video of a look variant without saving materials, or \"where do the two renderers differ most\". · v2026-12-04 11:58"
---

# Talking-head video: Rotrud performing, the camera around her head or any other region of her

Runbook and every measured number: [docs/androidxr/31-talking-head-video.md](../../../docs/androidxr/31-talking-head-video.md).
Tool `Scripts/androidxr/talking_head_video.py` (outside the editor, `/opt/homebrew/bin/python3.13`), its editor job
`Scripts/androidxr/talking_head_capture.py` (through the file queue; never run it by hand). Level `L_RotrudXR2_Creator`,
sequence `SQ_RotrudXR2_Creator` (60 fps, frames −144 … 1596, her voice from frame 36).

## Commands

```bash
PY=/opt/homebrew/bin/python3.13; T=Scripts/androidxr/talking_head_video.py
$PY $T render --name <clip> [--frames A-B] [--step 2] --side aura|desktop|both --path arc|orbit360|mouth [--capture live|pinned] \
              [--distance cm] [--size 1280x720] [--aura-py "<script>|<args.json>"] [--aura-cmds "cmd;cmd"]
$PY $T render --name <clip> --side both --region hand_r [--distance cm] [--swing deg] [--front deg] [--move arc|orbit|static|push]
$PY $T render --name <clip> --side both --tour overview|face|hair|jewellery|outfit|scan|r1,r2,... [--blend s] [--weights w1,w2,...] [--zoom x]
$PY $T regions                                                     # every region and tour, with its distance, move and target
$PY $T encode --name <clip> --layout aura|desktop|side_by_side|split|wipe|diff   # mp4, H.264 yuv420p, her voice muxed in
$PY $T sheet  --name <clip> --layout ...                           # 8 frames of the mp4, one JPG: Read it
$PY $T contact --name <clip> [--layout diff] [--per 2]             # stills per region straight from disk (no mp4, a half-rendered clip is fine)
$PY $T report --name <clip>                                        # per region: colour difference, lightness, worst frame; "cameras apart"
$PY $T verify --name <clip>                                        # black frames, stale poses
$PY $T render --name <p> --side both --region hem --frames 614-634 --capture pinned --py-shot "<probe.py>|<args.json>"   # MEASURE at pinned frames, both sides
$PY $T status [--name <clip>]                                      # frames on disk, seconds per frame, device-layer evidence
$PY $T info | passage [--seconds 11] | probe --name <p> --side aura|desktop
```

Output: `Saved/AuraPreview/talking_head/<clip>/` — `<side>/f_<frame>.png`, `<clip>_<layout>.mp4`,
`<clip>_<layout>_sheet.jpg`, `clip.json` (the clip's values and every chunk's record). Never in git.

- **Default passage: frames 576–1235, step 2 → 330 frames, 30 fps, 11.0 s.** Of every 11 s window of the 26 s take it
  has the most jaw travel and 67 % voiced frames (the whole take: 39 %), and it holds the mouth frames of
  [doc 30 §6.1](../../../docs/androidxr/30-client-feedback-2026-10-10.md): 606, 660, 684, 700, 882, 925, 1200.
- **Sides.** `aura` = Play under the Aura Preview (Android renderer + device layer + the shipped `aura.Mouth.*`
  strengths) — what the Aura shows. `desktop` = plain Play, Lumen — the cinematic look. `both` renders one after the
  other; `side_by_side` puts desktop left, aura right, labelled "Cinematic (desktop renderer)" / "XREAL Aura (Android
  renderer, Mac preview)".
- **Paths** follow the head's POSITION per frame, never its rotation: `arc` ±50° around the front, 45 cm, mouth height
  (the one for mouth feedback); `orbit360` one full turn, 55 cm; `mouth` ±20°, 28 cm in front of the mouth.
- **Capture: `live` is the default** (a new clip), `--capture pinned` the old way. Live: the take PLAYS inside Play at
  a fixed time step (`t.OverrideFPS`: one tick = one video frame), every drawn frame is grabbed and named by the frame
  the player was on - one tick a frame, cloth / hair / earrings move as in the app. Both sides of an 11 s clip:
  **4.5 min** (pinned: 12). Pinned: every frame pinned and given 12 / 16 ticks - slow, physics settles into each pose,
  a still is repeatable to the grey level: use it for an A/B of two looks on stills. A clip keeps its capture.
- **Regions** (`--region`, instead of `--path`): the same camera around a point built PER FRAME from her own joints -
  `head mouth eyes hairline crown ear_r ear_l hair_back bust collar hand_r hand_l hands waist gown hem back full turn`
  (`regions` prints distance, move, front and target of each; the presets are `REGIONS` in the tool). Azimuth 0 = her
  front, **positive = her LEFT**. An ear, the hairline, the crown live in the SKULL's own frame (they stay put when she
  turns or tilts); the ears also follow the head's turn, so they stay in profile. One region takes `--distance`,
  `--swing`, `--front`, `--move`, `--elevation`.
- **Tours** (`--tour`): several regions in ONE clip, each an equal share of the frames (`--weights`), the eye FLYING
  from one region's camera to the next around every border (`--blend` seconds, default 0.8; 0 = cuts) while the take
  and her voice run on. Presets: `overview` (full > gown > hand_r > bust > head), `face`, `hair`, `jewellery`,
  `outfit`, `scan` (one slow rise from the floor to her face); or any list `r1,r2,...`. A region's name stands under
  the picture (`--no-captions`). Five regions in the default 11 s are 2.2 s each: for a calmer tour give more frames
  (`--frames 456-1355` = 15 s) or fewer regions.
- **Comparing** (`encode --layout`): `side_by_side`; `split` = ONE picture, the cinematic left of a line and the Aura
  right of it (same eye, so the picture continues across the line); `wipe` = that line sweeping; `diff` = cinematic |
  Aura | a heat map of their CIE76 colour difference (dark under 5, yellow at 15, red from 35). **`report`** gives the
  numbers per region - mean dE of the picture and of its middle, the lightness the Aura stands above the cinematic,
  the frame that differs most (with a sheet of those frames) - and **"cameras apart"**: both sides must have been
  shot through the same eye (0.00 cm measured); more than 1 cm means a target names a joint one renderer does not
  evaluate. **`contact`** is the same comparison as a sheet of stills, without encoding.
- **Resumable, chunked.** Frames on disk are skipped; one Play run shoots for at most `--budget` s (200), then Play ends,
  the preview is left through Exit & Restore, the lock is released for `--gap` s (25). Interrupted? Run the same line.
- **Look variants** (teeth, mouth) without saving a material: another `--name` plus `--aura-py` / `--aura-cmds` —
  the same meaning as `LOOKC_AURA_PY` / `LOOKC_AURA_CMDS` of `look_compare.py`; applied in every chunk, recorded in
  `clip.json` (`side_py`, `cmds`). Both parts of `--aura-py` may be relative to the project.

  ```bash
  # the slot and parameter names, read inside the Android side's Play world (3 frames, 10 s of editor time)
  $PY $T render --name v_list --frames 684-688 --side aura \
      --aura-py "Scripts/androidxr/probes/play_list_slots.py|Saved/AuraPreview/talking_head/_args/list_teeth.json"
  # a teeth variant over the default passage beside the cinematic th_arc already has: only the Android side is
  # rendered (about 2 min), the desktop stills are copied from th_arc (same frames, same camera)
  $PY $T render --name th_teethB --side aura --path arc --desktop-from th_arc \
      --aura-py "Scripts/androidxr/probes/play_set_scalar.py|<args.json>" [--aura-cmds "aura.Mouth.TeethBrightness 1.2"]
  $PY $T encode --name th_teethB --layout side_by_side && $PY $T sheet --name th_teethB --layout side_by_side
  ```

## Measured

2026-10-11, this Mac, 1280x720, shader cache warm (`status` prints the last run's numbers):

| Side | Per frame | Default passage (330 frames) | Ticks (pose / settle) |
|---|---|---|---|
| `aura` | **0.37 s** | 127 s, one chunk | 3 / 12 — from 12 ticks the still is exact (two renders of one frame differ by ≤ 1 grey level) |
| `desktop` | **1.9–2.1 s** | 783 s of Play in FOUR chunks; 14 min with the gaps, longer when other sessions hold the editor | 3 / 16 — at the renderer's own noise floor (two renders of one frame differ by 0.4 grey levels: grain, Lumen) |

The table above is the PINNED capture. **Live capture (the default), 2026-10-12, the editor alone:** the `overview`
tour (5 regions, 330 frames, both sides) took **4 min 28 s** — Android side 70 s (0.179 s a frame), cinematic side
146 s in one chunk (0.369 s a frame); the same clip pinned took 12 minutes. Encoding 15–47 s a layout; `report` 7 s.
The two sides' cameras were 0.00 cm apart in every frame, and a live still shows the frame it is named after (13 of 13
matched against pinned stills, both sides).

Each chunk adds its Play start (Android 3.5 s, desktop 12.5 s), a warm-up before its first still (2 s / 5.6 s) and
the wait before Play may end (3 s / 17 s). Say these numbers BEFORE a long run. `probe --name <p> --side aura|desktop` measures the settle again (after a change
of level look, renderer settings or picture size); `--settle` / `--pose` set them for a clip.


## The shared editor — what the tool does by itself, and what you must not do

- Every editor job runs under `Saved/AndroidXR/.lock_video`; none starts while another `.lock_*` exists; the tool
  waits (bounded by `--lock-wait`) while the editor is down or locked, and never holds the lock longer than about
  `--budget` + 20 s (measured: 215–220 s). Do not wrap it in a lock of your own, do not start two `render` runs at once.
- It refuses to start when Play runs, when the Aura Preview is on, or when another level is open — somebody else is
  capturing. It never launches, closes or builds the editor, never switches the level (only with `--load-level`, for
  an editor that is yours alone), saves nothing.
- Verify by the files: `status`, the sheet, `verify`. Never by exit status alone.

## Traps

- **The desktop side inherits the Android side's console variables.** The device layer's C++ actor sets
  `r.MorphTarget.Enable 0` (and `r.HairStrands.Simulation 0`) at every Android BeginPlay and nothing puts them back, so
  plain Play afterwards draws the lips without their corrective shapes. The tool's desktop side sets
  `r.MorphTarget.Enable 1` for its own Play and restores the old value at the end of the chunk; `--desktop-as-is`
  switches that off. `look_compare.py`'s desktop side does not do it.
- **The device's resolution tier is not in the clip.** This close to her head the device layer draws the Aura at
  75–90 % screen percentage (`xr.SecondaryScreenPercentage.HMDRenderTarget`); the Mac preview has no such target and
  draws 100 %. The device is softer than the clip — say so when the clip stands in for a device capture.
- **Console variables from `--aura-cmds` / `--desktop-cmds` are put back after every chunk** (unlike
  `LOOKC_AURA_CMDS`). A console command is not: name its reset.
- **A clip's values are fixed by its first `render`.** Another distance, path, passage or look variant = another
  `--name`; the tool refuses to mix.
- **The voice is the sequence's own SoundWave, exported once** (`_audio/SW_Audio_MySlate_43.wav`). Its import source is
  gone from this disk and nothing under `Data/audio/` is this take. A clip keeps the audio section it was made
  with (`clip.json`): after a new take make a new clip.
- **A region may name only joints BOTH renderers evaluate**: the Body's limb chain (pelvis, spine, neck, head, arms,
  hands, legs, feet) and, of the Face, `head`, the two eye joints, the upper teeth and the lips. A facial joint the
  device face LOD drops reads (0, 0, 0) on the Android side, and the two sides' cameras part. That is why ears and
  hairline are offsets in the skull's frame (built from head + the eyes) and not `FACIAL_*_Ear`.
- **The background decides the whole-picture dE.** The floor's reflections differ between Lumen and the mobile
  renderer far more than she does (hem view: dE 13.7 over the picture, 9.5 in its middle). Read `dE mid` for her, and
  the heat map for WHERE.
- **Judge cloth, hair and earrings on a LIVE clip.** A pinned clip gives each frame a few ticks (12 / 16): physics
  settles into every pose, and with a large `--step` the hem lags. Live, the eye follows one video frame late (33 ms,
  both sides alike) and two renders of one frame are not identical where physics differs.
- **`--py-shot` is the way to MEASURE a difference between the two sides** (pinned capture only): the script runs on
  both sides at every pinned frame right before its still, gets `unreal, gw, SIDE, ARGS, SHOT, KEEP`, and its `RESULT`
  lands in the shot's record (`_chunks/*.json`, key `py`). It may change the Play world between frames (`ARGS` steps by
  `SHOT["index"]`). That is how the gown's hem was traced to the floor's paper-thin collider (doc 30 §6.18).
- **Play is ended only after a wait in SECONDS** (20 s after plain Play's last still, 6 s under the preview, then a
  garbage collection): on 2026-10-12 the editor died in `EndPlayMap` after the old 180-tick wait, which was 7.7 s.
- **`actor.get_sequence_player()` does not exist in Python** (a BlueprintGetter): `get_editor_property("sequence_player")`.
- **`orbit360` shows the back of her head for half of the clip** — for mouth feedback use `arc` (or `mouth`).
- **Evidence that the Android side is the Android side**: `status` → "device layer logged in N of N" chunks; the line
  is `AURA_DEVICE_LAYER applied: …` between the chunk's `THV_CHUNK_BEGIN` / `THV_CHUNK_END` markers in
  `~/Library/Logs/Unreal Engine/AachenUnrealEditor/AachenUnreal.log` (not `Saved/Logs`). The desktop side logs
  `AURA_DEVICE_LAYER desktop feature level: nothing applied`.
- **Play must not end right after a still**: the job waits 180 ticks before it ends Play (17 s per desktop chunk).
- **zsh does not word-split `$VAR`**: pass `--aura-py "<script>|<args.json>"` as one quoted argument.

