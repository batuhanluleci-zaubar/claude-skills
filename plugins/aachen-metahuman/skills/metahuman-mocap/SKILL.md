---
name: metahuman-mocap
description: "Replace a MetaHuman's face, body and voice in a Level Sequence with a new Live Link Face take, solved with MetaHuman Animator's Markerless Motion Capture (body) and face tracking, inside UE 5.8 on Windows. Use when asked to bring in a new iPhone take, a MySlate folder, body tracking, a mocap or performance-capture take, to re-animate Rotrud (or any MetaHuman actor) from video, or to swap the animation and audio a sequence plays. Contains the tool (Tools > MetaHuman Mocap), its CLI driver, and the measured traps that make every stage fail silently. · v2026-12-11 11:09"
---

# MetaHuman Mocap: a Live Link Face take into the shot's sequence

**First the intake (skill `mocap-take-intake`, doc 37):** a new take is pulled, paired (helmet + tripod),
sync-analyzed and reviewed in Unreal before this tool touches it — operator's rule, 2026-10-15.

The tool is `Tools > MetaHuman Mocap` (package `Content/Python/mh_mocap/`, doc
[docs/rotrud/29-mocap-take-tool.md](../../../docs/rotrud/29-mocap-take-tool.md)). The same code runs
from the terminal through the editor's queue bridge:

```bash
python Scripts/rotrud_perf/mocap_take.py "<take folder>"                 # all seven stages
python Scripts/rotrud_perf/mocap_take.py "<take folder>" --stages apply,measure --trim 0.6
python Scripts/rotrud_perf/mocap_take.py "<take folder>" --redo solve     # force one stage again
```

A take folder is what Live Link Face exports: `take.json`, `<slate>_<n>_iPhone.mov`, `frame_log.csv`,
`audio_metadata.json`. `take.json` gives the frame count and the fps; the tool derives every asset
name from `<slate><n>` (`MySlate30`).

## The seven stages, what each writes, and how it is verified

