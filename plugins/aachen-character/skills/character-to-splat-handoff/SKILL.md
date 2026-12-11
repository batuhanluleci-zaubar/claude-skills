---
name: character-to-splat-handoff
description: "Link a character finished by mhc (P10) to the 4D splat pipeline: map its level, fork class and take sequences into a char4d manifest, make the takes the splat needs (base talking take, ROM, idle, one more talking take) exist in UE, create the character catalog entry, and prove it with char4d.py plan. Use when a new MetaHuman is done and its 4D splat, hero and crowd splats on the Aura, web or Arcanum is next, or when asked how to get from mhc to char4d. The splat stages themselves are the character-4d-splat skill. · v2026-12-11 11:28"
---

# Character → splat hand-off: `mhc` P10 → `char4d.py` S0

DRAFT 2026-12-07 - not yet run on a new character

Source: doc 35 s3.6. Next skill: [character-4d-splat](../character-4d-splat/SKILL.md) (its s0 says the character must already be finished by `mhc`). `grep -rli splat Scripts/mh_character`
finds nothing: `mhc` has no splat stage. Design docs: docs/splat/77 (playbook, s10 manifest, s11 catalog), 128 (plan, M0 gate), 130 (tasks).

## Preconditions
`mhc gates <N>` clean, review approved, P10 passed; `L_Char_<N>`, fork `BP_<N>_Scene`, face AnimBP, at least one take `SQ_<N>_Take`. Skeleton `metahuman_base_skel`.
`mhc` paths (`mhc_profile.py`): level `/Game/Aachen/Maps/L_Char_<N>`, sequence `/Game/Aachen/Characters/<N>/Animations/SQ_<N>_Take`, manifest `actor_class` `BP_<N>_Scene`.

## Steps
1. **Takes** (character-4d-splat s0): a base talking take, a ROM, an idle, one more talking take, then one take per scene. TO BUILD: `mhc` creates none of the ROM or
   idle takes (P4t makes a voice/take/idle/calibration take only). Existing helpers are Rotrud's: `Scripts/rotrud_splat/probes/show_sets/rom_plan.py`, `rom_capture_seq.py`
   (reads the catalog's `rom` block: `sourceSequence`, `captureSequence`, `hullTakes`, `fillBody`, `fillFace`; env `AACHEN_CHARACTER`) and `idle_capture_seq.py`, whose source sequence and
   MySlate_43 offsets are hard-coded to Rotrud. How a new character gets its ROM, idle and second talking take: skill [character-motion-takes](../character-motion-takes/SKILL.md) (2026-12-11).
2. **Manifest:** `python3 Scripts/rotrud_splat/char4d.py from-mhc <N> --out Saved/char4d/<N>.json` fills the schema-2 template from the `mhc` manifest, profile and record (level, `actorClass`, the base take `SQ_<N>_Take`, `heightM` from `body.height_cm`, an `mhc` block with body / face / device assets) and lists every field it cannot derive in `_todo` with the reason; ROM / idle / talk2 sequences stay `<TODO: ...>` (test `Scripts/rotrud_splat/tests/test_char4d_mhc.py`). By hand: `char4d.py template` (examples `Data/splats/char4d/rotrud2.json`, `einhard_example.json`). Then fill the `_todo` fields:
   `character`, `level` (= `/Game/Aachen/Maps/L_Char_<N>`; the template's placeholder is the same shape), `actorClass` (`BP_<N>_Scene`), `heightM`, `skeleton`, `editorRoot`, `work`,
   `baseTake`, `jointTakes`, `takes.<t>` {`sequence`, `frames` "first-last:step", `rest`, `budget`, `gateFrames`}, `scenes`, `tiers`, `machines`. `load()` refuses a missing key or a
   take used but not in `takes`. The template's `sequence` placeholders point under `/Game/Aachen/Scenes/<Scene>/Sequences/`; `mhc`'s take lives under the character folder: use the real path.
3. **S0 character json per take:** `Scripts/rotrud_splat/characters/<c>_<t>.json` (`"base": "rotrud"`, keys `schema name displayName level actorClass sequence heightM heightSource audio`), then `python3 Scripts/rotrud_splat/rsplat.py characters`.
4. **Catalog:** `python3 Scripts/androidxr/character_catalog.py new <manifest>` prints a catalog to put at `Data/androidxr/characters/<id>.json` (every unknown marked NOT VERIFIED) and add to `index.json`;
   then `character_catalog.py show <id>`, `palettes <id>`, `cook-list --check`. Check the L3 light labels (`HL_FaceFill`, `HL_WindowBack`, `HL_WindowKey`) exist in `L_Char_<N>`: not verified for hall-set levels.
5. **Gate:** `python3 Scripts/rotrud_splat/char4d.py plan Saved/char4d/<N>.json` prints every stage for the new skeleton (also `char4d.py check <manifest>`: every script exists, every flag is in its source; `run <manifest> --dry`). Read `regionMap` (`Data/splat/regions/metahuman_base_skel.json`).
6. Then [character-4d-splat](../character-4d-splat/SKILL.md): capture needs the open editor (lock `Saved/AndroidXR/.lock_splat`), one heavy job per machine, Mac mini rules in `mini-ops`.

## TO BUILD
- ROM and idle take authoring for a new skeleton (above). - ~~A command that fills the manifest from the `mhc` manifest/record~~ BUILT 2026-12-07: `char4d.py from-mhc <N> --out Saved/char4d/<N>.json` (step 2); the take frames / rest / gate frames, ROM, idle and lights stay TODO. - The first scene's REF: a new character has none; its first packed set is the baseline (`character-4d-splat` s2).

## Report
Manifest path, catalog path, `char4d.py plan` result, takes present/missing, the open items.
