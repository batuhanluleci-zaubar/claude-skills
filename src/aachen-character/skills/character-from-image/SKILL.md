---
name: character-from-image
description: "Make a MetaHuman character from ONE picture, in one command: Scripts/chargen/chargen.py chain run <Name> --image <file> - Tripo Studio's MCP cuts the figure out and splits the views (S0), each part (bald head, each garment, each accessory) becomes its own complete 2D image (S1, Tripo's Character Extraction way: Gemini if a key exists, a local image-edit model, or the Studio Canvas in Chrome), each part image becomes its own HD model with no holes (S2, tripo_image_to_model / multiview_to_model), UV unwraps (S3), textures at 4K read off the file (S4), assembles every part in one .blend at true scale (S5), and hands the bald head to metahuman-character (mhc P0-P10, 8K bake, no hair) (S6). Every stage has a gate; paid Tripo calls go through tripo_runner.py (guard, ledger, one idempotency key per intent). All characters bald; no KeenTools; garments next go to metahuman-outfit. Use when given a picture and asked for a character, a MetaHuman like this image, the parts of a character as models, the next character of the series, or to continue a character that stopped; in Turkish - \"bu görselden karakter\", \"referanstan MetaHuman\", \"parçalara ayır\"."
---

# Character from image: one picture → part images → part models → one .blend → a MetaHuman (8K, bald)

