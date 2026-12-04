---
name: spatial180-video
description: "Operator guide for rendering stereoscopic 180-degree (VR180) video out of UE 5.8 on Apple Silicon for XREAL AURA and the web — panoramic MRQ rendering, the two-camera stereo rig, hemisphere cropping, SBS packing, HEVC encoding and st3d/sv3d metadata injection. Use whenever working on 180/VR180/stereo/spatial video, the Spatial180 level or sequence, MoviePipelinePanoramicPass, equirect sheets, eye disparity, or playback on XREAL AURA / Android XR. Contains measured settings and verified traps that silently produce non-stereo or flat output. · v2026-12-04 11:58"
---

# Spatial 180 — Stereoscopic VR180 Video Pipeline

Project: **AachenUnreal** · UE **5.8.2** · **macOS Apple Silicon (Metal)** · Substrate ON, RayTracing OFF.

## ⛔ This is NOT the Gaussian-splat pipeline

There is a second, older workstream in this repo — `gaussian-splat-pipeline` — and **its guidance is
actively wrong here.** Do not carry it over. The four places it will mislead you:

| Splat pipeline says | For video the truth is |
|---|---|
| "UE is only a capture/staging tool; the deliverable is a web `.sog`" | **The deliverable IS the UE render.** A video file. |
| "Capture target is `/Game/Aachen/Maps/GaussianScene`" | That level **has no walls or ceiling** — deliberate, the shell was to come from the splat. In a headset the viewer looks up into a void. Use `/Game/Aachen/Maps/L_Spatial180_Banquet`. |
| "The 295 candle light functions are a capture blocker — clear them" | Time-varying light poisons 3DGS *reconstruction*. For video, **flickering candles are the point.** Keep them. |
| Lumen determinism cvars (`RecaptureEveryFrame=1`, `UpdateFactor=1`, `Temporal=0`) | Correct for 3DGS, **ruinous for video** — see "The cvar trap" below. |

The two share a machine and a GPU, and nothing else. They cannot run at the same time.

## The chain

```
UE scene (king animated at the banquet table)
  └─ MRQ legacy panoramic pass, ONE eye per job          Scripts/spatial180/render_clip.sh
       └─ 360x180 equirect sheet
            └─ crop the middle 180 deg     crop=iw/2:ih:iw/4:0
                 └─ hstack L|R  ->  SBS
                      └─ HEVC 10-bit       hevc_videotoolbox -profile:v main10
                           └─ inject st3d/sv3d   Scripts/spatial180/inject_vr180.sh
                                └─ XREAL AURA / YouTube VR
```

## Ground truth (measured on this machine — do not re-derive)

| Thing | Value |
|---|---|
| Level | `/Game/Aachen/Maps/L_Spatial180_Banquet` (duplicate of the dressed banquet; original untouched) |
| Sequence | `/Game/Spatial180/SQ_Spatial180_Shot01` — **120 frames @ 24 fps = 5.0 s**, the king's own `A_Ludwig_Sitting_Baked` |
| Cameras | `CAM_180_L` / `CAM_180_R`, plain `ACameraActor`, ±3.25 cm on the camera right vector, **pitch and roll exactly 0** |
| Camera position | `(577.7, −132.6, 130)`, yaw 58.3° — seated eye height, 2.0 m across the table from the king |
| Production pane config | `H=8, V=3, warmup=2` — matches `H=12, warmup=8` within 2–4% noise at **2.1× the speed** |
| Pane cost | `t_pane ≈ 0.111 + 0.0858 × Mpx` seconds |
| Frame cost @ 2048 sheet, spatial=2 | **9.3–9.6 s/frame/eye** (of which ~33% is blend + I/O, not GPU) |
| Frame cost @ 8192 sheet, spatial=4 | **89.5 s/frame/eye**; peak memory **8.06 GB** of 48 |
| Fixed cost per job | ~90–150 s (engine boot + shot warm-up + finalize) — **per job, not per frame** |
| Angular density | AURA is 28.2 ppd at centre. 4096 px/eye = 22.8 ppd = **81%**. Pixel-matching needs ~11,300 px/eye, which no single HEVC stream can carry. |
| HEVC ceiling | `MaxLumaPs` 35,651,584 — **identical at levels 6.0/6.1/6.2**. 8192×4096 SBS (33.5 Mpx) fits. |

## 🔥 The traps — every one of these produced a silently wrong result

1. **`unreal.Rotator` is `(roll, pitch, yaw)`.** `Rotator(0, yaw, 0)` pitches the camera, and because
   the pass follows camera orientation the whole sheet comes out tilted. A tilted horizon in a
   headset is instantly nauseating. Pitch and roll must be exactly 0.
2. **`SequencerTools.add_actors` bakes a transform track**, which then overrides the level actor.
   Move the camera between eye renders and you get **two identical eyes** — a 3D file that is not 3D.
   Delete the transform track from the camera binding. Measured disparity was 0 px at every depth.
3. **In-engine stereo (`bStereo`) is broken**, and not merely hidden behind commented-out
   UPROPERTYs: the blender contains the token "Eye" zero times and sums both eyes into one sheet.
   **Stereo comes from two camera positions** — which is what a real VR180 camera does anyway.
