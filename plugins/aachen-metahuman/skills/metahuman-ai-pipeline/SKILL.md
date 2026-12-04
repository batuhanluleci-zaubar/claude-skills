---
name: metahuman-ai-pipeline
description: "Build MetaHumans from captured footage and drive their faces from video or audio, headlessly on macOS. Use when asked to make a character from a photo or a person, to animate a MetaHuman face with AI, for MetaHuman Identity, MetaHuman Performance, mono footage, audio-driven animation, AutoRig, or MetaHuman Creator. Contains the verified Python surface and the two places the obvious approach does not work. · v2026-12-04 11:58"
---

# MetaHuman: character from capture, animation from video or audio

Everything here was read off the live `unreal` module or off Epic's own scripts shipped inside the
engine — nothing is inferred from documentation.

## Epic ships the scripts. Read them before writing your own.

    <UE>/Engine/Plugins/MetaHuman/MetaHumanAnimator/Content/Python/
        ReadMe.txt                        the constraints, in Epic's words
        create_capture_data.py            footage  -> CaptureData
        create_identity_for_performance.py CaptureData + neutral frame -> Identity
        process_performance.py            Identity + CaptureData -> facial performance
        process_monocular_performance.py  ORDINARY VIDEO -> facial performance
        process_audio_performance.py      audio -> facial performance
        export_performance.py             performance -> AnimSequence / LevelSequence
        utility_functions_MH.py

## ⛔ Two things the obvious approach cannot do

**1. You cannot build a MetaHuman from an arbitrary photograph.** Epic's own ReadMe: *"an identity
can only be created using footage capture data (using mesh as input parameter to create an identity
is not supported)"*. `MetaHumanIdentityPose.set_capture_data` accepts a `FootageCaptureData`, and a
valid one carries camera calibration, device class and depth or stereo metadata — not a JPEG. Tried
here: a still image staged as a one-frame `ImgMediaSource` inside a `FootageCaptureData` gets as far
as the Identity and a promoted frame, then reports **`is_capture_data_valid() == False`** and
`load_default_tracker() == False`. The asset graph builds; the tracker refuses the input.

  * **For a likeness**: capture the person with LiveLinkFace on an iPhone (or an HMC rig) and ingest
    with `create_capture_data.py`. That is the supported route and it is scriptable.
  * **For an approximation from a picture**: use the parametric route below. It will not be a clone.

**2. AutoRig and Identity creation need the engine running and an Epic login.** Again Epic's
ReadMe: the identity script *"requires the engine to be running in the background in order to
validate the EULA and MetaHuman service authentication"*. `MetaHumanIdentity` exposes
`log_in_to_auto_rig_service`, `is_logged_in_to_service`, `is_auto_rigging_in_progress` and a
finished-delegate — the login is a browser flow, so a commandlet cannot complete it. Everything
before AutoRig is local.

## ✅ What DOES work headlessly, and is the most useful part

### Facial animation from video — WORKS ON macOS, measured 2026-09-12

**926/926 frames solved from an iPhone take on an M4 Pro**, 260 curves, gate passed. Use
**`Scripts/metahuman/ingest_and_solve_face.sh "<take folder>"`**.

⛔ **Do NOT use Epic's `create_capture_data.py` / `process_monocular_performance.py` on macOS.**
They drive `MetaHumanAnimator/MetaHumanCaptureSource`, **deprecated in 5.7**, whose Mac media reader
is a 19-line stub (`MetaHumanMediaSourceReader_Apple.cpp`: `checkf(false, "not supported on this
platform")`) against 593 real lines on Windows. Epic's own build file says
*"Footage retrieval only works on Windows platforms for now."* Running it **hard-crashes the editor**
(`SIGSEGV in FLiveLinkFaceTakeDataConverter::ConvertMovToWav`, worker thread, no chance to save) and
CrashReportClient then inherits port 8000 so MCP looks dead.

The live system is `VirtualProduction/CaptureManager`, whose Mac dylibs Epic ships. Recipe:

1. Enable `CaptureManagerCore/App/Devices/Editor` in the .uproject (done here), restart the editor.
2. Turn the third-party encoder on, **by C++ property name** — `dir()` does not list these
   config-only UPROPERTYs and snake_case fails; the class has no `save_config`, so persist it in
   `Config/DefaultEditorPerProjectUserSettings.ini`:
   `s = unreal.CaptureManagerEditorSettings.get_capture_manager_editor_settings()`
   `s.set_editor_property("bEnableThirdPartyEncoder", True)`
   `s.set_editor_property("ThirdPartyEncoder", <FilePath "/opt/homebrew/bin/ffmpeg">)`
   Without it the ingest refuses the .mov with *"Consider enabling Third Party Encoder…"*.
3. `unreal.CaptureManagerIngestBlueprintLibrary.ingest_live_link_face_sync(take_dir, params)`
   → `(UFootageCaptureData, FText error)`. ~116 s for 929 frames. Siblings:
   `ingest_mono_video_sync`, `ingest_take_archive_sync`, `ingest_stereo_video_sync`,
   `ingest_calibration_sync`, `find_take_directories`.
