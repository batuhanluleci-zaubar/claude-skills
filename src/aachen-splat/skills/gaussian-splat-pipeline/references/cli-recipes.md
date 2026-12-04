# CLI Recipes — splat-transform, COLMAP, viewers

## splat-transform (✅ VERIFIED — v3.1.5, commands read from the tool's own `--help`)

Install: `npm i -g @playcanvas/splat-transform`

**Output format is chosen by the FILE EXTENSION.** There is no `--format` and no `--quality` flag.

```
Inputs:  .ply  .compressed.ply  .sog  .spz  meta.json  lod-meta.json  .ksplat  .splat  .mjs  .lcc  .lcc2
Outputs: .ply  .compressed.ply  .sog  .spz  meta.json  lod-meta.json  .glb  .csv  .html  .voxel.json  .webp  null
```
Inputs may also be `http(s)://` URLs.

### Actions (applied in order; repeatable)

| Flag | Meaning |
|---|---|
| `-t, --translate <x,y,z>` | translate Gaussians |
| `-r, --rotate <x,y,z>` | rotate by Euler degrees |
| `-s, --scale <factor>` | uniform scale |
| `-H, --filter-harmonics <0\|1\|2\|3>` | drop SH bands above n (shrinks file a lot) |
| `-N, --filter-nan` | remove NaN/Inf/zero-norm-rotation Gaussians |
| `-B, --filter-box <x,y,z,X,Y,Z>` | keep only inside box |
| `-S, --filter-sphere <x,y,z,r>` | keep only inside sphere |
| `-V, --filter-value <name,cmp,value>` | cmp ∈ lt,lte,gt,gte,eq,neq |
| `-F, --filter-floaters [size,op,min]` | drop Gaussians not contributing to a solid voxel (default `0.05,0.1,0.004`) |
| `-C, --filter-cluster [res,op,min]` | keep only the connected cluster at `--seed-pos` |
| `-d, --decimate <n\|n%>` | **merge-based** simplify. ⚠️ must be the **final** action and output must be `.ply` |
| `-m, --morton-order` | Z-order reorder (speeds later IO) |
| `--stats [text\|json]` · `--info [text\|json]` | inspect |
| `-w, --overwrite` | overwrite existing output |

SOG compression knobs: `-i, --sh-iterations <n>` (default 10 — **this is the quality dial**), `--max-workers <n>`.
GPU: `-g, --gpu <n|cpu>`, `--list-gpus`. GPU is used for SOG compression, `--filter-cluster`, `--filter-floaters`, `.voxel.json`.
LOD output: `--lod-chunk-count <n>` — ⚠️ **accepted but UNDOCUMENTED in v3.1.5 `--help`.** Verified real by control test: a bogus flag makes the tool exit non-zero, this one runs clean. The "≈ thousands of Gaussians per chunk, default 512" semantics are **still unverified** — omitting the flag produced an identical `0_0/ + lod-meta.json` layout on a 50k test file.

## ✅ Merging several splats into ONE .ply (verified 2026-07-21)

Multiple inputs form a single working set; the last file is the output, and **each input can carry its own transform actions**:

```bash
splat-transform hall_9p7M.ply  prince.ply -t -98,264,0 -r 0,0,-90  festsaal_complete.ply
```
Proven end-to-end: 50,000 + 50,000 → **100,000** gaussians in one output, second input translated.
This is what makes "photograph the hall and the characters separately, ship one file" work — separate *capture* does not mean separate *file*, and alignment is by construction (the character is trained in the coordinates it was placed at in UE), not by luck.

Useful cleanup before shipping: `-N` (drop NaN/Inf) and `-F` (drop floaters — the Festsaal has stray splats out to ±1900 that inflate its bounds ~100×).
HTML viewer: `--viewer-settings <settings.json>`, `--unbundled`.

### Verified recipes

