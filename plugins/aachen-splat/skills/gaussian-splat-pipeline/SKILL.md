---
name: gaussian-splat-pipeline
description: "Operator guide for this project's 3D Gaussian Splatting pipeline — importing/rendering .ply splats in UE 5.8 on Apple Silicon, capturing frames with virtual cameras, training on cloud GPU, and producing streamed .sog + web viewers with splat-transform. Use whenever working with Gaussian splats, .ply/.sog/.spz splat files, the Festsaal scan, GaussianScene, the UnrealGaussianSplatting plugin, splat-transform, SuperSplat, COLMAP datasets for splat training, or converting a scene to splats via virtual cameras. Contains verified guardrails that prevent well-known false leads (Nanite on splats, LichtFeld on Mac, .fbxcamera, @playcanvas/supersplat). · v2026-12-11 11:09"
---

# Gaussian Splat Pipeline — Operator Guide

> ⛔ **Not the video pipeline.** If the task is stereoscopic 180/VR180 video for XREAL AURA, stop and
> use the `spatial180-video` skill instead. Four things below are actively wrong there: the
> deliverable is a video file not a `.sog`; `/Game/Aachen/Maps/GaussianScene` has no walls or ceiling; the candle
> light functions are *wanted* for video; and the Lumen determinism cvars cost up to 64x the
> intended per-frame work. The two share a GPU and nothing else.

Project: **AachenUnreal** · UE **5.8** · **macOS Apple Silicon (Metal)** · Substrate ON, RayTracing OFF.

## The goal (do not lose this framing)

Deliverable: **ONE high-quality `.ply` containing everything** (hall + characters), then a streamed `.sog` for the web.

```
Hall 9.7M .ply ──────────────────────────────┐
  (ORIGINAL — never enters UE, never touched) │
                                              ├─► ONE .ply ─► streamed .sog ─► WEB
Prince & meshes ─► photograph in UE ─► cloud ─┘
  (meshes MUST be converted; they aren't splats yet)
```

**UE is only a capture/staging tool. The deliverable is a web `.sog` viewer — NOT a packaged UE app.**
⇒ Never spend effort making splats work in a *cooked/packaged* macOS build. That requirement does not exist.

### 🚫 The hall is NEVER re-photographed (user-confirmed 2026-07-21)

Two independent reasons, and the first cannot be engineered away:

1. **The round trip is inherently lossy.** 3DGS training reconstructs from 2D renders, so
   `splat → images → retrain` can never exceed the original — the JPEG-recompression argument. The
   hall is *already* a splat, so it needs no conversion. **Speeding up the plugin does not fix this.**
2. UE can only draw ~833k of 9.7M splats per frame, so the hall would appear in the frames at **~8.6%**
   of source detail, and that loss would bake permanently into the output.

**Separate capture ≠ separate file.** Merging is native to `splat-transform` (verified: 50k + 50k →
100k in one output, with a per-input transform). Alignment is by construction, not luck: the
character is placed at known UE coordinates and trained in that frame.

**The cost, and its mitigation:** the character casts no shadow into the hall and receives no bounce
light from it ⇒ match the hall's lighting on the character and render a separate contact-shadow pass.

Deep background + evidence: `docs/guide/00-overview.md`, `docs/guide/02-view-splat-in-unreal.md`, `docs/19-quality-per-splat-research-en.md`
Step-by-step execution: `docs/guide/` (chapters 00–10)

## Ground truth (verified — do not re-derive)

