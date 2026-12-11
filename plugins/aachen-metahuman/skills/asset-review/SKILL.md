---
name: asset-review
description: "Produce a from-every-angle screenshot review of a garment/model placed in the UE 5.8 editor — a full orbit plus close-ups of every component — and assemble a shareable gallery web page with a flagged findings summary. Use whenever the user wants to \"review a model\", \"check the 3D artist's work\", \"screenshot the outfit/cloth/garment from all angles\", or \"make a review page\" for an actor in the level. Parametric: framing is derived from the actor's bounds, so it works for any new model, not just the ceremonial robe it was built on. · v2026-12-11 11:09"
---

# Asset Review — screenshot pipeline + shareable gallery

Turns any model/garment placed in the level into: **(a)** a set of clean studio
screenshots (full 360° orbit + component close-ups) and **(b)** a self-contained,
shareable **gallery web page** with a severity-tagged findings summary.

Built and validated on the ceremonial robe — the 2026-07 `Test/outfit` import, deleted with the
rest of that strand on 2026-09-12; the measurements below still stand. That delivery was
**four meshes authored in one shared world space**: `Cloth` (the robe, 119 × 42 × 185 cm) plus
`BindedTrim_8066481` / `_8066851` / `_8067193` — three ~18 cm cap trims that sit at head height
(z 188–195). Spawn all four **unsnapped** and they assemble exactly as authored; spawn only a
`BindedTrim` and you get a 4.7 cm disc and a nonsense 22 cm orbit. The pose math and gallery are
**parametric** — point it at any mesh set or actor.

## When to use
- "Send me close-ups from every angle so I can check the artist's work."
- "A new garment came in — run the same review."
- "Make a review page I can share."

## For the operator: run it yourself, no agent needed

> 📄 Human-friendly English quickstart (steps, sharing, troubleshooting):
> [docs/asset-review-quickstart.md](../../../docs/tooling/asset-review-quickstart.md)

**In the editor — one click, fully native SHOWCASE flow (since 2026-08-05).**
`Content/Python/asset_review/ui.py` registers an **Asset Review** button on the level toolbar
(next to *3DGS Capture*) and **Tools ▸ Asset Review ▸ Review Selection**. Select the model —
a **level actor** (its `/Game/` Blueprint class or mesh asset is resolved automatically; the
original actor is never touched) or a **Content Browser mesh** — and press the button. A Yes/No
confirm shows the derived review name ("done"); on Yes the WHOLE pipeline runs inside the editor
(`Content/Python/asset_review/native.py`): a Slate-tick state machine loads the showcase stage
`/Game/Aachen/Maps/L_AssetReview`, **removes whatever model stood there from a previous run**, spawns
the rig + the model at (0,0,0), frames it from its **visible mesh-component bounds** (actor
bounds lie on BPs — the NPC reported z −128 and blew the orbit radius to 466; component bounds
+ floor clamp gave 238), walks the viewport through all 28 poses shooting fixed-resolution
**2560×1600** high-res screenshots, sips-compresses the web JPEGs in parallel and builds the
gallery. At the end **the model STAYS in the stage** with the camera parked on the front-¾ hero
view, the **output folder opens in Finder** (all files: PNGs, `web/`, manifest, gallery,
`run.log`) and the gallery opens in the browser; only the background-throttle setting is
restored. **No MCP server, no Terminal, no external launcher.** ~15–25 s per run; the editor
stays responsive and the viewport visibly walks the poses. Registered at editor start by
`Content/Python/init_unreal.py`; it refuses early — with one modal — if AachenAPFS is unmounted,
the skill scripts or python3.13 are missing, nothing is selected, or a map with unsaved changes
would be discarded by the stage switch. Progress: Output Log (`[AssetReviewNative]`) and
`run.log`; a first-frame brightness guard aborts the run if the frame comes back black
(<8/255 mean). Programmatic entry points (agent use, no confirm dialog):
`native.run_showcase(sources, name)`, `native.run_paths([...])` (studio, cleans up + restores
the level), `native.run_actors([...])` (in-place, old behaviour).