4. Performance with `MONO_FOOTAGE` + that asset, `set_blocking_processing(True)`,
   **`start_pipeline(True)`** — the argument is load-bearing; with none it returns
   `StartPipelineErrorType.NONE` and processes **zero** frames.

⚠️ **A hand-built `FootageCaptureData` does not work**: four attempts, `can_process=True`, then 0
frames with no error and nothing in the log even at VeryVerbose. A hand-authored `.mhaical`
calibration changed nothing. Let the ingest build the asset.

⚠️ **Take modes.** A MetaHuman Animator take carries `depth_data.bin`, `depth_metadata.mhaical` and
`"calibrated": true`; a video/ARKit-mode take carries none of them and they look identical in Finder.
Check with `Scripts/metahuman/check_llf_take.sh`. Depth is a quality upgrade, not a requirement —
the video-mode route above is what produced the measured result.

**Video beats audio, same take, measured:** 150 vs 106 moving curves, mouth 102/172 vs 68/172,
eye 18/41 vs 8/41, HeadRoll 31.0 vs 16.8.

### Facial animation from audio alone

`DataInputType.AUDIO` — verified working in this project: `Scripts/spatial180/build_face_performance.py`
produced `AS_FaceVoice`, 540 frames, 260 curves, 33 of 80 sampled curves moving.
⚠️ `StartPipeline` asserts in a commandlet (`SlateApplicationBase.h:561`) and
`-AllowCommandletRendering` does **not** fix it — drive it from the live editor's console instead:
`py "<abs path>"` typed into the status-bar box.

### Export

`export_performance.py --export-anim-sequence` works headless. Level-sequence export needs the
editor, by Epic's own note.

## 🔥 The trap that makes a solved face do nothing

An audio or video solve produces **curves, not bones** — `AS_FaceVoice` carries exactly one bone
track (`root`) and 260 float curves. The MetaHuman face has no body pose of its own: `Face_AnimBP`
copy-poses it from the Body, and `ABP_Face_PostProcess` (RigLogic) turns the curves into expression.

* Put the animation on the **Face component in Sequencer** and the head leaves the body — the
  section runs in custom mode and replaces `Face_AnimBP`.
* Write the curves onto the **Body** animation and hope copy-pose carries them: it does not.
  Measured on rendered frames, mouth motion correlated with the voice at **|r| = 0.16**, flat, no
  peak — the curves never reach RigLogic.
* **What works: drive the Face COMPONENT directly in single-node mode with the solved animation.**
  The face deforms (face region moves 2.835/255 against a static control at 0.444, a ratio of 6.4)
  and the head stays on the body, because the placement comes from the face mesh's post-process
  graph rather than from `Face_AnimBP`.

## ⚠️ And the trap that undid the fix: the change does not persist

`Face` is a Blueprint-created (SCS) component, and setting `anim_class = None` on the level
instance **does not survive a level save**. The probe right after the save reports it back as
`ANIMATION_BLUEPRINT` with `Face_AnimBP` again — the level stores overrides, and clearing a
property back toward the Blueprint default apparently is not recorded as one.

The cost of not checking: a two-hour re-render that was byte-for-byte the same configuration.
Mouth-voice correlation before 0.169, after 0.180; mouth motion 0.930 against 0.934. Identical.

**Always read the property back in a NEW process after saving.** In the same process it reads as
set. The same lesson as the camera cut and the missing head: the level's in-memory state and what
is on disk are different things, and only the second one renders.

The fix therefore has to be applied where it persists — on the Blueprint's component template
(`<BP>_C:Face_GEN_VARIABLE`), or by giving the Face component a purpose-built AnimBP that
copy-poses AND plays the curves, rather than by clearing a property on a level instance.

## The parametric route: MetaHuman Creator in-engine

The `MetaHumanCharacter` plugin (UE 5.6+) is the in-engine MetaHuman Creator.
`MetaHumanCharacterEditorSubsystem` exposes, among others:

    GetFaceModelCoefficients / SetFaceModelCoefficients     the parametric face vector
    GetFaceLandmarks / TranslateFaceLandmarks               landmark-level sculpting
    CommitFaceState, CompareFaceState
    CommitSkinSettings / CommitEyesSettings / CommitMakeupSettings / CommitHeadModelSettings
    RequestTextureSources                                   texture synthesis
    ConformToTargetMeshes, ConformBodyToTarget, CanAutoRigFace
    BuildMetaHuman(character, params)                       assemble a full MetaHuman

