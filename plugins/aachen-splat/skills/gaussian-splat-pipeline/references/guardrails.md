# Guardrails — verified false leads

Every item below was fact-checked against primary sources on **2026-07-21**. They exist because a plausible-looking "production document" recommended each one, and following them would have cost days.

**Read this before accepting any 3DGS pipeline advice — including advice that sounds authoritative.**

---

## 1. ❌ Nanite does NOT apply to Gaussian splats

**Claim:** "Enable Nanite Support project-wide, then toggle *Enable Nanite Cluster Culling* on the splat actor; the asset reorganises into dynamic spatial hierarchies."

**Reality — four separate errors:**
- Nanite is **triangle geometry only**. Epic: *"A mesh that has Nanite enabled is essentially still a triangle mesh at its core."* Supported: StaticMesh, SkeletalMesh, GeometryCollection. Not point clouds, not splats, not volumetrics.
- **No such setting exists.** NanoGS's real properties are `bEnableFrustumCulling` and `LODErrorThreshold`; its docs say "resolution-independent, **like** Nanite" — an *analogy*, not integration.
- Splat LOD hierarchies are built at **import/build time** (Morton sort → 128-splat leaf clusters → recursive merge) and serialised into the asset. A runtime checkbox reorganises nothing.
- **"Nanite Support" is per-asset**, in the Static Mesh editor — not a project-wide switch. Project Settings → Rendering → Nanite holds config only.

**Also:** Nanite on Mac is **M2+ beta** (M1 excluded), and Epic's macOS page says "Metal 1.2", not "Metal 3.0". All irrelevant here — splats never enter the Nanite pipeline.

Sources: dev.epicgames.com Nanite Virtualized Geometry · macOS Development Requirements

---

## 2. ❌ LichtFeld Studio has no macOS build

**Claim:** "Launch LichtFeld Studio on your Mac; enable Low-VRAM Optimization Mode for M2/M3."

**Reality:** Requirements are **Linux (Ubuntu 22.04+) or Windows**, **NVIDIA driver 570+**, **CUDA 12.8+**, compute capability **7.5+**, ≥8 GB VRAM. The words macOS/Mac/Apple/Metal appear **zero times** across lichtfeld.io, the README, the wiki and the FAQ. Releases ship Windows + Linux assets only. **"Low-VRAM Optimization Mode" does not exist** — the nearest real flag is `--tile-mode=[1|2|4]`.

**Replacement:** train on a **cloud GPU**, or use Mac-native **Brush** (Rust/wgpu) or **OpenSplat** (`-DGPU_RUNTIME=MPS`).

Source: github.com/MrNeRF/LichtFeld-Studio (+ wiki), lichtfeld.io

---

## 3. ❌ `@playcanvas/supersplat` is not a real npm package

**Claim:** `npm install -g @playcanvas/supersplat` then `supersplat in.ply out/ --format sog --quality high`.

**Reality:** the registry returns **HTTP 404** (verified locally). The SuperSplat repo's `package.json` is `"name": "supersplat"` with `"bin": null` — a web app, never published as a CLI.

**Replacement:** `@playcanvas/splat-transform`. **Format comes from the output file extension**; `--format` and `--quality` **do not exist**. The quality dial is `-i/--sh-iterations`.

---

## 4. ❌ There is no `.fbxcamera`, and no trainer reads FBX

**Claim:** "Export the camera path as an `.fbxcamera` file from Sequencer" for training.

**Reality:** no such file type exists in Epic's docs (Sequencer exports a plain `.fbx`), and **no 3DGS trainer ingests FBX**. The reference implementation wants a **COLMAP** layout — `images/` + `sparse/0/{cameras,images,points3D}.bin`, camera model PINHOLE or SIMPLE_PINHOLE — or the NeRF-synthetic `transforms.json`.

**Deeper trap:** 3DGS **initialises from the SfM point cloud** (`points3D`). Camera poses alone are not a dataset. Random init is possible but degrades quality.

