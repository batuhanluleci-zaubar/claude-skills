---
name: character-from-image
description: "Make a MetaHuman character from ONE picture, in one command: Scripts/chargen/chargen.py chain run <Name> --image <file> - Tripo Studio's MCP cuts the figure out and splits the views (S0), each part (bald head, each garment, each accessory) becomes its own complete 2D image (S1, Tripo's Character Extraction way: Gemini if a key exists, a local image-edit model, or the Studio Canvas in Chrome), each part image becomes its own HD model with no holes (S2, tripo_image_to_model / multiview_to_model), UV unwraps (S3), textures at 4K read off the file (S4), assembles every part in one .blend at true scale (S5), and hands the bald head to metahuman-character (mhc P0-P10, 8K bake, no hair) (S6). Every stage has a gate; paid Tripo calls go through tripo_runner.py (guard, ledger, one idempotency key per intent). All characters bald; no KeenTools; garments next go to metahuman-outfit. Use when given a picture and asked for a character, a MetaHuman like this image, the parts of a character as models, the next character of the series, or to continue a character that stopped; in Turkish - \"bu görselden karakter\", \"referanstan MetaHuman\", \"parçalara ayır\". · v2026-12-11 11:09"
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
- **Next hand-off:** each garment model → skill `character-garment-handoff` (S7, docs/chargen/15; `Scripts/chargen/handoff_manifest.py`), then `metahuman-outfit` (`Scripts/mh_outfit/mho.py`, CA_ → OA_ → WI_);
  accessories → `metahuman-jewellery`.

---

## The 2026-12-09 route (CG0-CG8)

Superseded 2026-12-10 by the chain above (operator via the lead: Tripo's split, part images, one model per part image,
no own normalize, no KeenTools). Its text was removed from this skill on 2026-12-11 (lead); it is in git history
(AachenUnreal `3de6ee2c0`) and in docs/chargen 00 / 12. Its code still runs and its tests still pass; do not start a
new character on it. Still true from it: `tripo_segment_model` and the whole-figure model are cross-checks only,
never the parts source; the local BiRefNet / ISNet cutout is only S0's measured reference row.