| Stage | Writes | Verified by |
|---|---|---|
| `ingest` | `/Game/Aachen/Characters/RotrudHeadWithoutLight/Animations/Capture/Imports/<Slate>_<n>/CD_…`, `IS_V_Video_…`, `SW_Audio_…`; PNG frames under `Saved/CaptureManagerMedia/` (~8 MB/frame) | the CaptureData has ≥1 image sequence and an audio |
| `solve` | `/Game/Aachen/Characters/RotrudHeadWithoutLight/Animations/Capture/Perf/MHP_Rotrud_<stem>` | `processed_frames > 0`, `contains_animation_data_type(FACE)` and `(BODY)` both True |
| `export_face` | `/Game/Aachen/Characters/RotrudHeadWithoutLight/Animations/Takes/AS_Rotrud_<stem>_Face` (curves on the Face skeleton) | curve count > 0 |
| `export_body` | `…_BodyPerf` + `SK_…` (pass 1, performer proportions, kept as ground truth) and `…_Body` (pass 2, on the actor's body mesh) | bone tracks ≥ 2 (a failed retarget has exactly 1, `root`) and the skeleton equals the Body mesh's |
| `retime` | `…_Face_Sync` / `…_Body_Sync` on the capture clock, only when `frame_log.csv` shows dropped frames; `apply` + `measure` then use them | every track written; length == the take's span; stored frames read back at their capture time |
| `apply` | the sequence, in place | every Face/Body section kept its animation; playback end read back |
| `measure` | manifest only | moving-curve count by region; rotation span per bone |

Everything lands in `Saved/MHMocap/<take_id>/manifest.json`, one entry per stage with its result,
seconds and any traceback. A finished stage is skipped on the next run unless `--redo` names it.

## What `apply` does to the sequence, and why it is in place

The shot's sequence (the tool's default `/Game/Aachen/Scenes/RotrudXR/Sequences/SQ_RotrudXR2_Creator`, Rotrud 2's look level's take
sequence; until 2026-11-01 Rotrud 1's `SQ_Rotrud_MySlate14`, the ONE sequence Play and MRQ shared —
docs/spatial180/26 — which carried ten cube cameras, the camera cut, the 3 s physics pre-roll
holds over `[S−144, S)`, the actor's pinned transform and the 60 fps working rate. None of that is
rebuilt. The tool points every skeletal-animation section on the `Face` and `Body` bindings (holds
included) at the new AnimSequences, puts the new SoundWave on the root audio section, sets
`start_frame_offset` on all of them to the trim, and moves every section that ended at the old
playback end to the new one. The sequence keeps its own name (MySlate14 kept its name too); the manifest says which
take it plays.

The face route is the only one that renders in a `-game` MRQ render: Face possessed, section
**not** in custom mode, slot `DefaultSlot`, the Face component left on its AnimBP. The Body section
is the mirror image, custom mode **on** (no AnimBP on that component). Never re-add a
body-carried or component-driven face route.

## Measured traps (each cost a full re-solve or an editor)

1. **The Markerless Motion Capture plugin is not bundled and not enabled by default.** It is a Fab
   plugin at `Engine/Plugins/Marketplace/MetaHumanBodyTracker_5.8`, and the project must list
   `MetaHumanBodyTracker` in `AachenUnreal.uproject`. A squash-merge dropped that entry once
   (2026-09-17): the editor then loads only the *interface* DLL, `/MetaHumanBodyTracker/` maps to no
   root, `body_tracking=True` reads back True, every frame "processes", and the solve holds no BODY
   data. The tool checks `contains_animation_data_type(BODY)` and refuses; a Python probe is
   `unreal.load_asset("/MetaHumanBodyTracker/RTG_MH_IKRig") is not None`.
2. **The processing range is saved on the Performance asset.** Not setting it means "reuse the last
   range". The tool always calls `set_processing_range(0, 2**30)` (plain ints; a `FrameNumber` raises).
3. **`start_pipeline(True)` and `set_blocking_processing(True)`** — without the argument the call
   returns `NONE` and solves nothing; without blocking it returns before any frame is solved.
4. **The body export needs two passes** (`MetaHumanPerformanceExportUtils.cpp:2772`): a one-shot
   `ExistingSkeleton` export writes one `root` track and zero motion, silently. Pass 1
   (`PerformerSkeleton`) fills the CDO's transient `SourceSkeletalMesh`; pass 2 (`ExistingSkeleton` +
   the actor's body mesh + `/MetaHumanBodyTracker/RTG_MH_IKRig`) then retargets. 342 tracks when it works.
5. **Head movement stays OFF** in the face export: on, the face head sat 10.4 cm off the body's head
   bone; and the body solve already carries head rotation, so it would be doubled.
6. **The exporter refuses to overwrite a referenced AnimSequence** — returns `None`, no Python error,
   and pops a modal that hangs the game thread. The tool nulls the sequence's references and deletes
   the target before exporting.
7. **A modal anywhere hangs the job.** "Add MetaHuman Skeleton Compatibility?" appears once per
   skeleton pair — answer *Yes*; it is suppressed afterwards.
8. **Memory on the 16 GB box.** Exporting with the Rotrud map open page-faulted D3D12 twice; the
   tool runs solve + export on `/Engine/Maps/Templates/Template_Default` (`blank_level`, default on)
   and then STOPS: loading the shot's level back into that process dies with "Ran out of memory …
   The paging file is too small" even with 112 GB of paging file (measured 2026-09-17). The CLI
   restarts the editor and runs `apply` + `measure` in the fresh process; from the menu, restart
   through `OpenEditor.bat` and use *Continue Last Take*. Dirty packages are saved before each switch.
9. **The editor freezes for the whole run.** Jobs run on the game thread; a 2987-frame take is
   ~27 min ingest + ~100 min solve (measured 2225 frames: 4598 s face+body, 283 s face only). Nothing
   is clickable meanwhile, and the other MCP agent sharing the editor cannot work either.
10. **Dropped frames desync the mouth from the voice, silently.** The ingest ignores
    `frame_log.csv` and plays the kept frames at 60 fps. `MySlate_3` (2026-10-07) kept 1428 of
    1701 frames: 23.78 s of animation under 28.48 s of audio, the mouth 4.55 s early by the end
    (`MySlate_14`/`_30` dropped 3/2). The `retime` stage fixes it; check a take's `V` rows against
    `span × 60` before the two-hour solve.
11. **Another shot's sequence**: `--sequence`, `--level`, `--actor` (e.g. `SQ_RotrudXR2_Creator` in
    `L_RotrudXR2_Creator`, actor `Rotrud_Retopo40k` = `BP_RotrudXR2`). `apply` counts the take from
    the Face section that ends at playback end, so a playback range that starts at the pre-roll
    (−144) keeps the take's full length; the actor is only pinned in a sequence with no Body binding.