| Thing | Value |
|---|---|
| Master file | `~/Downloads/Festsaal 10m bereinigt.ply` — 3DGS, **9,704,837 splats**, SH degree 3, binary_little_endian, 2.2 GB. **Never modify.** |
| Working copy | `~/Downloads/Festsaal_2p5M.ply` — 2.5M splats, 620 MB, 3 SH bands, 62 props, 248 B/record |
| ⚠️ Property order | `splat-transform` output is **`x,y,z,rot_0..3,scale_0..2,opacity,f_dc_*,f_rest_*`** — **not** the Inria order (`x,y,z,nx,ny,nz,f_dc…`). The plugin parser looks properties up **by name** so it copes; any offset-based reader silently produces garbage. |
| Units / axes | Parser applies `(x,y,z) → (Z, X, −Y)` and **no unit scale**: 1 ply unit = 1 UE unit. Actor scale **100** ⇒ real-world metres. |
| Real extent | Core (p1–p99, 94% of splats) is only **36 units** wide; outlier floaters reach ±1900 and dominate `Bounds` (`sphereRadius 5426`). |
| `PointSize` semantics | It is a **covariance scale factor**, not a pixel size: the shader uses `PointSize × 0.35`, so **`PointSize ≈ 2.86` = physically correct** splat size. |
| Decode math | `rgb = 0.5 + 0.28209479177387814 * f_dc`, `alpha = sigmoid(opacity)`, `scale = exp(scale_i)` |
| Splat plugin | `Plugins/UnrealGaussianSplatting/` — laiwei0304, **ported to 5.8 in this project, compiles clean on Apple Silicon** |
| CLI | `splat-transform` **v3.1.5** (`@playcanvas/splat-transform`), installed globally |
| Splat test level | `/Game/Aachen/Maps/GaussianSplatScene` (actor `Festsaal_Splat`) |
| 🚨 **CAPTURE target** | **`/Game/Aachen/Maps/GaussianScene`** — the real production scene, 1520 actors (banquet: 873 static meshes, 295 candle lights, prince + 2 servants). **Deliberately has no walls/ceiling** — the shell comes from the splat. All mesh ⇒ photographing it is correct. Do not confuse the two levels. |
| 🔥 Capture blocker | All **295 candle lights carry `MI_LF_Flicker_01`**, whose master is `Time → Sine`. Candle brightness is a function of *time*, so every frame is lit differently — this poisons 3DGS training regardless of any other setting. **Clear the light functions before capturing.** Full recipe: `docs/guide/03-scene-prep.md` + `docs/guide/04-capture.md`. |
| Baking | ❌ **Impossible and unwanted.** `r.AllowStaticLighting=False` (`DefaultEngine.ini:81`, ECVF_ReadOnly); GPU Lightmass is `PlatformAllowList: ["Win64"]`; CPU Lightmass is x86_64-under-Rosetta with no Mac Swarm; 295 lights are Movable; MetaHumans can't be lightmapped anyway. |
| MRQ | ⚠️ **MovieRenderPipeline is NOT enabled in `AachenUnreal.uproject`** — enable + restart (Mac dylibs prebuilt, no compile). |

## Phase status — **only automate what is proven**

| Phase | Status | Notes |
|---|---|---|
| 0. Diagnose + decimate + plugin port | ✅ **PROVEN** | BUILD SUCCESSFUL |
| 1. Splat into UE scene | ✅ **PROVEN 2026-07-21** | Renders on Metal/Apple Silicon. `/Game/Aachen/Maps/GaussianSplatScene`, actor `Festsaal_Splat` scale **100**, `MaxRenderPoints` ≤ 833k, `DensityScale` 0.4, `PointSize` 2.86. Hall = 16.4 × 36.3 × 7.5 m, floor lands at Z≈0 with no offset. |
| 2. Virtual camera capture | ❌ **UNPROVEN** | ⚠️ **Scope changed: photograph the CHARACTERS only, not the hall.** Orbit rings around the seated figure; hide the splat (`bVisible=false`) or it overdraws the mesh. Scene staged: `Ludwig_Seated` + lights (commit `f8dfb62`). |
| 3. COLMAP dataset | ❌ **UNPROVEN** | Character frames only |
| 4. Cloud GPU training | ❌ **UNPROVEN** | Single seated figure ⇒ far cheaper than a 36 m hall |
| 5. Merge + `.sog` + web viewer | ✅ **PROVEN (CLI)** | Merge verified live; `.sog`/viewer commands verified from the tool's own `--help` |

> **Rule:** when a phase is executed successfully for the first time, harden it here. Until then, treat its steps as a *plan*, and verify against reality rather than trusting this file.

## 🚫 Guardrails — verified false leads (full evidence in `references/guardrails.md`)

These have all been fact-checked against primary sources. **Do not "rediscover" them.**