4. **Metal bindless sampler heap.** 24 panes × ~900 materials exhausts the 4096 default and the RHI
   asserts mid-render. `Metal.Bindless.SamplerDescriptorHeapCount=16384` in `[ConsoleVariables]`;
   it is `ECVF_ReadOnly` so an MRQ cvar setting cannot do it.
5. **Lumen does not run at all without `allocate_history_per_pane=True`** — `GetSceneViewStateInterface`
   returns nullptr and Lumen silently produces no GI.
6. **`num_vertical_steps` below 3 yields NaN, not black** — the blender divides by accumulated
   weight with no zero guard.
7. **ffmpeg never writes `st3d`/`sv3d`, and `-c copy` strips them.** Without them every player shows
   the file as a **flat rectangle, with no error anywhere.** Inject last, verify by reading back.
8. **MP4 output from MRQ is a stub on Mac** — it errors out. Render PNG, encode with ffmpeg.
9. **The legacy panoramic pass ignores `bRenderAllCameras`** (only the deferred and Movie Graph
   passes read it), so each eye must be its own job.
10. **Rebinding the camera cut does not select the camera.** `set_camera_binding_id` succeeds, saves
    and reads back correctly, yet both eyes render from the same viewpoint — measured disparity zero
    on 96% of tiles. **Bind ONE camera and MOVE THE ACTOR between jobs** (`set_eye_actor.py`). This
    is the mechanism behind every verified stereo pair here.

11. **UE's right vector is `(-sin yaw, +cos yaw, 0)`** — from `FRotationTranslationMatrix` row 1 at
    pitch=roll=0. Using the negation gives the LEFT vector and **silently swaps the eyes**: correct
    geometry, real parallax, inverted depth, eye strain. Caught only by checking the disparity
    SIGN. A parallel rig puts a near object further toward +x in the LEFT eye, so
    `x_L - x_R > 0` everywhere. Gate: `Scripts/spatial180/verify_eye_order.py`.

12. **Always pass an ABSOLUTE project path to `UnrealEditor-Cmd`.** A relative
    `AachenUnreal.uproject` is resolved against the ENGINE's binaries directory, so the command
    fails instantly with "Unable to find project file". If its output is redirected the failure is
    invisible, the config asset keeps its previous output folder, and the next render writes into
    the PREVIOUS run's directory while the watcher stares at an empty one. Hit twice in one day.
    `render.sh` now gates on the frame count for exactly this reason.

13. **MetaHuman Performance cannot run in a `-run=pythonscript` commandlet.** `StartPipeline`
    asserts `CurrentBaseApplication.IsValid()` (`SlateApplicationBase.h:561`) and then SIGSEGVs -
    the audio solve needs a Slate application, which a commandlet has not got.
    **`-AllowCommandletRendering` does NOT fix it** — measured 2026-09-01, the same assertion fires
    at `SlateApplicationBase.h:561`. That flag cures the FBX-export crash and nothing here; do not
    spend a second run on it. `MetaHumanPerformanceExportUtils.export_level_sequence` fails the same
    way, and leaves no result file at all. Same class as the
    project's known "physics queries need the interactive editor". Run it in the LIVE editor via
    the status-bar console: `py "<abs script path>"`, typed with
    `SlateInspectorToolset.Type` into the textbox beside the Cmd dropdown.
    Everything up to `StartPipeline` - importing the WAV, creating the Performance asset, setting
    `input_type = AUDIO` - does work headless.

### Character traps (2026-08-31, one full evening)

14. **A MetaHuman blueprint's mesh faces the actor's yaw PLUS 90 degrees.** Placing a character to
    "face the camera" at `camera_yaw + 180` renders it in profile. Measured two ways: the king sits
    at actor yaw 148.3 with the rig at 58.3 and reads as facing the camera (148.3 + 90 = 238.3), and
    his pelvis bone reports +90 against his root. **Subtract 90 from the facing you want.**
15. **`spawn_actor_from_object(<blueprint asset>)` returns `None`.** It needs the GENERATED CLASS.
    Use `unreal.EditorAssetLibrary.load_blueprint_class(path)` and `spawn_actor_from_class`. The
    `None` only surfaces as `AttributeError` on the next line.
