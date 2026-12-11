# Stages - the chain (main route since 2026-12-10, the lead's consolidated route 06:20)

`Scripts/chargen/chain.py` (also `chargen.py chain ...`). State: `<work>/chain/chain.json`; part list:
`<work>/chain/parts.json` (`[{"name", "kind": head|garment|accessory, "openings": [...], "pbr": bool}]`, the head first;
default the bald head alone); S5 heights: `<work>/chain/placement.json` (`{"<part>": [z0, z1]}`, fractions of the
figure's height). A stage whose entry is PASS is skipped; `--redo S2` runs it again. Exit 0 done, 1 FAIL, 3 waiting.

| Stage | Reads | Writes | Stops at |
|---|---|---|---|
| S0 | `--image` (→ `s0/source.png`) | `mcp_jobs/s1_split__tN.json`, `s1/split_tN/split_*.png` + `result.json` + `s0_gate.json`, `chain/views.json` | a figure failing the cutout gate; < 2 figures |
| S1 | `chain/parts.json` | `s1/parts/<part>_{front,back,left,right}.png` (the bald head: `head_bald_front.png` + the free multiview `s1/head_bald_mv/S2__{left90,back,right90}__bald.png`) | a part with no front image (prints which backends can run: `chain extract <Name>`) |
| S2 | S1's images | `mcp_jobs/<part>__pN.json`, `parts/<part>/p1/<part>_pN.{glb,json,measure.json,holes.json}` | `--approve-by` missing; a job written but not landed; a part open beyond its named openings |
| S3 | S2's models | `parts/<part>/uv/` | |
| S4 | S3's models + the part's images | `parts/<part>/texture/`, `parts/<part>/upscale/` | px < 4096 after the upscale |
| S5 | S4's GLBs, the cross-check figure, `chain/placement.json` | `s5/<Name>.blend`, `s5/<Name>_head_bald.glb`, `s5/s5_report.json` | a part without a height band |
| S6 | S5's head | mhc manifest `Scripts/mh_character/characters/<Name>.json`, mhc's records | no editor window / go words |

**S1 backends** (`chain extract <Name>` lists them, never printing a key): (1) Gemini / Nano Banana Pro - only if a key
already exists (`CHARGEN_GEMINI_API_KEY` / keychain `chargen-gemini`; none on 2026-12-10, never bought); (2) a local
open image-edit model (Qwen-Image-Edit / FLUX.1 Kontext dev on MPS) - NOT BUILT on 2026-12-10 (none installed; the
internal disk had 8.5 GiB free, AachenAPFS 28 GiB); (3) the Studio Canvas in the operator's Chrome (Character
Extraction template, Element Extraction for a missed part, Nano Banana Pro) - the fallback, driven by a session.

**Cross-check only** (`chain crosscheck <Name>`): the whole-figure model from S0's views - the part list,
proportions, and S5's reference. The bald head: the MCP has no "remove hair" tool, so its front is an S1 image;
everything after it is MCP.

---

## Superseded (2026-12-10) - the CG0-CG8 stage table

## Stages (docs/chargen/00 s1) - what is built

| Stage | Name | Code | Status 2026-12-09 | Stops at |
|---|---|---|---|---|
| CG0 | brief | `Scripts/chargen/stages/cg0_brief.py` | built, tested | critic CG0-02, then H1a (`sign --item partlist`) |
| CG1 | canvas | `Scripts/chargen/stages/cg1_canvas.py` | built, tested on dry-run + a fake Tripo server; no live call yet (Tripo default, Gemini fallback) | paid-call stop, critic CG1-07 per sheet, then H1b (`sign --item canvas`) |
| CG2 | meshes (image-to-3D per part) | - | designed, docs/chargen/02 | |
| CG3 | MetaHuman (mhc --to P1b / mhfm) | - | designed, 04 | |
| CG4 | Blender merge + fit | - | designed, 03 | |
| CG5 | garments (mho) | - | designed, 05 | go words |
| CG6 | hair (mhg) | - | designed, 06 | go words + bind click |
| CG7 | accessories (mhj) | - | designed, 07 | |
| CG8 | cinematic | - | designed, 08 | H3 (`sign --item review`) |

### brief.json (CG0 input, written by the skill from the reference)

```json
{"parts": [
  {"id": "head",   "class": "head",      "notes": "short beard, weathered skin"},
  {"id": "body",   "class": "body",      "notes": "lean, broad shoulders"},
  {"id": "tunic",  "class": "garment",   "layer": 1, "physics": "cloth", "material": "wool twill", "colour": "#6b4f2a", "length": "knee"},
  {"id": "cloak",  "class": "garment",   "layer": 2, "physics": "cloth", "material": "heavy wool", "colour": "#2c3e5a", "shape": "semicircle"},
  {"id": "hair",   "class": "hair",      "notes": "shoulder length, wavy, centre part"},
  {"id": "beard",  "class": "facial_hair"},
  {"id": "brooch", "class": "accessory", "physics": "rigid", "attach": "cloak@right_shoulder", "colour": "#b08d3c", "material": "gilt bronze"}
]}
```

- `class`: head, body, garment, hair, facial_hair, accessory. Each maps to its tool (mhfm / mhc / mho / mhg / mhfm / mhj).
- A garment needs `layer`, with 1 next to the skin, and `physics: cloth`.
- An accessory needs `physics`: rigid, hanging, skinned or rope.
- Garments and accessories need `colour` as `#rrggbb`, read off the reference. Their `material` names an S7 swatch.
- `new` fills `name`, `tier`, `sex`, `height_cm`, `era` and `source` from the manifest.

### Sheets made from a brief (prompts in `Scripts/chargen/prompts.json`)

| Sheet | Views | Made when |
|---|---|---|
| S1 | front | always |
| S2 | front, left45, right45, left90, right90, back | always |
| S3 | front, side, back (A-pose, underlayer) | always |
| S4.<garment> | flat_front, flat_back, worn_front, worn_side, worn_back | per garment |
| S5 | front, side, back, top | one hair part |
| S6.<accessory> | front, side, back, scale | per accessory |
| S7.<material> | tile | per distinct garment / accessory material |

Steward01's test brief makes 31 views in 10 sheets.

### Files

- Work dir `$CHARGEN_ROOT/<Name>/`:
  - `input/reference.*`
  - `brief.json`
  - `canvas/<sheet>/<view>_t<try>.png`, with the accepted view as `<view>.png`
  - `canvas/<sheet>/contact.png` for the critic
  - `board/index.html`
  - `.lock`
- Git: `Scripts/chargen/characters/<Name>.json` (the manifest: source, licence, providers + licences, budget) and
  `Scripts/chargen/records/<Name>.json` (the record: stages, fingerprints, gate rows, verdicts, signs, waivers, and every
  provider call with price and sha256, never a key).