1. **Nanite does NOT apply to Gaussian splats.** Nanite is triangle-mesh only. There is no "Enable Nanite Cluster Culling" setting. Skip any Nanite step.
2. **LichtFeld Studio has NO macOS build** (CUDA/NVIDIA, Linux/Windows only) ⇒ for *local* training use Mac-native **Brush** / **OpenSplat**.
   ⚠️ **Do NOT generalise this to "LichtFeld is out".** That mistake was made on 2026-07-23: the macOS
   guardrail was read as a blanket rejection, so LichtFeld was left out of the trainer survey entirely
   until the user asked about it. **On a rented CUDA GPU it is the measured-best trainer we have** —
   GPL-3.0 (no Inria code, commercially clean), ships ImprovedGS+ as `--strategy igs+`, matches the
   10M local Brush oracle with 3.9M splats for $0.96/run. See `docs/guide/09-cloud-optional.md` route C.
3. **`@playcanvas/supersplat` does not exist on npm (404).** The tool is **`@playcanvas/splat-transform`**, and output format comes from the **file extension** — there is no `--format` or `--quality` flag.
4. **There is no `.fbxcamera` file type, and no 3DGS trainer reads FBX.** Trainers need a **COLMAP** dataset, and 3DGS initialises from the SfM **point cloud** — camera poses alone are not enough.
5. **nerfstudio `splatfacto` does not run on Apple Silicon** (hardcoded `.cuda()`).
6. **Most UE splat plugins are Windows-only** (YaGS, MLSLabs, Akiya, Postshot). NanoGS has an open Apple-Silicon crash + unmerged fix + no 5.8 build. Our ported laiwei is the working path here.
7. **Don't mesh-convert the hall.** The user explicitly rejected mesh conversion; keep it as splats. *Decimation keeps it a splat — that is allowed and expected.*

## ⚠️ How this plugin actually renders (read before debugging "nothing shows up")

**`UGaussianSplatComponent::CreateSceneProxy()` unconditionally returns `nullptr`.** There is no
SceneProxy path. **Both** `Billboards` and `Points` are drawn by `FGaussianSplatViewExtension`,
which subscribes to `EPostProcessingPass::Tonemap` and composites in post-processing.

⚠️ **Correction to an earlier assumption:** switching `PreviewRenderMode` to `Points` is **NOT** a
"no-compute SceneProxy fallback" — it changes only the shader inside the same ViewExtension path.
If Billboards draws nothing, Points will draw nothing either.

The ViewExtension draws only what `UGaussianSplatWorldSubsystem` hands it:
`BeginRenderViewFamily` → `BuildPointSnapshot_GameThread(world)` → `GetRegisteredComponents()`.

> ⚠️ **A refuted hypothesis, kept as a warning.** An earlier version of this file claimed that
> setting `Asset` via `ObjectTools.set_properties` bypasses `PostEditChangeProperty` and leaves the
> component unregistered. **That is false.** `OnRegister()` calls `SyncWorldSubsystemRegistration()`
> *unconditionally*, and that function registers whenever `IsRegistered()` — it never inspects
> `Asset`. The component is always in the registry. Reading the header disproved this in one minute
> after four wasted debugging iterations. **Read the code before theorising about it.**

## 🔥 The two real causes of "the splat doesn't show up" (both diagnosed 2026-07-21)

**1. Metal kills the whole frame when the per-frame sort is too big.**
`GaussianSplatPasses.cpp` runs a *complete bitonic sort every frame*, with no persistence:
`MaxRenderPoints = 2,000,000` → padded to 2²¹ → `21·22/2 = 231` compute dispatches over 2M
elements ≈ 5·10⁸ invocations/frame. Metal's watchdog kills the command buffer, so **the entire
viewport goes black — grid, gizmo and all — with no assertion and no log line.**

- **Symptom that identifies it:** even the editor grid disappears. A splat-only failure looks
  different (grid visible, splat missing).
- **Cure:** lower `MaxRenderPoints`. **Verified: 833k splats (2²⁰ padded, 210 passes) renders fine
  on this machine; 2M does not.** Use `DensityScale` to stride-sample the *whole* cloud rather than
  truncating to the first N splats (`Stride = round(1/DensityScale)`).

**2. `RebuildBounds()` is a plain min/max, so outlier floaters inflate the bounds ~100×.**
The Festsaal's real content lives inside a **36-unit** core, but stray splats reach ±1900, giving
`sphereRadius 5426`. Framing a camera from `Bounds` therefore parks you far outside the room and
**the entire hall renders as a ~20 px dot** — which reads exactly like "nothing is rendering".