12. **Job files written from PowerShell 5.1 need no BOM** (`Set-Content -Encoding utf8` writes one;
    the bridge then fails with `SyntaxError: invalid non-printable character U+FEFF`). Use
    `[IO.File]::WriteAllText(path, text, (New-Object Text.UTF8Encoding $false))`.
13. **A mono face solve carries a resting offset** (MySlate_3: browDown 0.49 on a rest frame —
    a permanent frown). Pass `--neutral-frame <export key of a rest face>`; the tool applies the
    engine's calibration formula to the keys in Python. Never switch on the Performance's own
    *Neutral Pose Calibration*: one face frame without brow curves aborted the export half-way and
    the half-written AnimSequence's compression assertion killed the editor. Curve edits go inside
    `controller.open_bracket()` / `close_bracket()` or every key re-compresses the sequence.
14. **Judge the face against the video**, side by side at the same capture time (video frame k ↔
    sequence frame `take_start + times[k] × 60`), not by curve counts alone.
15. **A helmet (depth) take** solves against a MetaHuman Identity: `Scripts/rotrud_perf/identity_from_take.py`
    (build → AutoRig → prepare), then `--identity <MHI> --solve-range a,b`. Needs the
    `MetaHumanDepthProcessing` Fab plugin in the `.uproject` and an Epic sign-in approved in the
    browser (a `-binnedmalloc3` editor has no launcher token). Solve it **on the blank level** with a
    short range: on the Rotrud level the 8 GB GPU spilled into shared memory and stalled for 55 min;
    blank level, 171 frames = 229 s. Its body comes from a tripod take of the same performance;
    a different performance can be warped onto it by speech (`speech_dtw.py` + `combine_takes.py`,
    doc 29 §4).
16. **Judge the result on the artefact, never the return value**: curve count, bone-track count,
    the measured spans, and a rendered take — a global mean reads a moving arm as noise.
17. **A helmet take where the performer looks at the helmet phone is cross-eyed, and no solve fixes
    it.** The phone sits 25-30 cm from the face: both eyes turn ~6.7° inward (at a 3-4 m tripod,
    ~0.5°). The solver reproduces that faithfully and the character reads as squinting at the
    viewer. Measured 2026-10-13 on `MySlate_43` (26-52 s, 781 frames at 30 fps): both eyes inward at
    once (min of `eyeLookRightL`, `eyeLookLeftR`) median **0.128**, p90 0.157; never outward;
    eye-look down 0.146. The tripod take `MySlate_30`: **0.0001**. Rule for every helmet shoot: the
    eye line is the **tripod lens** (eye height, 3-4 m), a mark beside the lens, script beside the
    lens, helmet screen at minimum brightness; never the helmet phone. Measure a test take with
    `Scripts/rotrud_perf/probes/eye_vergence.py` (queue job, `EYE_ANIMS`, `EYE_WINDOWS` = the
    solved range, `EYE_OUT`) - target ~0.00. The crew sheet: Two-Phone Capture Sheet artifact,
    https://claude.ai/artifact/RNprehSG8tNeqpcB74W7J3 (Eye line section).

## After the tool

- The old take had three baked corrections (`_ArmClear`, `_HeadUp`, `_EyeUp` —
  `Scripts/rotrud_perf/arm_clearance.py`, `head_aim.py`, `eye_aim.py`) for a performer who looked
  down at a script and held her hands inside the gown. They are take-specific; each script takes
  its input/output through env (`ARM_SRC/ARM_DST`, `HEAD_AIM_SRC/HEAD_AIM_DST`, `EYE_AIM_SRC/EYE_AIM_DST`)
  and has a `solve` mode that only measures. Order: `arm_clearance` (bake) → `head_aim` (bake, reads
  the arm-cleared anim) → re-apply with `--body-anim-name`. For the eyes, compare the net
  `CTRL_expressions_eyeLookUp{L,R} − eyeLookDown{L,R}` over the take against the old take
  (−0.21 = looking down, needed +0.20; MySlate_30 read +0.09 and needed nothing).
- `DeprecationWarning` is raised as an exception by Unreal's Python: read `audio_tracks`, not `audios`.
- Render with the toolbar's `VR180 Render`; `finish_master.sh` takes the sequence's own audio.