**Why the capture is viewport high-res screenshots** (parity-tested 2026-08-05): a one-shot
`SceneCaptureComponent2D` renders WITHOUT Lumen GI here — deep shadows come back up to 13×
darker, and 30 warm-up frames with `capture_every_frame` change nothing (byte-identical output);
its exported PNG also carries alpha=0, which sips composites to solid white.
`AutomationLibrary.take_high_res_screenshot` renders through the viewport (full Lumen + adapted
exposure) and matched a `CaptureViewport` reference frame at **mean|diff| 0.55/255 (p50=0)**,
with alpha=255.

**In Finder — `Review Asset.command`** (in this folder) is the LEGACY MCP-driven pipeline behind
one double-click — still functional, and the only path that works from outside the editor UI
(drag-and-drop). Keep the AachenUnreal editor open, then either:

| You do this | It reviews |
|---|---|
| **Double-click** `Review Asset.command` | whatever is **selected in the editor** — the selected level actor, or else the mesh selected in the Content Browser |
| **Drag `.uasset` file(s)** onto it in Finder | those meshes, spawned together in the studio stage |
| **Drag a folder** onto it | every `.uasset` inside, assembled as one subject |

It shoots **one test frame first and opens it**, asks whether to continue, then captures all 28 (~35 s),
builds the gallery and opens it in the browser. Output goes to
`/Volumes/AachenAPFS/AssetReviews/<Name>_Review_<date-time>/`. Nothing in the editor is saved.

Notes: Content-Browser selection only registers while that panel is actually open — if the tool
reports nothing selected, click the mesh in the Content Browser (or the actor in the viewport)
and run again. `AR_NONINTERACTIVE=1` skips the prompt and the window pop-ups for scripted runs.
To publish the result as a shareable link, ask Claude to publish the HTML as an artifact.

## Three modes
- **Showcase (button default since 2026-08-05).** The review level
  **`/Game/Aachen/Maps/L_AssetReview`** doubles as a persistent showcase: the selected model is
  spawned at (0,0,0) (replacing the previous showcase model), shot, and **left standing**
  with the camera on the hero view. Nothing is ever saved — the stage swap-cleans itself at
  the start of every run.
- **Studio (programmatic `run_paths`).** Same stage, but the run deletes everything it
  spawned and loads the user's original level back (verified: leaving the dirty, never-saved
  stage does not prompt). The user's working level is never touched.
- **In-place (programmatic `run_actors`).** Review an actor **already placed** in the current
  level with the level's own lighting — no stage load, no spawns, camera restored at the end.
  Best for quick checks on a model you're actively working on in context.

## Prerequisites
- **AachenUnreal editor open.** The native button path needs NO MCP server; the `unreal-mcp`
  server is only required for the agent runbook below and the Finder `Review Asset.command`.
- For the button: select a level actor (in-place) or a Content Browser mesh (studio). For the
  agent runbook: target model **placed as an actor in the current level**.
- `sips` (macOS built-in) for JPEG compression — the scripts fall back gracefully if absent.
- Use **`/opt/homebrew/bin/python3.13`** (the default `python3` here lacks packages; the skill
  scripts are stdlib-only; native.py also uses it for the first-frame brightness guard via PIL,
  skipping the guard gracefully if PIL is missing).

## Scripts (in `scripts/`)
| Script | Role |
|---|---|
| **`Content/Python/asset_review/native.py`** | **the native in-editor pipeline** (primary since 2026-08-05) — Slate-tick state machine: stage + rig + poses + 28 high-res viewport screenshots + JPEGs + gallery + full restore. Entry points: `run_selection()`, `run_paths([...])`, `run_actors([...])`; reuses `gen_poses.py`/`build_gallery.py` below via python3.13 |
| **`capture_review.py`** | the MCP-driven capture in one command (legacy/Finder path) — rig + spawn + poses + every shot → PNG/JPEG |
| `mcp_http.py` | JSON-RPC client for the in-editor MCP server (used by `capture_review.py`) |
| `gen_poses.py` | actor bounds → `manifest.json` (28 camera poses: orbit + close-ups) |
| `decode_captures.py` | ordered CaptureViewport result files → `<id>_<name>.png` + `web/*.jpg` (manual path only) |
| `build_gallery.py` | `manifest.json` + `web/` (+ optional `findings.json`) → self-contained `gallery.html` |