16. **Sequencer possession destroys `BP_SenecaNPC_Mobile`.** Measured one variable at a time at
    1024 px/eye: with no character binding the king renders perfectly; bind his **Face** and the
    head leaves the body on every cube face; bind his **Body** and the whole costume collapses into
    a heap on the chair. `force_custom_mode=False` with slot `"DefaultSlot"` does not help, and slot
    names are not exposed to Python so the right slot cannot be identified from here.
    ⚠️ **The rest of this entry was WRONG and cost the character its animation for three
    sessions. Corrected 2026-09-01.** It said: drive the character on the COMPONENT
    (`animation_mode = ANIMATION_SINGLE_NODE` plus `animation_data`), let the sequence carry only
    cameras, because "MRQ advances a single-node animation on fixed world timesteps, so it stays
    frame-deterministic (verified: 13.6% of pixels move between frame 0 and frame 2)."

    **MRQ does not advance it.** Frames 0-30 are the renderer's own settling transient — Lumen and
    the temporal accumulators converging — and measuring inside that window is what produced the
    13.6% "verification". Measure outside it and the character is frozen solid:
    `A_Sit_FaceVoice` rotates the `head` bone **22.6 degrees** and `neck_01` **26.5 degrees** over
    the clip, and the rendered head does not move by one pixel from frame 30 to frame 539, against
    a background whose frame-to-frame difference is **exactly 0.000** (MRQ output is bit-identical
    where nothing is animated, so there is no noise floor to hide behind). Niagara candles in the
    same frames do flicker, so the world is ticking — it is the skeletal component that is not
    advancing.

    **The rule to take away: under MRQ, anything that must move has to be driven by the
    LevelSequence.** A component-driven pose is a held pose, nothing more.

    Binding the Body is still not the answer — re-measured 2026-09-01 with Epic's own section
    parameters (`slot_name="DefaultSlot"`, `swap_root_bone=SWAP_ROOT_BONE_NONE`, which are already
    the defaults) and with `force_custom_mode` both True and False: the king leaves the scene every
    time, the throne renders empty. Note the character's render body is hands-and-feet only, so
    "the costume collapsed" and "he vanished" look the same from the camera.

    **What has NOT been tried, and is the supported path**: `/Game/MetaHumans/Ludwig_V/SQ_Ludwig_V`
    — Epic's own sequence for this very MetaHuman — drives **both** the `Face` and `Body` child
    bindings with a **`MovieSceneControlRigParameterTrack`**, not a skeletal animation track. Its
    outfit meshes are separate ACTORS carrying ordinary animation tracks. Copy that shape: bake
    onto the MetaHuman control rig and key it in Sequencer.
17. **An audio-driven MetaHuman face animation is CURVE-ONLY.** `AS_FaceVoice` has exactly **1 bone
    track (`root`) and 260 float curves**. The face mesh has no body pose of its own: `Face_AnimBP`
    copy-poses it from Body and `ABP_Face_PostProcess` (RigLogic) turns the curves into face motion.
    Any track that replaces `Face_AnimBP` therefore detaches the head.
    **The fix that works: write the curves onto the BODY animation.** Copy Pose From Mesh copies
    curves as well as bones, so the performance reaches RigLogic with nothing in the face's graph
    replaced — `Scripts/spatial180/build_body_with_face_curves.py`, 116 of 260 curves carry keys and
    111 of those move.
18. **`unreal.AnimationLibrary` can write curves but NOT bone tracks.** `add_curve`,
    `add_float_curve_keys` and `get_float_keys` all exist; there is no `add_bone_track`, only
    `remove_bone_animation` and `finalize_bone_animation`. Any plan that needs baked bone tracks
    from Python is dead on arrival — check before designing around it.
19. **`MetaHumanPerformanceExportUtils.export_level_sequence` crashes a commandlet**, same Slate
    dependency as `StartPipeline`. It leaves **no result file at all**, so a script that only writes
    JSON at the end reports nothing rather than an error.
20. **Seat height is not transferable between animations.** `BP_Ludwig_V` sits at actor z=**−49.2**
    because `A_Ludwig_Sitting_Baked` was authored with the root at pelvis height; `A_Sit_Idle_Loop`
    and the NPC's own AnimBP are authored root-on-floor. Seating the NPC at Ludwig's z buried it —
    a control render showed only the crown of its hat above the chair seat. **Solve it**: compose
    the animation's `root→pelvis→spine→neck→head` chain with
    `AnimationLibrary.get_bone_pose_for_time` and match a known-good head height
    (`calibrate_seat_height.py`; head is 112.3 cm above the component, the king's head measures
    131.8 cm world, so the seat is z=19.5).
21. **The banquet level contains two overlapping kings.** `BP_SenecaNPC_Mobile` stood 52 cm from
    the seated `BP_Ludwig_V`, hidden behind him except for its fur hat, which read as a defect
    beside his head. It is also the one that is properly dressed: at 4096 px/eye
    `BP_Ludwig_V` + `SKM_Kurfuerst_outfit` covers only one side of him — solid velvet with an ermine
    border on screen-left, **bare skin and a few fur strands on screen-right**. All nine outfit
    slots are `BLEND_OPAQUE`, so that is missing geometry, not a transparency bug.
22. **A face fill light lights the robe more than the face.** Three placements, rendered and
    measured against a no-fill reference: behind the rig at 1200 lm brightened the whole frame 52%
    (the table is 90 cm away against 274 cm to the head — inverse square); 90 cm from the head at
    90 lm was local (whole frame +3%) but turned the velvet orange; at 28 lm the face gained 37%
    and **the robe gained 104%**, because a light 45 cm above and 80 cm in front of the head rakes
    down the chest. Put it at eye level or not at all. Currently off.