- **Cure:** never frame from `Bounds`. Compute percentile bounds from the `.ply` (p1–p99 held 94% of
  splats here) and aim the camera at *that* centre. See `references/cli-recipes.md`.

**Still possible but NOT observed here:** the NanoGS-class Metal failure (issue #15 → unmerged
PR #22), `Assertion failed: !bWithinRenderPass [MetalCommands.cpp:199]`, from compute dispatches
inside an open render pass. It asserts *loudly*; it is not a silent black screen.

## 🚦 Delivery convention — NO raw trainer export ever ships (rule since 2026-07-23)

A raw trainer `.ply` went to the user's viewer and appeared **upside-down inside a black fog
shell**. Root causes: trainer output spaces differ (Brush = COLMAP Z-up; gsplat = per-run
normalized principal-axes frame at ~1/11.7 scale), and the wall-less capture scene makes the
trainer build a shell of large dark gaussians around the content to explain the black void.

**Every trained .ply MUST pass through `Scripts/splat/finalize_splat.py` before anyone views or ships
it.** It normalizes to the delivery convention — **+Y-up, floor y=0, meters** — and cleans
(`-N`, auto crop, `-F`, measured fog filter: scale>0.2 m AND lum<0.10), then machine-checks five
gates (floor, height, footprint, NaN, fog residual) and refuses to bless a failing file.

```bash
/opt/homebrew/bin/python3.13 Scripts/splat/finalize_splat.py gs_30000.ply out_final.ply --space colmap
/opt/homebrew/bin/python3.13 Scripts/splat/finalize_splat.py gsplat_out.ply out_final.ply \
    --space normalized --transform <that_run's normalize_transform.txt>
```

⚠️ gsplat `normalize_transform.txt` is **per-run and per-pod** (eigenvector sign ambiguity) —
never reuse another run's matrix. ⚠️ The orientation is the proven two-action sequence
`-r -90,0,0` then `-r 180,0,0`; do not "simplify" it. ⚠️ Fog can only be prevented at the
source by re-rendering the dataset with alpha (current frames are RGB — no alpha), so the
filter is the standing defense.

## Loop patterns

The primitive that makes visual loops possible is **`EditorAppToolset.CaptureViewport`** (MCP). Note its required args: `captureTransform`, `annotations`, `bShowUI`; the PNG returns base64 in `returnValue.image.data`.

| Loop | Cycle | Status |
|---|---|---|
| **A. Visual tuning** | place/adjust actor → CaptureViewport → *judge the image* → fix scale/rotation → repeat | primitives verified |
| **B. Camera coverage** | generate poses → MRQ render → *inspect frames for gaps* → adjust → repeat | **unproven — design after first manual run** |
| **C. Training watch** | long-interval poll (use built-in `/loop`, 1200s+) | trivial |
| **D. Quality tuning** | convert → `viewer.html` → screenshot → *judge quality* → tune `-i` / decimation → repeat | CLI side proven |

**Loop discipline:** every loop needs an explicit stop condition and a max iteration count. State the criterion *before* starting (e.g. "hall upright, floor at Z=0, scale within 10% of 10 m") — otherwise the loop cannot terminate.

## Key constraints that shape all automation

- **MCP cannot create a new empty Level** (verified live: `SceneTools` has `load_level` but no create) **and cannot import files.** Those two steps are manual/commandlet. Everything after is scriptable.
- **MCP can** place actors (`add_to_scene_from_asset` / `_from_class`), read/set properties, trace the world, save actors, and enable plugins (`PluginToolset.SetPluginEnabled`, effective next restart).
- **A new C++ module requires an editor restart** — Live Coding cannot add modules.
- **PIE is the only evidence for runtime behaviour**; the editor viewport is not (project rule).
- **Save after every mutation** — this editor dies unpredictably (project rule).

## References

- `references/cli-recipes.md` — splat-transform (verified), COLMAP, viewer generation
- `references/mcp-patterns.md` — this project's MCP call conventions and gotchas
- `references/guardrails.md` — the false-lead list with sources and evidence
