---
name: character-garment-handoff
description: "Prepare a garment for a NEW MetaHuman character: the Blender to Unreal hand-off contract (FBX LOD chain, two texture sets, manifest.json schema 1, slot order), the registry entry in Scripts/mh_outfit/outfits.json, the wearer block for that character, and the first mho stages (source, intake, fit) that prove the hand-off before any cloth is built. Use when asked for a new garment, dress or costume for a character, to prepare the hand-off for mho, to register an outfit, or to dress a second character in an existing garment. Cloth and wardrobe stages are the metahuman-outfit skill. · v2026-12-11 11:28"
---

# Character garment hand-off: Blender → `mho` registry → fit

DRAFT 2026-12-07 - not yet run on a new character

Source: doc 35 s3.2 (`docs/metahuman/35-character-pipeline-plan.md`). Owner of the stages after `fit`:
[metahuman-outfit](../metahuman-outfit/SKILL.md) (via `mhc` P2o). Blender side of ONE gown (Rotrud's): [metahuman-garment](../metahuman-garment/SKILL.md).
No second garment has ever gone through this route; the first one will expose Rotrud-only assumptions. Say so on the report.

## Inputs
Reference images; the wearer's build #1 body (from `mhc run <N> --to P1b`); a garment name (`Name`: letters and digits, a letter first).

## Steps
1. **Blender project** under `Blender/mh_outfit/<Project>/` (the mirror; `mho` never opens the `.blend`, never writes the source).
   Rules that hold for any garment (CLAUDE.md s3, metahuman-garment): skin to `metahuman_base_skel`, transfer source
   `/Game/MetaHumans/Common/Common/m_tal_unw_body_preview` (never `m_tal_unw_body`), include the Face mesh as a static neck reference,
   normal maps OpenGL (flipped on import). TO BUILD: a generic authoring recipe for a garment that is not the Crimson Gown - `metahuman-garment`
   is that gown's history; doc 35 s4 item 4 proposes moving it to a `references/` file (an edit to an existing skill, the lead merges it).
2. **Audit in Blender**: `audit_garment('<mesh>', '<armature>')` from `.claude/skills/metahuman-garment/scripts/audit_garment.py`
   (structure + skin weights only; it does not certify fit).
3. **Export the hand-off** to `<mirror>/<handoff>/` (registry `handoff`, `"Unreal"` for the gown). What stage `intake` REFUSES unless true
   (`Scripts/mh_outfit/stages/s_intake.py`): `manifest.json` has `schema` 1 and `asset` = the registry's `asset`; `lods[]` each with `lod`, `triangles`
   (int), `file` = exactly `SKM_<asset>_LOD<n>.fbx`, optional `bytes`/`slots`; `slot_order` equals the registry's `slot_order`; per-LOD slot
   triangles add up; a `slots` table (full set, folder `Textures/`) and `slots_android` (device set, `Textures_Android/`) with, per slot, a
   `base_color`, `normal` and `orm` file (a bare file name, size matching the PNG header) plus `source_material`/`specular`/`two_sided`;
   no file newer than the manifest (write it last); `engine.normal_maps` says OpenGL. The lowest LOD = fewest triangles.
   The exporter: `Scripts/chargen/handoff_manifest.py write --spec <spec.json>` writes this manifest LAST, after the FBX LOD chain and both texture sets; `handoff_manifest.py check <handoff dir>` re-reads it against its files (CharGen S7,
   docs/chargen/15 s4). Run `check` before `mho` intake.
4. **Register** an entry in `Scripts/mh_outfit/outfits.json`. Keys of the one existing entry (`RotrudCrimsonGown`): `source`, `mirror`
   (`Blender/mh_outfit/<Project>`), `handoff`, `asset`, `lod` (`lowest`), `intake` (`fbx`), `skeleton`, `fit_source_body`, `fit_size_name`,
   `slot_order`, `presets` (`sim` `bodies` `proof` `look`), `wearer`, `hides`, `source_body_mesh`, `collider_source`, `wearers.<Character>`.
   The first `wearer` of the existing entry is Rotrud 2 and is never written; a character that is not the first wearer needs a block
   `wearers.<Character>` (blueprint, character, takes_off, body, body_mesh, lab, collider - see `RotrudTripo`). Only `RotrudTripo` has one:
   a new wearer's collider is measured, not copied (`probes/ue_probe_collider_fit.py`).
5. **Run the asset stages** (no level touched):
```bash
PY=/opt/homebrew/bin/python3.13
$PY Scripts/mh_outfit/mho.py doctor
$PY Scripts/mh_outfit/mho.py run <Name> --to fit [--wearer <Character>] [--keep]
$PY Scripts/mh_outfit/mho.py status <Name>
```
   Stages in order: `source intake textures materials mesh simmesh collider cloth outfit bodymask item register fit dress lab proof preview measure`.
6. Hand to `mhc`: `mhc new <N> ... --outfit <Name>`; P2o runs `mho.py run <Name> --go dress,lab,proof,preview,measure --go-words ...`
   (the operator's dated words, never invented; GO stage `outfit`).

## Gates
- `source`/`intake` PASS (mirror in step, no `.git`, no link on its path, every file read off disk).
- `fit` (`stages/s_fit.py`): inside-body share of free particles <= 0.5 % (`INSIDE_SHARE_MAX = 0.005`), render vertices likewise, `render_still_share_max` 0.01,
  no THROWN render vertex (a move > 10 cm off the garment's move within 6 cm). The preset (`presets/bodies/default.json`) states the live numbers: read it, not this text.
- G2-W07 (collider is this wearer's), G2-W04, G2-H16 at P2o.

## Pitfalls
- A mesh problem goes back to the Blender side with the sha; read the FBX headless in Blender before blaming the tool.
- Do not touch `/Game/Rotrud/`, the second agent's folders; never save the cinematic level; the editor is shared (coordinate).

## Report
Registry entry diff, `mho status <Name>`, the fit numbers, the TO BUILD gaps hit, and that this was the first non-Rotrud garment (or not).