23. **🔥 THE CAMERA CUT SECTION SILENTLY CAPS THE RENDER — the most expensive trap of the night.**
    Setting a sequence's playback range to 540 frames does NOT extend its camera cut section. A
    section duplicated from a five-second shot stays five seconds, rescaled: Shot01's 120 frames at
    24 fps became 150 at 30. Past the end of the cut MRQ has **no camera**, so
    `render_all_cameras` finds nothing, `{camera_name}` falls back to the **sequence** name, and the
    job **writes no files at all — with no error anywhere**. A 540-frame master stopped dead at
    frame 150 and looked like a crash; the 150 frames on disk were exactly the length of the cut.
    **The only visible clue** is a `LogMac: Warning: Unable to statfs(...)` line naming
    `<SequenceName>.0000.{ext}` where every healthy run names `CUBE_L_front.0000.png`. Grep for it.
    `build_king_shot.py` now extends every cut to the playback range and refuses to finish if one is
    short, because the failure produces a plausible partial render rather than an error.
24. **`render_warm_up_count` is per SHOT, and one camera cut is one shot.** Which is why the cut
    length, not the frame count, is what MRQ actually renders.
25a. **⚠️ A RESUMED RENDER LEAVES A LIGHTING SEAM — measure the boundary, then repair it.**
    Lumen accumulates temporally across the frames of a job, so the first frames of a NEW job are
    under-converged and the join shows. Measured on this master at 8192 px/eye, adjacent-frame
    difference:

    | frames | mean | pixels >16/255 | |
    |---|---|---|---|
    | 147→148 | 1.280 | 0.24% | inside a job, converged |
    | **149→150** | **7.064** | **7.22%** | **job boundary — a visible pop** |
    | 152→153 | 2.148 | 1.00% | still settling |
    | 200→201 | 1.318 | 0.28% | converged again |

    The start of a job settles on its own within about five frames (0→1 is 0.98%, 5→6 is 0.36%,
    steady at 0.27%), so the clip's opening is fine. It is the JOIN that pops, because a converged
    frame sits next to a fresh one. **Repair: re-render roughly 40 frames spanning the boundary in
    one job with a high `render_warm_up_count` (32), so that region is converged before its first
    frame is written.** Then re-measure the two joins.
25. **Resume instead of restarting.** `SPATIAL180_START` sets `custom_start_frame`, and MRQ's
    `{frame_number}` is absolute — a resume at 152 writes `CUBE_L_front.0152.png`, not a renumbered
    `0000`. Verified. A two-hour render that dies at 28% costs 28 minutes, not two hours.
26. **A `pgrep` guard for "is Unreal running" must match `UnrealEditor-Cmd`.** The pattern
    `"UnrealEditor .*\.uproject"` — with a space — never matches the headless binary, so a guard
    written that way cannot fire when it is needed. Use `"UnrealEditor(-Cmd)?.*\.uproject"`.
27. **`build_cube_config.py` deletes and recreates the asset it builds.** Two jobs sharing one
    config name is a hazard; pass `SPATIAL180_CFG` so a preview gets its own.

28. **The eye-order gate cannot judge a synthetic test pattern, and used to fail it.** Correlation
    matching has two blind spots and the pattern hits both: a repeating grid correlates almost as
    well against the wrong repeat as the right one, and a region at effectively infinite depth has
    no parallax to read a SIGN from — those tiles scatter around zero and outvote the few that
    carry depth. Result before the fix: the good reference clip reported "EYES SWAPPED" at 23%
    positive. **Its true disparity is +34 px at NEAR and +9 px at MID**, measured by tracking the
    red depth panels through both halves directly, which is the right way to check that clip.
    The gate now discards ambiguous and zero-parallax tiles and answers INCONCLUSIVE there. On real
    content it is unchanged and slightly better: 100% positive on the banquet master, 0% positive
    and EYES SWAPPED when its halves are exchanged.

29. **Do not run commandlets while a render is running — it costs about 4x.** Every
    `-run=pythonscript` call loads the entire project and competes for CPU, GPU and the DDC. Running
    six MetaHuman probes alongside a 540-frame render dropped its average to ~54 s/frame; the
    instantaneous rate the moment they stopped was **13.6 s/frame**, the expected figure. The
    render does not fail and nothing warns you — it just takes four times as long, and an average
    computed over the whole run hides it. Measure the INSTANTANEOUS rate (count files, wait 60 s,
    count again) before concluding a render is slow.

30. **A material saved without its usage flag renders as the GREY DEFAULT material in `-game`, and
    Play never shows it.** Rotrud's whole dress came out grey in four renders on 2026-09-16 while
    Play showed every texture. `M_D2_Part` was built by script without `bUsedWithSkeletalMesh` /
    `bUsedWithClothing`. The editor sets a missing flag in memory while the level loads (`needed to
    set usage flag` in the editor log) without dirtying the package, so nothing ever saves it; a
    `-game` process may not set one at all (`MaterialInstance.cpp:1788` against `:1822`), logs
    `missing usage flag … Default Material will be used in game` at frame 0, and draws grey. Cure:
    set the flag on the PARENT material and save it — an instance with no override inherits it at
    PostLoad (`:2673`); `Scripts/archive/rotrud_cloth_2026-11/d2_material_usage.py` did it for the dress.
    `render.sh` now aborts at load on that log line (`SPATIAL180_ALLOW_DEFAULT_MATERIAL=1` renders
    anyway). The banquet renders carried the same warning for 34 table/Fab materials (usage
    `Nanite`) from 2026-08-31 on.