```bash
# Inspect before trusting anything
splat-transform input.ply --info null

# Decimate (KEEPS IT A SPLAT — this is not mesh conversion)
splat-transform "Festsaal 10m bereinigt.ply" -d 2500000 Festsaal_2p5M.ply
#   9.7M -> 2.5M, 3 SH bands preserved, ~51 s, peak ~5.3 GB RAM, 620 MB out

# Clean a freshly trained result
splat-transform trained.ply -N --filter-floaters clean.ply

# VIEWER-READY ("drop in, looks upright at reset transform") — verified 2026-07-23.
# Brush output (COLMAP space, Z-up, floor z~0): clean + rotate into the hall's -Y-up frame:
splat-transform -w gs_30000.ply -N -B -18,-17,-4,25,20,9 -F -r -90,0,0 gs_30000_upright_clean.ply
#   -> y core [-4.06, 0.06] (floor at 0), 9.9M kept, ~100k strays/NaN removed. SH/quats ARE
#      rotated by -r (probed: f_rest changes, f_dc doesn't).
# gsplat output (normalize_world_space=True -> principal-axes frame, z-up, ~11.67x small):
splat-transform -w in.ply -N -B <core+margin, X/Y negated> -F -s 11.67 -r -90,0,0 tmp.ply
#   then measure bounds and -t 0,<floor_y>,0 to zero the floor (translate moves (-tx,-ty,+tz)).
#   The in-plane rotation vs COLMAP is arbitrary (principal axes) — fine for viewing; for MERGE
#   use that run's own normalize_transform.txt (pod-dependent, NOT interchangeable between runs).

# STREAMED / LOD SOG  <-- the web target for big scenes
splat-transform clean.ply out/lod-meta.json --lod-chunk-count 512

# Single bundled .sog
splat-transform clean.ply scene.sog -i 20

# Self-contained single-file web viewer (no boilerplate needed)
splat-transform clean.ply viewer.html
splat-transform clean.ply viewer.html --unbundled --viewer-settings settings.json

# Merge two splats with transforms
splat-transform -w a.ply -r 0,90,0 b.ply -s 2 merged.sog
```

⚠️ On a spatially incoherent file the tool suggests a one-time `--morton-order` prepass for much faster IO.

## COLMAP (⚠️ standard commands — verify on first real run)

Trainers expect:
```
dataset/
  images/
  sparse/0/  cameras.bin  images.bin  points3D.bin
```
Camera model must be **PINHOLE** or **SIMPLE_PINHOLE**.

```bash
colmap feature_extractor  --database_path db.db --image_path images/ \
                          --ImageReader.camera_model PINHOLE
colmap exhaustive_matcher --database_path db.db
mkdir -p sparse
colmap mapper --database_path db.db --image_path images/ --output_path sparse/
```

**Preferred route: run COLMAP directly on the Movie-Render-Queue frames** and discard UE's known poses.
Why: it sidesteps the UE↔COLMAP coordinate conversion entirely *and* produces `points3D`, which 3DGS needs for initialisation.

⚠️ If you ever hand-export UE poses instead, you must handle **all four**: handedness flip, axis swap, unit scale (UE cm), and **pose inversion** (COLMAP stores world-to-camera `qvec`/`tvec`). UE is left-handed Z-up cm; COLMAP/OpenCV is right-handed, Y-down, Z-forward. Getting this subtly wrong yields "trains fine, output is garbage".

Resolution guidance: COLMAP prefers ≤3200 px, 3DGS training ≤1600 px. 100+ camera positions typical; 300+ for a large scene.

## Training (⚠️ unproven here)

Reference implementation:
```bash
python train.py -s /path/to/dataset -m /path/to/output
```
Iterations: 7,000 for a fast test; 30,000 for production.

Cloud GPU requirements (LichtFeld and most CUDA trainers): NVIDIA compute capability **7.5+**, **≥8 GB** VRAM, **CUDA 12.8+**, **driver 570+**, Linux/Windows.
LichtFeld memory flag is `--tile-mode` (there is no "Low-VRAM Optimization Mode").

Mac-native alternatives (no NVIDIA): **Brush** (Rust/wgpu) <https://github.com/ArthurBrussee/brush> · **OpenSplat** (`cmake -DGPU_RUNTIME=MPS`) <https://github.com/pierotofy/OpenSplat>.

## Web embedding (only if the generated viewer.html is not enough)

PlayCanvas engine **v2.20.6**, loaded as an ES module:

```html
<script type="importmap">
{ "imports": { "playcanvas": "https://cdn.jsdelivr.net/npm/playcanvas/+esm" } }
</script>
```
```javascript
import { Asset, AssetListLoader, Entity } from 'playcanvas';
const assets = [ new Asset('scene', 'gsplat', { url: 'scene.sog' }) ];
await new Promise(r => new AssetListLoader(assets, app.assets).load(r));
const splat = new Entity();
splat.addComponent('gsplat', { asset: assets[0] });
app.root.addChild(splat);
```
- `'gsplat'` is correct for **both** the asset type and the component name.
- Point the URL at a **bundled `.sog`**, not `meta.json`.
- Set `antialias: false` for splat performance.
- ❌ `<script src="https://playcanvas.com">` is NOT a JS bundle — it is the marketing site.

## SuperSplat (browser) — <https://superspl.at/editor>

`File > Export > .sog` exists. ⚠️ SOG export **requires WebGPU** (compression runs on the GPU).
A `.sog` is a **single bundle** containing `meta.json` + `.webp` textures. The unbundled layout is import-only in the browser — to *produce* it, use the CLI.
At ≥1M splats SuperSplat auto-generates streamed LODs; runtime budgets ≈2M (desktop, perf mode) to 4M; mobile/XR 1–2M. Direct Upload accepts ≤10 GB.
**For a file this size, use the CLI, not the browser.**