⚠️ **The plugin is named `MetaHumanCharacter`, NOT `MetaHuman`** — the .uproject entry `"MetaHuman"`
enables the ANIMATOR (its .uplugin lives at `MetaHumanAnimator/MetaHuman.uplugin`); with only that
enabled a live probe finds `ConformTargetParams`/`PromotedFrameUtils` but NO
`MetaHumanCharacterEditorSubsystem`. `"MetaHumanCharacter"` (FriendlyName "MetaHuman Creator",
`EnabledByDefault: False`) was added to the .uproject 2026-09-01 and the full surface probed live
after restart. The boot log warning "MetaHuman Optional Content folder not found … limited
features" is harmless for conforming — the archetype (`/MetaHumanCharacter/Body/IdentityTemplate/
SKM_Body`, 30,455 verts) mounts fine.

### ✅ Custom-mesh conform — VERIFIED WORKING on this Mac (2026-09-01)

The photo-era "cannot build from a photograph" verdict above belongs to the IDENTITY route only.
The CHARACTER route accepts arbitrary meshes and all four primitives ran here, live-editor:

| Primitive | Measured |
|---|---|
| `conform_to_target_meshes` (archetype body, BODY_ONLY) | OK in **6.5 s** |
| `export_posed_dna` (external .dna) | **7,123,195 bytes** |
| `track_face_landmarks_from_image` (NNE, 1120×800 face) | **16 curves in 0.71 s** |
| `request_auto_rigging` (blocking, JOINTS_ONLY, cloud) | **61 s, NO browser prompt** — the editor's persisted Epic token authenticated silently; the non-US 300s-timeout regression did not hit |

Epic ships the full recipe scripts in
`<UE>/Engine/Plugins/MetaHuman/MetaHumanCharacter/Content/Python/examples/`
(`example_conform_from_custom_mesh.py` is the master copy) and test assets under
`/MetaHumanCharacter/Body/IdentityTemplate/`. Project pipeline: `Scripts/metahuman/photo2mh/`
(`run_photo2mh.sh` → fills `p2m_pipeline_job.py.template` → file bridge). Research landscape:
`docs/20-photo-to-metahuman-research-en.md`.

### The file bridge — run editor Python without MCP contention

`Scripts/metahuman/photo2mh/p2m_agent_bridge.py` registers a Slate post-tick watcher on
`Saved/Photo2MH/queue/`: drop `job_*.py` → it executes in the live editor and renames to `.done`
(`.failed` + `.error.txt` on exception); `bridge_armed.txt` is the session heartbeat. Armed on
every editor boot via `[PythonScriptPlugin] StartupScripts` in DefaultEngine.ini. Use this instead
of the status-bar `py` route whenever another agent may be using the MCP server — jobs run on the
game thread, so a long job freezes the UI for its duration.

This parametric surface remains the honest path from a picture alone: measure proportions, skin
tone, hair colour and drive coefficients. But with an AI image-to-3D mesh in front, the conform
route above is the real likeness path.

## Verified Python surface

    MetaHumanIdentity        get_or_create_part_of_class, start_frame_tracking_pipeline,
                             set_blocking_processing, is_frame_tracking_pipeline_processing,
                             log_in_to_auto_rig_service, is_logged_in_to_service,
                             is_auto_rigging_in_progress, create_dna_for_identity,
                             import_dna_file, export_dna_data_to_files
    MetaHumanIdentityFace    add_pose_of_type(type, pose), conform, initialize, get_poses,
                             export_template_mesh, has_dna_buffer, is_conformal_rig_valid
    MetaHumanIdentityPose    add_new_promoted_frame, set_capture_data, load_default_tracker,
                             is_capture_data_valid, fit_eyes
    FootageCaptureData       image_sequences, camera_calibrations, views, metadata, depth_sequences
    ImgMediaSource           set_sequence_path
    IdentityPoseType         NEUTRAL, TEETH, CUSTOM
    MetaHumanPerformance     input_type, audio, identity, start_pipeline, can_process,
                             set_blocking_processing, get_number_of_processed_frames,
                             can_export_animation
    MetaHumanPerformanceExportUtils
                             export_animation_sequence, export_level_sequence,
                             get_export_animation_sequence_settings

⚠️ `add_pose_of_type` takes the type **and an already-constructed pose object** — it attaches, it
does not create. Build it with `unreal.new_object(unreal.MetaHumanIdentityPose, outer=face)` first.

⚠️ `create_asset` returns `None` when the asset already exists and `delete_asset` does not always
succeed on a loaded one, so a second run fails with a misleading message. Load what is there.

## In this repo

    Scripts/metahuman/ingest_and_solve_face.sh  THE video route: take folder -> AnimSequence,
                                              measured 926/926 frames on macOS
    Scripts/metahuman/check_llf_take.sh       is this take MetaHuman Animator mode or video mode?
    Scripts/metahuman/DEPRECATED_video_to_face_animation.sh   the dead end, kept as the record;
                                              it refuses to run because it crashed the editor
    Scripts/metahuman/photo_to_metahuman.py   the Identity route, gated stage by stage; it reports
                                              exactly where a still image stops being acceptable
    Scripts/spatial180/build_face_performance.py   the audio route, working
    Scripts/spatial180/build_body_with_face_curves.py   the curve-transplant idea that does NOT work,
                                              kept as the record
