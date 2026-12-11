---
name: metahuman-groom
description: "Make a MetaHuman hairstyle in UE 5.8 as ONE groom asset - strands built in Houdini from a style preset, cards generated from the same strands, a one-piece mesh with baked textures, hair physics, a binding on the authoring head, a wardrobe item and a tile in MetaHuman Creator, a lit lab level, a physics proof in Play and pictures under the Android (Aura) preview - through Scripts/mh_groom/mhg.py or Tools > MetaHuman Groom. Use when asked for a new hairstyle, a groom for the Creator, hair cards or a hair mesh LOD, groom physics, or to check a groom under the Android preview. · v2026-12-11 11:20"
---

# MetaHuman Groom: a style preset → one groom asset with strands, cards, mesh, physics, a Creator tile

One command, about 8 minutes of machine time for a 105,880-strand hair (measured 2026-10-05, run `ToolProof`:
candidate 1 min 22 s, publish to register 3 min 41 s, check to report 2 min 48 s):

```bash
python3.13 Scripts/mh_groom/mhg.py doctor                                   # Houdini, Epic's groom tools, writer, editor bridge, disk
python3.13 Scripts/mh_groom/mhg.py list                                     # style presets, design files, runs
python3.13 Scripts/mh_groom/mhg.py run --name <Name> --style <style> --to sheet                 # a candidate and its pictures
python3.13 Scripts/mh_groom/mhg.py run --name <Name> --publish-as <Name> --title "<Tile>" \
    --physics braided_half_up --cards aura_default --to report \
    --go physics,cards,mesh,look,bind,tryon,lab,proof,preview \
    --go-words "<date> operator: <his words>" --bind-rule-lifted "<date> operator: <his words>"   # publish all of it
python3.13 Scripts/mh_groom/mhg.py status --name <Name>
python3.13 Scripts/mh_groom/mhg.py run --name <Name>                        # resume: done stages are skipped
```

Same thing from the editor: `Tools > MetaHuman Groom > New Hairstyle…` (package `Content/Python/mh_groom/`, which starts
the same script detached); beside it `Continue Last Run`, `Status`, `Open Lab Level` (goes to the level as it is; with a light chosen, or no level yet, it runs the lab stage again),
`Close Creator Try-on`, `Open Run Folder`. Runbook [docs/metahuman/27](../../../docs/metahuman/27-metahuman-groom-tool.md); flags
`Scripts/mh_groom/README.md`; how the first hair was designed [docs/rotrud/34](../../../docs/rotrud/34-braided-groom-pipeline.md);
physics [docs/rotrud/36](../../../docs/rotrud/36-groom-physics.md); cards and mesh
[docs/androidxr/24](../../../docs/androidxr/24-groom-lods-on-device.md).

Use `/opt/homebrew/bin/python3.13` (numpy and Pillow import there; `python3` has no numpy).

**Hand-off: a character's own hair goes through `mhc`** (skill [metahuman-character](../metahuman-character/SKILL.md),
runbook [docs/metahuman/32](../../../docs/metahuman/32-metahuman-character-pipeline.md)) - P2h runs mhg for it with the
manifest's dated words (`--publish-as <Name>`, `--go-words "<words> - groom"`), waits for the one bind click, reads the
groom back; P7h makes the device form on the BUILT groom of that wearer (UV2 light layout, the shoot, the light bake,
device instances, look fit, rows owner `mhc.hair`).

## The rule it serves (operator, 2026-10-04)

Every new groom is ONE groom asset with three representations: **strands** (LOD 0, the authored source), **cards**
generated FROM THE SAME strands (LOD 1), **one mesh** (LOD 2). Cards are never a second hairstyle.

## What it makes