31. **MRQ's warm-up does not play the sequence, so cloth and hair explode on the first recorded
    second.** Every Rotrud render until 2026-09-16 opened with the gown flared open, bare feet and
    the hair flung sideways, settling ~1 s in (`rotrud_5s` frames 18–45). 90 engine warm-up frames
    changed nothing, 90 RENDERED warm-up frames changed nothing, and the take does not jerk (fastest
    bone 0.21 cm/frame at the start). The default warm-up jumps to the first frame and PAUSES
    (`MoviePipelineTiming.cpp:208-221`); a paused player does not pose the character, the sims settle
    on the default pose, and the first real frame snaps it into the take. The warm-up that plays is
    `use_camera_cut_for_warm_up`, over the camera cut's lead in front of the rendered range — but the
    animation sections start with the take, so `Scripts/spatial180/add_warmup_hold.py` adds a 3 s
    HOLD section per Body/Face track (same anim, play rate 1e-4) and extends the cut and placement to
    the left. **And a second, silent MRQ bug came with it:** the cut warm-up is counted in OUTPUT
    frames (`MoviePipeline.cpp:1238`) but the start is backed up at the sequence's DISPLAY rate
    (`MoviePipelineTiming.cpp:198`), so a 60 fps sequence rendered at 30 starts half the warm-up
    late — a 1 s test wrote ZERO frames with exit 0. The script therefore sets the render sequence's
    display rate to the output rate: its frame numbers halve (the take starts at 18, not 36) and
    `SPATIAL180_START/_FRAMES` follow. And never build the hold from the real section's `params`:
    that struct is a live reference, and setting the hold's rate on it froze the whole take (the
    cloth then "settled" because nothing moved). Verified with the take playing: `rotrud_quick3s`.