**Preferred flow — one command.** `capture_review.py` spawns its own lighting rig, spawns the
meshes, derives the poses from their union bounds, captures every shot straight to disk and
removes everything it spawned:

```
OUT=/Volumes/AachenAPFS/AssetReviews/<Name>_Review_<date>
python3.13 scripts/capture_review.py --out "$OUT" --name RotrudCrimsonGown \
  --meshes /Game/Aachen/Shared/Outfits/Outfit_RotrudCrimsonGown/Meshes/SKM_RotrudCrimsonGown_RENDER   # Rotrud 2's gown; any mesh set works
python3.13 scripts/capture_review.py --out "$OUT" --name RotrudCrimsonGown --meshes … --test   # 1 frame first
```
Always shoot `--test` first and **look at the frame** before spending 28 captures on it.
In-place variant: `--actors "<refPath>,<refPath>"` (uses the level's own lighting, spawns nothing).
Steps §3–§6 below are the manual fallback for when you want per-call control.

---

## Runbook (agent, via direct MCP `call_tool`)

Let `OUT` = the review output folder:

```
OUT="/Volumes/AachenAPFS/AssetReviews/<Name>_Review_<YYYY-MM-DD>"   # default
```

⚠️ **Everything goes on AachenAPFS — never `~/Desktop`, and not T7 either** (user rule,
2026-07-27). The first run's folder was lost off the Desktop and the gallery had to be rebuilt
from scratch. Reviews live beside `AachenUnreal/` and `Builds/` on the **AachenAPFS** work disk —
deliberately **outside the git repo** (33 PNGs must not enter LFS) and **outside `Saved/`** (that
dir gets wiped routinely). If AachenAPFS is unmounted, **stop and say so**; do not silently fall
back to another volume.

All MCP calls use the verified `toolset_name` (dotted) + `tool_name` (leaf) form.

### 0 — (Studio mode) load the stage & spawn the model
Skip this whole step for **in-place** mode.
1. If the user has unsaved work in the open level, ask before switching (loading a level
   discards in-memory unsaved changes). Note the current level via
   `editor_toolset.toolsets.scene.SceneTools.get_current_level` so you can load it back at the end.
2. `SceneTools.load_level {level_path:"/Game/Aachen/Maps/L_AssetReview"}`.
3. Spawn the model from its **asset** at the origin, dropped onto the floor:
   `SceneTools.add_to_scene_from_asset {asset_path:"<mesh package path, e.g. /Game/.../BindedTrim>",
   name:"ReviewSubject", xform:{location:{x:0,y:0,z:0},rotation:{pitch:0,yaw:0,roll:0},scale:{x:1,y:1,z:1}},
   snap_to_ground:true}` → keep its `refPath` as the target for §2.
   (`snap_to_ground` puts the bottom of the bbox on the floor so the hem/feet sit correctly.)
   For a skeletal garment, the asset path is the `SKM_…` skeletal mesh; the spawn creates the right actor type.
4. Proceed with §2–§8 using this actor. The stage's own lights are `AR_KeyLight`, `AR_FillLight`,
   `AR_SkyLight` — the generic light-sink in §3 finds and handles them like any other Directional/Sky light.
5. **Cleanup (studio):** after capture, `SceneTools.remove_from_scene {actor:<ReviewSubject refPath>}` and,
   if you switched, `SceneTools.load_level` back to the level from step 0.1. Do not save the stage level.

To (re)build or re-light the stage: edit + run `Scripts/asset_review/make_review_stage.py` as a commandlet
(absolute `-script=` path; `-DisablePlugins=ModelContextProtocol -ModelContextProtocolPort=8099`).

### 1 — Identify the target actor
Prefer the user's selection:
`EditorToolset.EditorAppToolset.GetSelectedActors` → take its `refPath`.
Else find by label: `editor_toolset.toolsets.scene.SceneTools.find_actors` with `{name:"Cloth"}`.
Confirm with `editor_toolset.toolsets.actor.ActorTools.get_label`.

### 2 — Read bounds → build the capture plan
`editor_toolset.toolsets.actor.ActorTools.get_actor_bounds {actor:{refPath}}` → `min`,`max`.
```
python3.13 scripts/gen_poses.py "--min=<x,y,z>" "--max=<x,y,z>" \
  --name <Label> --mesh <MeshName> --level <LevelName> --out "$OUT/manifest.json"
```
(Negative coords **must** use `--min=...` `--max=...` with the `=`, or argparse rejects them.)
Front axis auto-detects as the thinner horizontal axis; override with `--front +Y|-Y|+X|-X`.
Framing assumes a **90° viewport FOV** (UE default) — pass `--fov` if yours differs.

### 3 — Get the light icons out of frame  ⚠️ record originals first
Editor billboard sprites (light icons) sit over the model. A **DirectionalLight**'s and a
**SkyLight**'s *position does not affect their lighting* (only rotation does), so move them far
underground, then restore. **Never move Point/Spot/Rect lights this way — their position IS their lighting.**

For each of `DirectionalLight_*`, `SkyLight_*` (find via `find_actors`):
1. `ActorTools.get_actor_transform` → save the exact `location`+`rotation`+`scale`.
2. `ActorTools.set_actor_transform` with `location:{x:0,y:0,z:-50000}` and the **same rotation & scale**
   (`set_actor_transform` resets unset fields — always pass the full xform).

### 4 — Capture every pose (in manifest order)
For each shot in `manifest.json`, call
`EditorToolset.EditorAppToolset.CaptureViewport` with
`captureTransform:{location:<shot.location>, rotation:{pitch,yaw,roll}}`, `bShowUI:false`,
and a disabled annotations block:
`annotations:{gridSpacing:0,gridExtent:0,gridHeight:0,maxLabelDistance:0,classFilter:null,maxLabels:0}`.
- The PNG returns as ~1–4 MB base64 that **exceeds the tool-output limit**, so the harness spills each
  to a `tool-results/…txt` file and hands back the path in the error. That is expected — collect those paths.
- Fire them in **batches of ~5** (the editor server holds each response ~16 s). Results come back in call order.
- Write the collected `.txt` paths, **one per line in capture = manifest order**, to `$OUT/paths.txt`.

### 5 — Restore the lights (leave the scene as found)
`set_actor_transform` each light back to its saved `location`+`rotation`+`scale`. Do **not** save the level.

### 6 — Decode → PNGs + web JPEGs
```
python3.13 scripts/decode_captures.py --manifest "$OUT/manifest.json" \
  --paths "$OUT/paths.txt" --out "$OUT" [--jpeg 58,1200]
```
Produces `$OUT/<id>_<name>.png` (full res) and `$OUT/web/<id>_<name>.jpg` (compressed).

### 7 — Review & write findings (optional but recommended)
`Read` the key close-ups. Author `$OUT/findings.json`:
```json
{ "tags": {"17":"crit","24":"warn","28":"good"},
  "summary": [
    {"sev":"crit","title":"…","body":"…","refs":"Shots 17 · 21"},
    {"sev":"warn","title":"…","body":"…","refs":"…"}
  ] }
```
`sev` ∈ `crit` (Critical) · `warn` (Needs work) · `good` (Looks good). `tags` map shot **id → severity**
to stamp a chip on that card. Omit `findings.json` for a neutral gallery.

### 8 — Build the gallery
```
python3.13 scripts/build_gallery.py --manifest "$OUT/manifest.json" \
  --imgdir "$OUT/web" --findings "$OUT/findings.json" \
  --out "$OUT/<name>-review.html" --title "<Title>"
```
Self-contained (images embedded as data URIs), light+dark themed, click-to-zoom lightbox with
arrow-key nav. Keep it under ~7 MB (33 shots ≈ 4 MB at `--jpeg 58,1200`).

### 9 — Publish (the "Share Review Link" contract, 2026-08-05)
Use the **Artifact** tool on the gallery HTML → shareable URL. Tell the user it is **private until
they Share it** from the page. To update later, republish the **same file path** (keeps the URL),
or from another conversation pass the stored URL as the Artifact `url:` param.

**Editor integration:** `Tools ▸ Asset Review ▸ Share Review Link`
(`Content/Python/asset_review/share.py`) shows the newest review's Artifact URL in a dialog and
copies it to the clipboard — it reads **`<review folder>/artifact_url.txt`**. When the user asks
you (in chat) to "publish / share the review", you MUST complete the contract:
1. Find the review folder (newest under `/Volumes/AachenAPFS/AssetReviews`, or the one named).
2. If `artifact_url.txt` already exists there, republish to **that URL** (`url:` param);
   otherwise publish fresh (title `"<name> — Asset Review"`, favicon e.g. 🧵).
3. **Write the URL into `<folder>/artifact_url.txt`** (single line) — that is what the editor
   button reads. Delete any `publish_request.txt` the button left.

Why chat-only: a headless `claude -p` session has NO Artifact tool (verified — the child session
reported "Artifact tool unavailable"), the claude.ai trigger API needs an OAuth token the editor
must never hold, and cloud agents cannot read this machine's disk. A live Claude session is the
only publisher; the button handles display + clipboard.

---

## Gotchas (learned the hard way)
- **SceneCapture2D renders WITHOUT Lumen GI in this project** (measured 2026-08-05): deep
  shadows up to 13× darker than the viewport, mid-tones 2.5×; `capture_every_frame` for 30
  warm-up frames changes NOTHING (byte-identical PNG). Its `export_render_target` PNG also has
  **alpha=0 everywhere**, which sips composites to solid white. Never use it for review shots —
  the native path is viewport high-res screenshots (alpha=255, parity 0.55/255).
- **`take_high_res_screenshot` tasks only complete when the viewport actually draws.** With the
  editor app in the background the task queues forever — and per-tick
  `editor_invalidate_viewports()` alone does NOT unblock it (measured: 120 ticks, nothing). The
  lever that works: set `bThrottleCPUWhenNotForeground=False` on EditorPerformanceSettings for
  the duration of the run (native.py saves + restores it). The moment it flipped, a stalled
  28-shot run completed in ~15 s with the editor still backgrounded.
- **Reflection on stub-less classes requires the EXACT C++ property name.** `EditorPerformanceSettings`
  is missing from the `unreal` module; reach the CDO via
  `unreal.load_object(None, "/Script/UnrealEd.Default__EditorPerformanceSettings")` and use
  `"bThrottleCPUWhenNotForeground"` — the snake_case name raises "Failed to find property".
  `dir()` on such objects lists no reflected properties either; discover names with MCP
  `ObjectTools.list_properties`.
- **`LevelEditorSubsystem.load_level` back out of the dirty stage does NOT prompt** — the
  never-saved stage's changes are discarded silently and the original level comes back
  (verified live). This is why the native tool can restore the user's level at the end.
- **The studio stage reloads EMPTY.** `make_review_stage.py` reports `saved=True` and lists
  `AR_KeyLight, AR_Floor, AR_FillLight, AR_SkyLight`, but those actors went into **external actor
  packages (OFPA)** that never persisted — reload the level and `find_actors` returns no lights at
  all, so **every capture comes back pure black** (verified 2026-07-27; a full 28-shot run was
  thrown away). `capture_review.py` therefore spawns its own rig each run
  (`DirectionalLight` + `SkyAtmosphere` + `SkyLight` + a 40 m `/Engine/BasicShapes/Plane` floor)
  and never saves. Don't "fix" the level asset — the runtime rig is the fix.
- **Always shoot one `--test` frame and LOOK at it** before the full set. Black frames are
  ~250 KB PNGs that look like perfectly healthy files in a directory listing.
- **`load_level` refuses a level that is already open with unsaved changes** —
  `Cannot load '<level>': the level has unsaved changes. Save the level before loading it.`
  Compare against `get_current_level` and skip the load when you are already there.
- **MCP tools only register if the editor was running when the session started.** Boot it
  mid-session and `unreal-mcp` stays absent — but the server is fine. Talk to it over HTTP with
  `mcp_http.py`; that path also keeps multi-MB base64 frames out of the context entirely.
  `tools/call` needs the `Mcp-Session-Id` header from `initialize`, and the SSE reply has no
  Content-Length, so **urllib reads it as zero bytes**.
- **⚠️ Never wait for the MCP response stream to close.** The reply has no Content-Length and no
  chunk terminator, so a client that reads to EOF (plain `curl`, as this skill originally did)
  pays the server's **15 s keep-alive on every single call**. It looks exactly like a slow
  editor: each `CaptureViewport` measured a flat **16.0 s**, identical whether the editor was
  focused or background — and `CaptureEditorImage`, a plain window grab, "took" 16.0 s too. That
  constant, focus-independent figure is the tell. Reading incrementally and returning on the
  first `data:` frame gives **0.33 s** per capture: a 28-shot review went from ~8 min to ~40 s.
- **`SlateInspectorToolset.Click` cannot fire a ToolMenu command.** It returns
  `{"returnValue":true}` on both the toolbar button and the Tools-menu entry, and nothing runs —
  no log line, no process. Use it to *verify a button exists* (`WaitFor {text:"Asset Review"}`,
  or `Snapshot` and look for the entry), not to exercise it. The click→python hop is the one
  link only a human press covers; `Scripts/asset_review/check_asset_review_click.py` covers everything on the
  far side of it (selection reading, the guards, the exact argv) with Popen intercepted.
- **Base64 blows the context** — never read a CaptureViewport result inline; always decode from the spilled `.txt`.
- **Only Directional/Sky lights are safe to relocate.** Point/Spot/Rect lights encode lighting in their position.
- **`set_actor_transform` resets unset fields** — pass full location+rotation+scale every time (project memory).
- **Negative CLI coords** need the `--min=-x,…` `=` form.
- **An open Sequencer locks the viewport** — `CaptureViewport` uses the explicit `captureTransform`, so it is
  unaffected, but `SetCameraTransform` would be. Prefer passing the transform to `CaptureViewport` directly.
- **90° FOV assumption** — if the viewport FOV differs, framing scales; pass `--fov` to `gen_poses.py`.
- **Verify by counting output files**, not by exit status (silent-success is the house style here).
- **Restore the scene** (lights) and do **not** save the level — the review must leave no trace.
- **Output goes to `/Volumes/AachenAPFS/AssetReviews/`, never `~/Desktop` and never T7** — a
  Desktop run was cleaned up and the whole shot set was lost while the published artifact lived
  on, leaving no source to update it from.
- **The editor must be running *before* the session starts** for the `unreal-mcp` tools to be
  registered. Booting it mid-session is not enough — the MCP client connects at startup, so after
  launching the editor the user has to reconnect (`/mcp`) or restart Claude Code.

## Customization
- Shot density / heights / distances: the tunable fractions at the top of `gen_poses.py`.
- Compression: `decode_captures.py --jpeg <quality,maxdim>` (default `58,1200`).
- Section names & labels: edit `manifest.json` after generation (it's the single source the gallery reads).
- **Stage lighting:** intensities/angles live in `Scripts/asset_review/make_review_stage.py`
  (`AR_KeyLight` 6.0, `AR_FillLight` 2.0 no-shadow, `AR_SkyLight` 1.0 real-time). Re-run the commandlet
  to re-light — it recreates the level from scratch. ⚠️ Light components must be reached via
  `actor.get_component_by_class(unreal.DirectionalLightComponent)` — the `directional_light_component`
  attribute does **not** exist in UE 5.8 Python.

## Reference run
**Native pipeline validation, 5 Aug 2026** → `ClothNative_Review_2026-08-05-1003/` (studio mode,
4 meshes, 28/28 shots at 2560×1600 in ~14 s, ran to completion with the editor backgrounded) and
`NPC_V2_Fur_Review_2026-08-05-1010/` (in-place mode via the real `on_click` path, level lighting,
full camera/throttle restore) — both under `/Volumes/AachenAPFS/AssetReviews/`.

Legacy MCP pipeline: `Cloth` robe + 3 cap trims, 27 Jul 2026 → `/Volumes/AachenAPFS/AssetReviews/Cloth_Review_2026-07-27/`
(`manifest.json`, `findings.json`, 28 PNGs ≈ 62 MB, `web/`, `run.log`, `ceremonial-robe-review.html`).
One command: `capture_review.py --out "$OUT" --name Cloth --meshes <the four mesh paths>`
(28 shots in ~35 s — 0.33 s per capture; union bounds 119 × 42 × 185 cm, orbit radius 227 cm, front `+Y`).
Published artifact: `https://claude.ai/code/artifact/34ad23aa-72c5-419a-b4e5-da450f361143`
— republish to **that URL** (Artifact `url:` param) so the link the user already has keeps working.
The original run was written to `~/Desktop` and is gone; that is why the default moved (§Runbook).