`/Game/Aachen/Shared/Hairstyles/` — `Hair_<Name>/Hair_<Name>` (the groom), `…/Cards/`, `…/Meshes/`, `…/Materials/`
(slots `MI_Hair`, `MI_Hair_Cards`, `MI_Hair_Helmet`), `…/PHYS_Hair_<Name>`, `…/SM_Cord_<Name>` (gold), and beside the
folder `GB_Hair_<Name>` (binding on `MH_Groom_Head`) and `WI_Hair_<Name>` (what the Creator lists). Lab level
`/Game/Aachen/Maps/L_GroomLab_<Name>`. Try-on character
`/Game/Aachen/Characters/GroomLab/Blueprints/MHC_GroomLab`. Run folder `Saved/MHGroom/<Name>/` (`manifest.json`,
`run.log`, one folder per stage); review pictures `/Volumes/AachenAPFS/AssetReviews/<Name>_Review_<date>/`; registry
`Scripts/mh_groom/hairstyles.json` (keeps the hair out of the unused-asset scan).

## Stage order (the engine dictates it)

`toolchain → design → build → convert → alembic → gold → import → view → sheet` (candidate, no go), then
`publish → physics → cards → mesh → look → bind → item → register → check → tryon → lab → proof → preview → report`.

- **Physics before the binding**: the switch rebuilds the groom, and every groom event rebuilds each loaded binding.
- **Cards and mesh before the binding**: a binding built earlier has no card root data.
- A stage that needs the operator's go stops as *waiting*; the go is his dated words, given once, and the tool labels
  them per stage. Never invent the words.

## Traps (each measured live, 2026-10-05)

- A lab level HOLDS the groom: physics / cards / mesh jobs refuse beside it. The tool leaves it for a blank map first
  (`jobs/ue_open_level.py`).
- A cards / mesh gate that fails leaves the groom changed in memory, unsaved. `jobs/ue_drop_unsaved.py` puts the
  folder back to its files; nothing may be saved before that.
- The Creator's settings object has no `save_config` in Python: the wardrobe folder is written into
  `Config/DefaultMetaHumanCharacter.ini` as text and read back.
- Never propagate visibility to a groom component's children: they are the solver's Niagara components and draw red
  tubes.
- A bound, simulating component's bounds are far larger than the hair: frame from the card / mesh assets.
- Epic's verification is written for one hair per folder; in the library the neighbours' item messages are set aside
  (`library_neighbours`), every message about the hair's own item stays an error.
- Under the Android preview a strands LOD draws nothing, and the ENGINE's hair solver does not run (its emitter is
  off for the device profile). The tool names a project copy of the solver per simulated group
  (`/Game/Aachen/Shared/HairDevice/Solvers/`): with it the guides simulate there and the cards follow (measured
  2026-10-05/06: tips 16.6 / 58.9 cm at 30 fps). The solver's cost on the Adreno is not measured.
- The Android look is a LIGHT BAKE made in stage `preview` (README, "The texture bake of the device look"): the
  strands' look under the lab's light, read unlit through a mesh UV - cards 14.7 -> 4.9 dE8 against the strands, mesh
  20.2 -> 5.8, gold fitted to 5.4. It belongs to ONE light (the lab's Studio light). `--no-light-bake` keeps the lit
  device materials.
- Generator cards tear a baked plait. Braids that hang free become tubes: `--only cards --force cards --cards
  aura_ply_braids --cards-replace <group>` on a hair that has its cards (then `--to preview`; it needs `--rebind-go`).
  A braid that lies on the head is no better as tubes - leave it.
- Opening the Creator leaves in-memory wardrobe items for loose bindings of registered folders; `--close-creator`
  removes those without a file.
- The gold (cords, ornaments) rides INSIDE the groom on twin groups (`gold_<group>`, rows Cards / Cards / hidden
  Meshes - never a Strands row: its cards then draw nothing). It draws in the level, in Play and in the Creator's
  preview; the BUILD of a Creator character that wears such a hair is untested (a `check` on the twins' render roots).

## Never

- Bind to a character's face mesh, or touch the cinematic's hair, from this tool: bindings are made on the authoring
  head only; a character gets the hair through the Creator.
- Save the cinematic level, or run a gated stage without the operator's words.
- Judge a job by its return value: read the result file and the asset on disk.