**The main route since 2026-12-10 (operator 05:50-06:20, the lead's consolidated message) is the CHAIN below.** One command:

```bash
/opt/homebrew/bin/python3.13 Scripts/chargen/chargen.py chain run <Name> --image <file> --approve-by "<YYYY-MM-DD> <who>: <words>"
```

(`chain plan | status | parts | extract | crosscheck <Name>`; code `Scripts/chargen/chain.py`, doc
[02 s4c](../../../docs/chargen/02-image-to-3d.md)). The bar stays: "fully realistic" (operator 2026-12-09).

| Stage | What | Tool (reference credits) | Gate - where it lives |
|---|---|---|---|
| **S0** | cutout + figure split of the RAW picture | `tripo_split_image` (0) - the MCP has no other cutout tool | `s0_cutout.py measure` on Tripo's alpha (coverage, 1 figure, background left, edge band, holes, interior) → `s1/split_t*/s0_gate.json`; views → `chain/views.json` |
| **S1** | **2D part extraction**, Tripo's Character Extraction way: the bald head, each garment, each accessory its own complete image, front (+ back) → `s1/parts/<part>_{front,back}.png` | backends in order: (1) Gemini / Nano Banana Pro only if a key exists (never bought), (2) a local open image-edit model (Qwen-Image-Edit / FLUX.1 Kontext, MPS), (3) **the Studio Canvas in Chrome** (Character Extraction template; Element Extraction for a part it misses; Nano Banana Pro) - the fallback | every part of `chain/parts.json` has its front on disk; alpha gate; likeness / consistency vs the source = critic (`image-verdict`) |
| **S2** | each part image → its OWN HD model, head first | `tripo_image_to_model` (one view) or `tripo_multiview_to_model` (front + back / side), HD v3.5, geometry detailed, `face_limit` 5,000,000 (the HD v3.5 detailed maximum), texture detailed, PBR (head: off) (70) | faces; **open boundary edges = 0, or only the part's named openings** (`parts_chain.py holes`) - a part is generated whole, so no holes by construction |
| **S3** | UV | `tripo_uv_unwrap` (20) per part - **skipped for a garment / accessory whose S2 model already has UVs and a >= 4096 texture read off the file; never for the head** (mhc P0 G0-08 wants >= 98 % of skin faces UV'd and G0-11 a de-lit albedo: RedGown01's raw HD head failed both, 95.39 % / mirror asymmetry 0.54 - S4's `delight` texture is the cure) (HD v3.5 detailed does: RedGown01 58-72 % cover, 4096 px; an unwrap drops the texture and costs a re-texture; `--force-uv` overrides) | UV coverage → `parts/<part>/uv/*.measure.json` |
| **S4** | 4K texture | `tripo_texture_model` detailed (20) from the part's own images; below 4096 px → `tripo_texture_upscale` (10); kept as is when S3 kept the S2 model | **4096 px read off the file** |
| **S5** | assembly | Blender `Scripts/chargen/blender/s5_assemble.py`: each part its own object, placed by `chain/placement.json` on the whole-figure model (hidden reference) at `--height`: per part `[z0, z1]` or `{"z", "yaw_deg", "scale_xy": [sx, sy], "offset": [dx, dy]}` (fractions of the height, -Y = front); read the bands off the reference's width profile; renders `s5/views/{front,side,back,three_quarter}.png` (Workbench, textured) | object count = parts, head / figure → `s5/s5_report.json`; **the views pass `image-verdict`** before they go to the operator (RedGown01 needed 3 rounds: the Tripo head came facing +X -> `yaw_deg -90`; the undertunic shows through the overgown until the overgown is ~16 % deeper) |
| **S6** | MetaHuman | `mhc new <Name> --head s5/<Name>_head_bald.glb --head-source tripo --hair none -- --texture-size 8192`, then `mhc run <Name>` | **mhc's own gates** (P0-P10; G1-09 = bake px; P2h records "no groom") - skill `metahuman-character` |

**Cross-check only, never the parts source:** the whole-figure model (`chain crosscheck`: S0's views →
`tripo_multiview_to_model`; RedGown01: 4,999,450 faces, closed, 3 x 4096 px) and `tripo_image_to_model
generate_parts=true` (texture off, granularity detailed) on the front figure - the part list, proportions and S5's
scale reference. `tripo_segment_model` is not the route.

**2D extraction: Studio Canvas only - not in the Studio MCP (v0.1.11, 39 tools) nor tripo-cli 0.11.5 (checked
2026-12-10).** Our own `chain extract` stage reproduces it with an image-edit backend; the prompt structure is in
[references/canvas-prompts.md](references/canvas-prompts.md).

How each stage runs and stops: [references/stages.md](references/stages.md). Gates and thresholds:
[references/gates.md](references/gates.md). The Tripo tools, keys and the runner: [references/tripo-studio-mcp.md](references/tripo-studio-mcp.md).

## Arm B - the canvas route (operator 2026-12-10 06:30: the whole chain inside Tripo's Agentic Canvas, beside arm A)

Repeatable by hand in the operator's Chrome (a NEW tab; no payment / wallet screens; never sign out). Tripo's own
template "Modular Game Character Assembly" (`studio.tripo3d.ai/canvas/templates/01a1c480-91c5-74d5-b470-d7e388fb5afd`)
is this chain; read it, do not run it. The node chain:

| Node (canvas name) | What it does | Settings for us |
|---|---|---|
| Upload | the operator's image as it is | `s0/source_operator.png` (front / side / back sheet) |
| Element Extraction | one image per text row ("Extract objects or parts from an image as separate images") | **Manual**, one row per part and view: bald head (front), each garment front, each garment back, each accessory - e.g. "Red overgown, back view (the figure seen from behind with the long braid), excluding body, head, hair, hands, cream undersleeves and belt cord" |
| HD Model (or Smart Mesh) | image -> 3D per part | HD, geometry detailed, highest face count |
| Smart UV | UV unwrap | - |
| Texture Generation | texture from the part image | 4K |
| AI 3D Lab | assembly preview | cross-check only - our assembly is S5 (Blender) |

Upload trap: the node menu's Upload opens a native picker. Patch `HTMLInputElement.prototype.click` to a no-op for
`type=file` in the page, click Upload (it arms the node), then `file_upload` into the canvas's hidden file input.
Export: select the HD Model node -> Export (GLB, 4k) -> the file arrives as a blob; to land it on disk, wrap
`URL.createObjectURL` (and no-op `revokeObjectURL`) before clicking Export, then POST the captured blob to a local
receiver. Canvas models are NOT in the Studio MCP's model list (`tripo_list_model_assets`), so S3 / S4 jobs cannot run
on them - they arrive UV'd at 4096 px anyway. Choosing per part: `chain/parts.json` `_extraction_choice.arm` "A" / "B"
(+ reason, by `image-verdict`); a "B" part takes `armB/<part>/*.glb` as its S2 model.
Files: download each GLB to `<work>/armB/<part>/`, then `chain.py compare <Name>` measures A and B the same way
(faces, open boundary, texture px read off the file, UV coverage) -> `armB/compare.json`.

## Rules of the chain

- **Every Tripo 3D call goes through the MCP and `Scripts/chargen/tripo_runner.py`** (headless `claude -p`, a guard
  that allows exactly the job's call once, a write-ahead record per idempotency key, the ledger, the night and pool
  caps). One key per intent; a sent key is never re-sent, only recovered.
- **The Canvas (S1 fallback) runs in the operator's Chrome in a NEW tab, driven by the session, nothing else touched**:
  no JS click on Continue, verify every reference edge, one upload per reference, at most 3 attachments per message,
  take the originals, never the 600-px thumbnails (memory `chargen-tripo-canvas-parts`).
- **A paid stage needs the dated words that approved the spend** (`--approve-by`); without them the chain stops
  (exit 3) and names the job. Credits for RedGown01 are open (operator 2026-12-10 05:55); every other character
  starts at the night cap in `Data/chargen/tripo_runner.json`.
- **No holes:** a part ships closed; only a garment's designed openings (neck, sleeves, hem) stay open, named in
  `chain/parts.json` (`"openings": [...]`).
- **Bald:** every character is bald for now: the head is the bald head image's own model; mhc runs with `--hair none`.
- **No KeenTools** (operator 2026-12-10 06:00): no FaceBuilder / GeoTracker / `kt_*` step anywhere.
- **S6 needs the editor:** ask the lead for the window first; then `--editor-window "<YYYY-MM-DD HH:MM> lead: ..."` and
  the operator's `--go-words`. One MetaHuman per character, edited in place.
- Pictures are judged by the `image-verdict` subagent, never in the conductor's context. Every finished result gets a
  critic round before it is adopted.
- **Next hand-off (not built):** each garment model → skill `metahuman-outfit` (`Scripts/mh_outfit/mho.py`, CA_ → OA_ → WI_);
  accessories → `metahuman-jewellery`.

---

## Superseded routes (kept for reference, not deleted)

**Superseded 2026-12-10 by the chain above** (operator via the lead: Tripo's split, part images, one model per part
image, no own normalize, no KeenTools; the Canvas stays as S1's fallback backend). What follows is the 2026-12-09 route (CG0-CG8: own normalize, the
Agentic Canvas part sheets, per-part image-to-3D, the conform-only head of route 1). Its code still runs and its tests
still pass; do not start a new character on it.

- **superseded - operator 2026-12-10: no KeenTools** - route 1's C29 grey floor (`route1_r12.py` KT_GREY_DROPPED) and the
  F2 ceiling (`probes/face_only_try.py`) measured against a KeenTools head from `Data/photo2mh/keentools_woman`. Read-only
  references; the chain never calls them.
- **superseded 2026-12-10 06:05-06:20: `tripo_segment_model` as the parts source** - briefly the route, now a
  cross-check only (`parts_chain.py op-job ... segment` and the `complete` loop still work).
- **superseded - operator 2026-12-10: the cutout is Tripo's** - the local BiRefNet / ISNet cutout (`s0_cutout.py <image>`)
  stays only as the measured reference row of S0.

## Character from image: one picture → a cinematic MetaHuman

> **The bar (operator, 2026-12-09 15:45): "the goal is to produce the characters fully realistic".** Every stage aims at a
> photoreal cinematic MetaHuman of Rotrud 2's class - never a stylised or game-asset look: likeness to the reference
> (CG3-01), skin / eyes / teeth at MetaHuman quality, real cloth simulation (Chaos Cloth, never baked rigid), strand hair,
> PBR accessories with baked detail, cinematic light. A stage that can only reach "stylised" (e.g. a Tripo mesh as the
> final head instead of a MetaHuman conform) says so in its gate and routes to the realistic path.

**Status 2026-12-09: every stage CG0-CG8 built and tested offline (WP1-WP10, 56 tests); a dry-run character runs CG0 ->
CG8 end to end with stand-ins. Nothing has run live yet:** the first paid call is M1's Tripo canvas (lead: up to USD 10).
From CG3 on a live character stops with `WAITING` and its live steps (editor jobs, mho / mhg / mhj runs, renders) -
`$CG live <Name>` prints them with machine, editor yes/no and minutes. Known gaps, reported as NOT BUILT, never as a
pass: GarmentCode pattern route (CG5-01/02), an mhj kind for a rigid non-ring piece (a brooch), loose hair with no
braid in mhg (CG6-00), the editor job that writes the shot sequences (CG8 L8b).

Design: [docs/chargen/12](../../../docs/chargen/12-one-skill-plan.md) (this skill, its stops, M1-M7) on top of
[00](../../../docs/chargen/00-overview.md) (stages CG0-CG9) and [01](../../../docs/chargen/01-canvas-parts.md) (the
canvas). Lookups: [references/stages.md](references/stages.md), [references/gates.md](references/gates.md),
[references/canvas-prompts.md](references/canvas-prompts.md), [references/operator-points.md](references/operator-points.md),
[references/failures.md](references/failures.md), [references/tripo-studio-mcp.md](references/tripo-studio-mcp.md).

**Tripo side, operator rules (2026-12-09):** work in Tripo Studio's **Agentic Canvas** (studio.tripo3d.ai/canvas), not the
single Generate Image page - one canvas per character, its nodes set to Nano Banana Pro (GPT Image 2 is the node default).
And **every part comes out as its own image**: head, hair, each garment, each accessory - never only the whole figure
(canvas nodes Element Extraction / Head Extraction / Asset Extraction; the A-pose views come first, the parts from them).
Lessons from RedGown01 (STUDIO, 2026-12-09): crop the head from the front view and condition on that crop - a
regenerated head loses the face; the extraction invents accessories (earrings, a crown) unless the prompt says "invent
nothing, she wears none"; the canvas thumbnails are 600-px signed resizes - take the originals (the unresized URLs in
the page's state). The missing views go out as `$CG prompts <Name> --out <file>` (S1 once per identity set in
`input/canvas_refs.json`, the best mean CG1-01 kept on `canvas-in`).

**CG2 on Studio credits (2026-12-09):** `--mesh-provider tripo_studio_mcp` writes one job per part to `<work>/mcp_jobs/`
and waits; a Claude session with the official Tripo Studio MCP connected (the operator connects it - `claude mcp add` +
login, personal account) executes each job's steps and drops the GLB + result in `<work>/mcp_in/`; the next `run --live`
gates it like any mesh. Head 40 / garment, accessory 45 reference credits, capped at 1,000 (doc 02 s3b).
**Executing a Tripo MCP job** (you have `mcp__tripo__*` tools): follow
[references/tripo-studio-mcp.md](references/tripo-studio-mcp.md) - one job at a time, labels not order, one write per
key, never print a token / grant / signed URL. What each MCP tool can and cannot do for CharGen, costs and the open
experiments: [docs/chargen/14](../../../docs/chargen/14-tripo-studio-mcp.md). Unattended (approved jobs, headless `claude -p`, caps): `Scripts/chargen/tripo_runner.py`, doc 14 s11.

`CG=/opt/homebrew/bin/python3.13 Scripts/chargen/chargen.py` below. Exit codes: 0 done, 1 FAIL / refused, 3 waiting for
the operator or the critic (or stopped before a paid call), 4 stage not built.

### The run

1. **Preflight.** `$CG doctor`. It prints keys as `present` / `absent` only. Is a key absent for the provider you need?
   Say which one and how the operator sets it, then stop: `TRIPO_API_KEY` in the environment (the name
   dogfood-simulator uses), or `security add-generic-password -s chargen-tripo -a $USER -w`, typed by the operator. Never type, echo or store a key.
   The work root (`CHARGEN_ROOT`, default `/Volumes/AachenAPFS/CharGen`) needs 50 GB free.
2. **Name and brief (CG0).** Pick a name: letters and digits, a letter first (`Steward01`).
   - Look at the reference through the `image-verdict` subagent, never in your own context. Write `brief.json` with
     every part. The schema is in [references/stages.md](references/stages.md).
   - Run `$CG new <Name> --image <file> --brief brief.json --origin generated|photo|art --licence "<what the operator
     said>" [--height --sex --tier --era]`.
   - The critic answers CG0-02 ("exactly one person, whole figure visible?"). Record it with
     `$CG verdict <Name> --gate CG0-02 --pass|--fail --why "..."`.
   - Then `$CG run <Name> --to CG0`.
3. **H1a.** Run `$CG board <Name>`, send the operator the page (`board/index.html` in the work dir) and the part list,
   and wait for their words. Then `$CG sign <Name> --item partlist --verdict approve|redo --words "<YYYY-MM-DD> operator:
   <their words>"`. Never invent the words. A redo: fix `brief.json`, run `$CG brief`, run CG0 again. The old sign is
   void by itself.
3b. **Normalize (CG0n, operator 2026-12-09: "input is never clean").** `$CG run <Name> --to CG0n` splits a sheet into
   figures (fitted background, so a studio gradient is background), names the views by face yaw, measures the pose
   (arm span: T >= 0.70, A 0.38-0.65) and writes `input/refs/<view>.png` (the identity references) and, for a sheet,
   `input/views/<view>.png` in A-pose. A view not in A-pose needs a repose: the API route stops before the paid call
   (`--live`; Tripo's API wallet is separate from Studio's and was 0 on 2026-12-09), or the **Studio route**: Tripo
   Studio in the operator's Chrome (his sign-in, his web credits; slower, one view at a time, every crop as a reference),
   downloads imported with `$CG normalize <Name> --view front=<png> --view side=<png> --origin "tripo-studio CG0n,
   Nano Banana Pro"`. Use Studio when the API wallet is empty or the operator asks for it. The critic answers CG0n-07
   per view (`--gate CG0n-07 --scope front`). One figure in another pose: CG1's S3 makes the A-pose views from the crop.
4. **Canvas (CG1).**
   - Existing pictures of the character (an Arcanum profile's pictures) go in first, one view each:
     `$CG view <Name> --sheet S2 --view left90 --file <png> --origin "Arcanum profile <figure>"`. A view that passes its
     gates is never generated.
   - `$CG run <Name> --to CG1`. With Tripo (the default) or Gemini and no `--live`, it stops before the first paid call and prints the views,
     calls and USD. Show that to the operator and wait for a yes before you run with `--live`.
   - The stage retries each view up to 4 times for a hero (2 otherwise), with the failing gate's reasons in the prompt.
   - When every view passes, it waits for CG1-07. For each sheet, the critic reads `canvas/<sheet>/contact.png` and
     answers [references/canvas-prompts.md](references/canvas-prompts.md) s3. Record each answer with
     `$CG verdict <Name> --gate CG1-07 --scope <sheet> ...`, then run again; nothing is made twice.
5. **On FAIL.** Read `$CG gates <Name>` and act per [references/failures.md](references/failures.md). Never loosen a
   threshold. A waiver is only the operator's dated words: `$CG waive <Name> --gate <G> --scope <S> --words "..."`.
6. **H1b.** `$CG board <Name>` → the operator approves the canvas (`--item canvas`).
7. **CG2 meshes.** `$CG run <Name> --to CG2` (stops before the paid 3D calls like CG1; `--mesh-provider` overrides the
   route). The critic answers CG2-07 per part on `parts/<id>/turntable.png`.
8. **CG3-CG7.** `$CG run <Name> --to CG7`. Each stage either finishes or prints `WAITING - live steps: ...`; hand them
   to the lead / operator (`$CG live <Name>`), then run again - results are read off disk (`CHARGEN_UE_ROOT`).
   Registry writes are explicit: `--only CG5|CG6|CG7 --register` (outfits.json, mhg styles, pieces.json - commit by
   path). The hair needs the critic's S5 reading in `hair/reading.json` (schema: `stages/cg6_hair.py`). A live
   garment's base colour needs `--only CG4 --bake`. Motion: `$CG motion <Name> --garment <g> --preset <p>` after each
   mho proof trial.
9. **CG8 + H3.** `$CG run <Name> --to CG8` writes `cinematic/shots.json` and `board/h3.html`; the critic answers
   CG8-01 (`--scope T5`) and CG8-04 (`--scope T1+T3`); the operator signs `--item review`.
10. **Report.** The stage table, the gate counts (PASS / FAIL / BLIND / WAIVED), the spend from the record, what waits on
   the operator, and the four git lines (Branch / Commits / Left out / Merge-ready).

### Rules

- Images are read by the `image-verdict` subagent, never loaded into the conductor's context. The conductor reads gate
  rows and verdicts.
- A paid call needs `--live` **and** the operator's yes to the printed estimate. The manifest's `budget_usd` (default
  15) stops the run before it would be passed. The operator raises it in the manifest.
- Every provider you use is recorded in the manifest with its licence (the CLI does it). The source image's origin and
  licence are recorded at `new`. Operator ruling 2026-11-26/27: any licence may be used, but every one is recorded.
- A dry-run picture never stands in for a live one. The board stamps them DRY RUN.
- Character data: `Scripts/chargen/characters/<Name>.json` (manifest) and `records/<Name>.json` (record) go into git, by
  path. Pictures stay in the work root. Their sha256 is in the record.
- Later stages: one editor at a time (the `mhc` lease); no agent fleet during a render; go words and the groom bind
  click are the operator's.

Tests: `/opt/homebrew/bin/python3.13 Scripts/chargen/tests/run_all.py` (offline, ~3 min with Blender; set
`CHARGEN_NO_BLENDER=1` to skip what needs it).