32. **"Every quality setting" is one setting.** Measured on three-frame A/Bs of the Rotrud shot
    (`Scripts/spatial180/probes/ab_lumen_metrics.py`, 2026-09-16): Lumen above Cinematic (probes
    every 4 px, cards ×2, radiosity ×2, no lighting lag — `SPATIAL180_LUMEN=ultra`) and 16 spatial
    samples both change the character by **0.0/255**; the only difference between such runs is the
    non-deterministic skirt sim. **Hardware ray tracing is the one lever** (+15.6% torso brightness,
    hall bounce on the dress): `SPATIAL180_HWRT=1` makes `render.sh` pass
    `-ini:Engine:[/Script/Engine.RendererSettings]:r.RayTracing=True` to the render PROCESS —
    `r.RayTracing` is read once at start-up, so no config, editor or Play changes — and the MRQ config
    adds `r.Lumen.HardwareRayTracing=1` / `LightingMode=1`. Works on Metal SM6 ("Ray tracing is
    enabled (dynamic)", shaders ~130 s on the first run); the render aborts (exit 11) when the log does
    not say so. It changes the approved look's brightness, so it is a choice to show, not a default.
    **`LightingMode=1` (hit lighting for GI) hung the GPU at 4096 px per eye** (Metal
    `kIOGPUCommandBufferCallbackErrorHang` in TranslucencyVolumeLighting) and the GPU reset killed the
    OPEN EDITOR with it; the tool ships mode 2 (reflections only). Run ray-tracing experiments with the
    editor closed.
    Textures are not the bottleneck (face 4096, dress basecolors 8192, backdrop 16384, streaming off).

33. **A whole take at 4096 px per eye does not fit on the volume as PNGs** (~140 GB). `render_job.sh`
    `rolling_segment=N` stitches every N finished frames into a segment master while the render runs
    and deletes their PNGs (`segment_frames.py`), then joins the segments with `-c copy`; the mux takes
    the range from `_job.json`. And the hall backdrop's floor is not black any more: the bake is taken
    from the rig's eye height and hole-filled (`inpaint_backdrop_holes.py`), and `HallFloor` re-projects
    that sheet onto a real plane at Z=0 (doc 26 "Quality pass"). Never `unreal.load_asset` another map
    inside a job that will save the current level - it switched the editor to that map.

34. **MRQ can drop a frame under load and say so only as a handled ensure.** `Received data for unknown
    frame` (`MoviePipelineOutputBuilder.cpp:73`) ×10 while a segment stitch ran beside the 4096 px render:
    frame 596 never existed, the next one did. Count the frames, never trust the exit code; the rolling
    stitch (`segment_frames.py`) now holds the neighbour for a frame the render has passed and logs it in
    `<run>/_frame_repair.json`. A resume (`render_with_resume.sh`) lands on the right frame - face and hands
    step normally across the join - but the cloth sim is not deterministic, so the skirt steps twice a normal
    frame there (doc 26 "The 0–15 s deliverable").

35. **Half the render for free: the side faces are static.** Left/right/up do not change over the Rotrud
    take (0.3/255 between frames 0 and 890); `set_cube_faces.py` binds only front+down (MRQ renders the
    bound cameras), the six static faces come from one full frame in `<run>/_static/` and the stitch loops
    them. Measured 15.0 → 7.5 s/frame at 4096/8 samples, masters equal to the noise floor, seams unchanged
    (doc 26 "Static side faces"). The preflight then expects 2 × faces bindings; the restore rebinds all
    ten. Choose the static source run by hand - a stale look there passes every gate.

36. **The render chain is Python now, and the panel is its front end.** `Scripts/spatial180/render_panel/` (one code base for
    macOS and Windows; `platform_paths.py` is the only OS-aware file) behind the web panel (`render_panel.sh` / `.bat` →
    :8765), the CLI (`rp.py help`) and every old `.sh`, which are thin wrappers. Stations are data
    (`Data/spatial180/stations.json`), estimates say whether they were measured on this machine, manifests
    (`Data/spatial180/runs/`) are committed and the media is not. `rp.py selftest` drives the whole runner against a stand-in
    engine in ~2.5 min; `rp.py doctor` on a new machine. Windows is UNTESTED (doc 27 §15). Off the tick grid (36 fps on tick
    24000) MRQ writes N + 2 frames for a range of N - the label before and the label after; labels are true indices, so the
    runner sets both aside (`<run>/_outside_range/`) and the master holds exactly the range.

### API names this build does not have

`Vector.size()` · `SkeletalMeshComponent.bounds` · `SceneComponent.get_relative_rotation()` (use the
`relative_rotation` property) · `Actor.is_temporarily_hidden_in_editor` as a property (only the
setter) · `AnimSequence.target_frame_rate` · `SkeletalMeshComponent.refresh_bone_transforms()` ·
`FSingleAnimationPlayData.looping` (it is `saved_looping`, `saved_playing`, `saved_position`,
`saved_play_rate`). `MovieSceneSection.get_start_frame()` **raises** on an unbounded section rather
than returning `None`. `MovieSceneObjectBindingID` has **no** `.guid` attribute — it exposes only
the generic struct methods, so a camera-cut binding cannot be read back that way.

### The pattern

Three calls in this pipeline returned success and silently produced a wrong image:
`PluginToolset.SetPluginEnabled`, `SequencerTools.add_actors`, and `set_camera_binding_id`. None
logged anything. **Gate every stage on a number, never on a return value.**

### And then check that the gate can fail

Having written the gates, five of them turned out not to be gates. This is its own failure mode and
it is worse than having no gate, because a comment saying "this is the gate" reads as a check that
has already been done.

| What it looked like | What it was |
|---|---|
| `cmd \| sed 's/^/  /' \|\| { echo GATE FAIL; exit 6; }` | a pipeline's exit status is its LAST command's — `sed` always succeeds, so the gate printed GATE FAIL and the build carried on |
| `echo "== gate: metadata"` then a read-back | printed the metadata and never looked at it |
| `echo "== gate: $MOOV"` | printed whether faststart was set and published either way |
| a temporal check after a repair | printed the result and exited 0 whether or not the repair worked |
| `print("GATE: %.1f s outside the window")` | printed and accepted anything |

**Two rules that would have caught all five.** Never put a check inside a pipe — capture, then
decide on the real exit status. And every gate must be shown to FAIL on a known-bad input before it
is believed: the off-centre hemisphere, the truncated PNG, the untagged file, the swapped eye, the
two-second voice, the clip with a known lip-sync offset. A gate that has never rejected anything is
decoration.

## The king speaks — the architecture that works (2026-09-01)

Measured, not argued: with the body frozen so that any moving pixel must be facial, `jawOpen` 0.032
renders lips together and `jawOpen` 0.606 renders the mouth wide open with teeth and tongue visible.
Correlation against the curve over the whole 18-second clip is **0.605**, from **0.27** before.

| Piece | Setting | Why this and not the obvious thing |
|---|---|---|
| Face component | `animation_mode = ANIMATION_BLUEPRINT`, `anim_class = /Game/MetaHumans/Common/Face/Face_AnimBP` | it copy-poses the head off the Body and carries curves; without it the head has nothing placing it |
| Face animation | Sequencer `MovieSceneSkeletalAnimationTrack` on the **Face component**, `AS_FaceVoice`, **`force_custom_mode = False`**, **`slot_name = "DefaultSlot"`** | plays INTO the AnimBP's slot rather than replacing the graph. `Face_AnimBP` really does contain an `AnimNode_Slot` named `DefaultSlot` — read it out of the uasset name table. With `force_custom_mode = True` the graph is swapped out and the head leaves the body. |
| Body animation | Sequencer sections on the **Body component**, `force_custom_mode = True` | the Body has no anim blueprint, so there is no slot to play into and custom mode is correct |
| Actor | `MovieScene3DTransformTrack` pinned to the placed transform | Epic's own `SQ_Ludwig_V` does this too; without it an animation's root can drag the character out of shot |

⚠️ The earlier note that "`force_custom_mode=False` with slot `DefaultSlot` did not help" was taken
when the Face component had **no `anim_class` at all** — there was no graph, so there was no slot to
play into. The setting was right; the component was not configured for it.

**Do NOT bake the face curves onto the body animation** even though that also produces a moving
mouth (measured 0.791 on a short window). Each Sequencer section restarts its own animation's curve
timeline, so a body composed of more than one section would restart the speech at every boundary.
Slot-driving the face keeps the performance continuous across any body edit.

### Which body animations are usable

Verified by rendering, through the Sequencer path, at 512x512:

| Animation | Frames | Result |
|---|---|---|
| `/Game/King/Anims/A_Stand_Up` | 200 | ✅ correct, head on, sits then stands |
| `/Game/King/Anims/A_Sit_Down` | 326 | ✅ correct, stands then sits |
| `/Game/King/Anims/A_Walk_F` | 120 | ✅ correct, walks out of shot (proves the track really drives the Body) |
| `/Game/King/Anims/A_Sit_Idle_Loop` | 750 | ❌ **destroys the character** — the throne renders empty |
| `/Game/Spatial180/Audio/A_Sit_FaceVoice` | 750 | ❌ same; it is a duplicate of the idle loop |
| `/Game/King/Outfit/A_Ludwig_Sitting_Baked` | 120 | ❌ limbs distorted — different proportions (`hand_l` 47.3 vs 27.3, `foot_l` −76.0 vs −42.2) |

⚠️ **`A_Sit_Idle_Loop` is unusable and nothing measurable explains why.** Same skeleton, same 80 bone
tracks, identical track-name sets, identical additive/root/compression settings, frame-0 rotations
within a few degrees of `A_Stand_Up`, identical section params, and it fails with the section length
matched to the animation, with `force_custom_mode` either way, and with the actor pinned. Treat it as
poisoned and build shots out of `A_Sit_Down` and `A_Stand_Up`.

⚠️ **A section longer than its animation LOOPS.** `A_Sit_Down` in a 540-frame section had the king
back on his feet at frame 350. Match each section's range to its animation's own length.

## Why the king does not speak — the whole chain, measured

Three attempts scored lip-sync correlation 0.169, 0.180, 0.109 and were read as "the curves reach
the Face component but do not become expression". That framing was wrong at both ends. Measured
2026-09-01, in order:

| Link | Verdict |
|---|---|
| Curve names | **fine** — `CTRL_expressions_jawOpen` and 115 siblings, exactly what RigLogic wants |
| Curve data | **fine** — `jawOpen` sweeps 0.032 to 0.607, 111 of 116 curves move |
| Skeletons | **fine** — `AS_FaceVoice` is on `Face_Archetype_Skeleton`, same as the face mesh |
| Face mesh rig | **fine** — `SKM_Ludwig_V_FaceMesh` carries `ABP_Face_PostProcess` and a `DNAAsset` |
| The level | **broken** — the Face component's `anim_class` is **None** and the Body plays `A_Stand_Up`, not the curve-carrying `A_Sit_FaceVoice`. The curves are not in the chain at all. |
| MRQ | **broken** — see trap 16: even with the chain repaired, a component-driven animation does not advance under MRQ |

⚠️ **Do not drive the Face component with `AS_FaceVoice` directly.** It is a curve-only animation:
as the sole pose source its bones fall to ref pose and the head detaches from the body — the same
symptom trap 16 records for binding the Face in Sequencer, and it happens in component mode too.
The curves belong on the **Body** animation (`A_Sit_FaceVoice` carries the sit pose *and* all 116
curves), with `Face_AnimBP` on the Face copying pose and curves across.

**The lip-sync gate could not have caught any of this.** It measured a 90-degree cube face at
1312-2608 px, where the king's face is about 90 px tall and his mouth is behind a dark beard;
jaw motion there is worth a couple of pixels of luminance. Correlations of 0.1-0.3 were noise
either way. `Scripts/spatial180/build_face_probe.py` exists to replace that: one camera on
`CUBE_L_front`'s position with a long lens, 512x512, the whole 18-second clip in about 100 seconds,
so a hypothesis costs a coffee rather than two hours. Its variants (`control`, `restore`,
`bodyseq`, `body`, `face`) each set up one architecture and nothing else.

⚠️ Two traps inside the probe rig itself, both of which produced confident wrong pictures:
`unreal.Rotator`'s positional argument order is not `(pitch, yaw, roll)` — pass
`unreal.MathLibrary.find_look_at_rotation` instead; and standing a camera 30-60 cm off the head
puts it **inside the banquet table**, which renders as an authoritative-looking close-up of red
cloth. Sit on a camera with a proven sightline and change the focal length instead.

⚠️ **Component handles go stale across asset creation.** `seq.add_possessable(body_component)`
bound `TRASH_SkeletalMeshComponent_4` when the handle was captured before the sequence asset was
created — no error, just a binding to a garbage-collected object, which renders as a missing
character. Re-fetch from the live level immediately before binding and assert on the binding's
display name.

## The crash that only happens after the render succeeded

`Assertion failed: NumberOfLoadsInFlight.GetValue() == 0 [AudioStreamingCache.cpp:810]`, then a
SIGSEGV. It fired on two separate render runs (2026-08-31 22:48, 2026-09-01 03:53) and the stack is
unambiguous:

    FEngineLoop::Exit() -> IStreamingManager::Shutdown() -> ~FStreamingManagerCollection
                        -> ~FCachedAudioStreamingManager -> ~FAudioChunkCache -> check(...)

⚠️ **It fires at process exit, after every frame is on disk.** So the render is fine, the frames are
fine, and the operator still gets a macOS crash dialog — which is exactly the shape of bug that gets
mis-filed as "the render crashed" and sends someone re-rendering good footage. Read the timestamp:
if the assert is the last line and `finished 1 jobs in` is above it, nothing was lost.

The mechanism: the sequence carries an audio track, so the engine streams `SW_Voice` in chunks. A
chunk load is still counted in flight when the cache is destroyed, and the destructor asserts that
the count is zero. Fixed in two places, because either alone would leave the class of bug open:

| Layer | Fix | Why this one |
|---|---|---|
| Asset | `SW_Voice`, `SW_Voice_Long` → `loadingBehavior = ForceInline` | no streaming chunks exist, so none can be in flight — also covers the interactive editor |
| Launcher | `render.sh` passes **`-nosound`** | no MRQ config in `Content/Spatial180/` outputs audio (the voice is muxed afterwards), so the render process has no reason to bring up an audio device at all. ⚠️ **Every stitched master is therefore SILENT until muxed** — take the voice from the render sequence's own audio track (`export_sequence_audio.py` in the editor → `mux_sequence_audio.py <run>`), trimmed to the rendered range, never a manifest WAV from sample 0 (doc 26, "Audio") |

Verify the asset layer on **disk**, not in memory — `strings SW_Voice.uasset | grep -c ForceInline`
must be 1. Setting it over MCP and not saving is the same in-memory-≠-disk trap that has already
cost this project a two-hour re-render.

⚠️ **`--expect N` in `render.sh` counts PNGs in the output directory, and stale frames from an
earlier run count.** A smoke run reported `frames 1` ten seconds in, off a file from the previous
day. The completion test also requires `finished 1 jobs in` in the log, so it does not actually
false-pass — but the progress line lies, and reading it as progress will send you looking for a
crash that is not there. Clear the output directory before timing anything.

## The cvar trap — the most expensive thing in this pipeline

`build_pano_config.py` ships two profiles. **Video is the default.** The capture profile exists only
because the 3DGS work needs it. ⚠️ The "64×" below is the surface-cache *update factor*, NOT wall
clock — this repo's own ablation measured these four cvars at 2–6% of render time. The real prize is
`Temporal=1`, which restores the denoiser that spatial samples were substituting for (spatial 4→2 is
45% of the render). **The video profile has never been rendered; the A/B is still owed.**

| cvar | engine default | capture profile |
|---|---|---|
| `r.LumenScene.Radiosity.UpdateFactor` | 64 | 1 |
| `r.LumenScene.SurfaceCache.CardCaptureFactor` | 64 | 1 |
| `r.LumenScene.SurfaceCache.RecaptureEveryFrame` | 0 | 1 |
| `r.Lumen.ScreenProbeGather.Temporal` | 1 | 0 |

Disabling the temporal filter is why spatial samples were needed at all — we were paying 2–4×
renders to remove noise the free denoiser removes. It also explains why raising warm-up from 8 to 32
changed the image by 0.02%: with `RecaptureEveryFrame=1` the cache is wiped every frame, so warm-up
has nothing to accumulate into.

**Screen-space terms stay off in both profiles** — they are view-dependent, so panes would resolve
them differently and seam.

## Verifying it is actually stereo — never assume

`mean|L−R|` must be far from zero (13.5 on a good pair; **0.08 on a broken one**), and NCC disparity
on textured patches must fall monotonically with distance:

```
king face + collar   −23 px  ncc 1.03  ->  1.84 m     (camera placed at 2.00 m)
goblets on podium     −8 px  ncc 0.84  ->  5.30 m
tapestry behind       −7 px  ncc 0.95  ->  6.05 m
```

Reject low-variance patches — the upper sheet is largely black (no ceiling) and any shift "matches"
there.

## Open

- **The AURA has not shipped publicly**; the user has one but it has not been connected. Playback is
  unvalidated.
- **No ceiling or walls** — the top 20% of the hemisphere is 99.5% black. The splat hall is intended
  to fill it later; that is the only place the two workstreams will ever meet.
- **The cube/sidecar rig** (5 faces per eye instead of 24 panes, both eyes in one job on the deferred
  pass) is the ~4.8× lever for long clips. Not built.

## Why it is slow — measure this before optimising anything else

At the prototype setting we render **25.17 MP to deliver 2.10 MP — 12× overdraw** — and
**83% of a frame is per-render FIXED cost** (96 renders × 0.111 s), not pixels. A plain 1080p render
of this same scene takes 0.375 s; we spend ~18 s for the same pixel count.

**The lever is the NUMBER of renders, not their size.** This is why lowering resolution barely helps
and why the cube rig (20 renders instead of 96) is the real fix.

Docs: `docs/spatial180/`. Scripts: `Scripts/spatial180/`.