**Replacement:** run COLMAP directly on the rendered frames (simplest, and it produces `points3D` for free), or use a purpose-built UE→COLMAP exporter such as `GSplatForUnrealEngine`.

**Coordinate trap:** UE is left-handed, Z-up, centimetres. COLMAP/OpenCV is right-handed, Y-down, Z-forward, and stores **world-to-camera**. A hand-written exporter must handle handedness, axis swap, unit scale **and pose inversion** — the classic cause of "trains fine, output is garbage".

---

## 5. ❌ nerfstudio `splatfacto` does not run on Apple Silicon

Hardcoded `.cuda()` calls (upstream issue #3290). Don't spend time on it. Use Brush or OpenSplat for Mac-local training.

---

## 6. ⚠️ Almost every UE splat plugin is Windows-only

| Plugin | Reality |
|---|---|
| **YaGS** (yandex/yags) | Real, but **Windows-only**, UE **5.5–5.7**, DX12/Vulkan + Mesh Shaders, RTX 3070+. No macOS. |
| **NanoGS** (TimChen1383) | **No platform claim in README.** Open **issue #15**: crash importing PLY on M1 Pro/Metal. macOS fix **PR #22 unmerged**. Ships UE 5.6/5.7 only — **no 5.8 build**. Architecture *is* portable (SM5 gates, no wave intrinsics), but "Mac-compatible" is not defensible. |
| **MLSLabs** | Windows 10/11, DX12, NVIDIA RTX 2060+, CUDA. |
| **Akiya** | Windows + DX12 only; macOS explicitly "Not supported". |
| **Postshot/Jawset** | Requires the Windows Postshot app even at packaged runtime. |
| **XScene/XVERSE** | Niagara-based (Metal-plausible) but UE ≤5.5 and caps ~200–500k splats. |
| **Luma** | Had Mac support, but frozen at UE 5.1–5.3 and targets its own NeRF format. |

**Our path:** `laiwei0304/UnrealGaussianSplatting`, ported to 5.8 in this project. It uses only public, stable APIs (SceneViewExtension + modern RDG) — which is exactly why the port was small.

---

## 7. ⚠️ VCam naming and macOS-host risk

- Epic's required plugins are **VirtualCamera**, **Live Link**, **Take Recorder**. "VirtualCamera Core" is an internal module, not the user-facing checkbox; the doc that named it also omitted Take Recorder.
- The app is now **"Unreal VCam"** (formerly "Live Link VCAM").
- Connection is over **Pixel Streaming**; you enter the signaling-server IP that shares your device's network.
- ⚠️ **Epic's own Pixel Streaming reference contradicts itself on Mac** ("supports … Mac platforms. OSX is not supported."), and there is an open, unanswered UE 5.8 VCam connection regression.

**Therefore: prefer Cine Camera Rig Rail.** It is repeatable, shake-free, and produces better training data than a hand-flown camera anyway.

---

## 8. ✅ What the source document got RIGHT

Worth recording so we don't over-correct:
- **SuperSplat browser SOG export** is real (`File > Export > .sog`) — just note it needs **WebGPU**, and a `.sog` is one bundle containing `meta.json` + `.webp`.
- **Cine Camera Rig Rail** workflow is accurate: attach camera in the Outliner, zero its transform, add a **Current Position on Rail** track, keyframe **0.0 → 1.0**. Verified in engine source (`CameraRig_Rail.h:32`; the value is normalised distance along the spline). ⚠️ Two actor classes exist (`CameraRig_Rail` vs the Experimental `CineCameraRigRail`), and there is a known bug where the rail position moves the camera from the Details panel but not from Sequencer.
- **PlayCanvas `'gsplat'`** is the correct asset type *and* component name.

---

## Meta-lesson

The source document was fluent, well-structured, and confidently wrong in five places. Fluency is not evidence.

**Before acting on pipeline advice:** check the tool's own `--help`, the vendor's requirements page, or the engine headers on disk. In this project, `/Users/Shared/Epic Games/UE_5.8/Engine/Source` is the fastest ground truth for anything UE-related — faster and more reliable than a web search.
