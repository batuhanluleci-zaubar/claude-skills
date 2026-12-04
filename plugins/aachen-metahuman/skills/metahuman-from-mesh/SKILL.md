---
name: metahuman-from-mesh
description: "Turn a textured head mesh (Tripo, TripoSG, a scan, a sculpt - FBX / GLB / OBJ) into a MetaHuman Creator character in UE 5.8 with that head's shape AND its own texture - aligned to the conform template, conformed head-only (From Custom Mesh, Auto Solve, Save Pose), rigged, textured through a baked face base-colour override, built, placed in a review level. Optional per run: the head's own normal map, Creator hair / brow / beard / mustache grooms and their colour, eye colour, makeup, eyelashes, underwear, the body's height and build, several heads in a batch. Use when asked for a new MetaHuman from a head mesh, \"mesh to MetaHuman\", \"conform\", a new face for a character, another character \"the same way as RotrudNewMatahuman\", to re-bake a character's face texture, or to give such a character hair, a beard, another eye colour, a normal map or another body. Contains the one command (Tools > MetaHuman From Mesh / mhfm.py), its 22 stages with their gates, every option and what re-runs when it changes, the manual recipe it mirrors, and the measured traps. · v2026-12-04 11:58"
---

# MetaHuman From Mesh: a textured head mesh → a built MetaHuman wearing it

One command, any character, about 10 minutes (measured: 9 min 19 s for one uninterrupted run, the editor restart
included; 13.3 min with a normal map, hair, brows and a body height):

```bash
python3.13 Scripts/mh_from_mesh/mhfm.py doctor                                   # editor, Blender, DNA reader, memory, disk
python3.13 Scripts/mh_from_mesh/mhfm.py run --name <Name> --head <head.fbx|.glb|.obj> [options]
python3.13 Scripts/mh_from_mesh/mhfm.py status --name <Name>
python3.13 Scripts/mh_from_mesh/mhfm.py run --name <Name>                        # resume: done stages are skipped
python3.13 Scripts/mh_from_mesh/mhfm.py grooms [--json]                          # every hair / brow / beard name, colour presets
python3.13 Scripts/mh_from_mesh/mhfm.py body --name <Name> [--try "Fat=0.6"]     # the body's measurements; a what-if, nothing saved
python3.13 Scripts/mh_from_mesh/mhfm.py batch --dir <folder> | --list <batch.json>
python3.13 Scripts/mh_from_mesh/mhfm.py clean | delete --name <Name> [--yes]     # dry without --yes
```

Same thing from the editor: `Tools > MetaHuman From Mesh > New Character…` (package `Content/Python/mh_from_mesh/`,
which starts the same script detached). Docs: the tool and its architecture
[docs/metahuman/26](../../../docs/metahuman/26-metahuman-from-mesh-tool.md); the same result by hand in the Creator UI
[docs/metahuman/25](../../../docs/metahuman/25-mesh-to-metahuman-manual-recipe.md); the first run's record
[docs/rotrud/32](../../../docs/rotrud/32-rotrud-new-metahuman.md).

Use `/opt/homebrew/bin/python3.13` (numpy, Pillow, and the OpenRigLogic `dna` module import there; `python3` has no numpy).

**Hand-off: a character that must reach the Aura goes through `mhc`, not through mhfm by hand** - `mhc new` + `mhc run`
(skill [metahuman-character](../metahuman-character/SKILL.md), runbook
[docs/metahuman/32](../../../docs/metahuman/32-metahuman-character-pipeline.md)) runs P0 (the intake QC +
`mhfm.py run --only intake,align`) BEFORE mhfm's long run, mhfm `--until composite` (P1a), P1q (the template-UV map QC
and repair of mhfm's composites), then mhfm `--from bind` (P1b), with the options composed from the manifest (a Tripo head:
`--source-look --normal map|off`).

## What it makes

`/Game/Aachen/Characters/<Name>/` — `Meshes/<Name>Head/` (the conform input), `Meshes/DNA/MHC_<Name>_PosedBody_DNA`
(Save Pose), `Blueprints/MHC_<Name>` (the Creator character), `Textures/T_<Name>_Face_BC_vA` (the override),
`Blueprints/Built_MHC_<Name>/MHC_<Name>/BP_MHC_<Name>` (the build) — plus a review level
`/Game/Aachen/Maps/L_<Name>`, everything of the run under `Saved/MHFromMesh/<Name>/`
(`manifest.json`, `run.log`, one folder per stage) and a contact sheet in
`/Volumes/AachenAPFS/AssetReviews/<Name>_<date>/`. A character costs about 1 GB of content. Bake, sources and composite
share the folder `texture/`; every other stage has its own.

## The input contract

One head, upright and facing −Y after a Blender import (how Tripo and most generators export); a neck or bust may
hang below it. It must carry a **colour texture with visible eyes, brows and lips** (the contour tracker needs
them, and the texture is what gets baked), lit flat. The mesh is never edited: only one similarity transform is
applied. Turned heads: `--pre-rz-deg`. A head with hair geometry: `--region face`. About 100k triangles is fine.

## The options (all optional; doc 26 §5 has every value)

| Want | Option | Stage |
|---|---|---|
| the head's own normal map | `--normal source` (`map` / `geometry` / `full`; `--normal-strength`, `--normal-epic-detail`) | bake, composite, bind |
| Epic's skin instead of the head's texture (every Creator skin control keeps working) | `--skin epic` | bind |
| hair, eyebrows, beard, mustache, peach fuzz | `--hair S_Casual --brows M_Natural --beard M_Stubble --mustache S_Stubble --peachfuzz M_Thin` (`none` empties a slot) | style |
| their colour | `--hair-color auto` \| `default` \| a preset \| `melanin,redness[,white[,light]]`; `--brows-color`, `--beard-color` (default `hair`) | style (+ finish) |
| painted brows out of the texture | `--painted-brows auto` (removed when `--brows` is given) \| `keep` \| `soften` \| `remove` | composite |
| eyes | `--eye-color auto` (the source's own eyes: irises, white, pupil size - matched under a studio light in `finish`, gate ΔE 10) / `hazel` / `u,v`, `--iris 1-9` | style + finish |
| everything from the head | `--source-look` = baked skin, the source's normal map, painted brows kept, `--lid-fill source` (its own eyelids), no grooms, `--eye-color auto`; the dialog's default | bake |
| eyelashes | `--lashes SHORT_THIN` (a new character's default; the Creator's own is NONE) — the rig locks it; `--lashes-color auto` (as the hair, darker - Epic's default is fair and cannot be seen) | look; style + finish |
| underwear top off | `--underwear off` | style + finish |
| makeup, teeth, freckles, iris details | `--style-json <file>` (parts `eyes`, `makeup`, `head_model`, `skin`) | look (what the rig locks) + style |
| body | `--height 182`, `--body "Masculine/Feminine=0.85,Fat=0.4,Waist=72"` (sliders 0..1: 0 = masculine) | body |
| all of it from a file | `--config options.json` (`Scripts/mh_from_mesh/configs/example_options.json`) | |

Applying a changed option to a FINISHED character: grooms / colours / eyes / underwear → `--from style` (7.5 min);
anything that changes a texture (`--normal`, `--painted-brows`, a brow groom added or removed, `--texture-size`) →
`--rebake` (8.8 min, a new texture version); `--skin epic`, `--normal off` → `--from bind`; `--skin baked` (back
from epic) → `--from composite`; `--height` / `--body` / `--lashes` → `--from body` / `--from look` (the rig and
everything after it). The run names the flag when it is missing. A body is tried as a what-if first and committed
only when the head keeps its shape; it refuses while the character is open in the Creator (`mhfm.py creator --close`).

Pick groom names from `mhfm.py grooms --json`, never from memory. Never create, retarget or rebuild a groom binding
from Python (it killed the editor); the tool only selects Epic's shipped wardrobe items and lets the build bind them.

## The 22 stages and their gates

| Stage | Where | Gate (what fails it) |
|---|---|---|
| `intake` | offline | file type; Blender, template, DNA reader present; ≥ 6 GB disk; the name is free |
| `align` | Blender | trimmed RMS ≤ 6 mm (reference 1.43), nose gap ≤ 25 mm, ≥ 50 % of the template covered, a texture exists |
| `import` | editor | the conform reads as many triangles as the source has; the mesh is where the alignment put it |
| `create` | editor | the character asset is saved (never replaces one) |
| `conform` | editor | ≥ 12 of 16 face contours tracked on the portrait; the solve returns true; the Save Pose DNA is on disk |
| `head` | offline | the DNA's head is the MetaHuman topology: 24,049 vertices, 24,002 quads |
| `fit` | Blender | median distance to the source ≤ 0.5 mm in forehead, eyes-nose, mouth-cheeks, back (reference 0.04–0.16) |
| `body` | editor | optional: `--height` / `--body`; tried as a what-if first - the head keeps its SHAPE (≤ 1.2 mm mean landmark change once its growth with the body is taken out) or nothing is saved; then the constraints read back active |
| `look` | editor | optional: `--lashes` / `--look-from` and the settings of `--style-json` the rig locks; must run before the rig |
| `autorig` | editor, Epic cloud | the call takes ≥ 10 s and the asset is tagged rigged |
| `bake` | Blender | ≥ 60 % of the head sheet covered (reference 89.6 %); linear colour ratio bake / source within 0.97–1.03 |
| `tone` | editor + offline | two sweeps of Epic's face sheet, the tone with the smallest step across the neck seam (the composite gate's own two bands) |
| `sources` | editor, Epic cloud | high-res sources present, `can_build`; Epic's sheet read back not blank |
| `composite` | offline | no texel unfilled by both sides; the neck step is measurable and ≤ 16 / 255 (reference 8.0). The bake ends at the source's lowest point but never below 1.44 m (a bust's shoulders stay out; `--neck-cut-z`) |
| `bind` | editor | BASECOLOR and (with `--normal`) NORMAL overrides in one commit, or unbound (`--skin epic`, `--normal off`); texture settings read back (normal: `TC_Normalmap`, linear, not virtual, green not flipped), skin tone unchanged, paths inside the saved asset; retryable for the same pixels |
| `style` | editor | optional: wardrobe picks read back after the save and found in the saved asset; eyes / makeup / teeth / skin details applied; texture overrides and sources untouched |
| `build` | editor (fresh) | Blueprint and face mesh rewritten on disk; nothing dirty left under the character |
| `finish` | editor | optional: groom colours on the built groom materials (set only when the Creator's parameters did not arrive), the underwear switch on the built skin materials |
| `gate` | editor + Blender | every `MI_Face_Skin_LOD*` samples our texture(s), and none of ours when unbound; a groom the Blueprint REACHES for every pick; built head within 0.5 mm of the conformed one (1.5 mm in shape, scale taken out, after a body change) |
| `level` | editor | the review level is made, or reopened and its actor replaced; only that map is saved |
| `stills` | editor | three views over an exposure sweep, exposure chosen by statistics |
| `report` | offline | contact sheet, `summary.json`, the character registered in `Scripts/mh_from_mesh/characters.json` |

Exit codes: `0` done · `2` a stage's own check failed — a gate, or an editor job that reported not ok (the message
names the stage, the measurement and the limit) · `3` a fresh editor is needed and the run may not take one
(`--restart ask`, or a guard refused) · `1` infrastructure: no editor, Play-In-Editor running, a job that never came
back, Blender crashed · `130` interrupted. After any stop: `status`, fix the cause, run the same command again.

Resume rules worth knowing: a forced run (`--from`, `--only`, `--force`, `--rebake`) marks its stages `redo` in the
manifest before it starts, so if it stops, the **plain** command resumes it — do not repeat `--rebake` (it would not
mint a second version, but it is not needed). An option changed on a later run is refused unless the stage that
consumes it is redone (`--from <stage>`; the message says which). Under `--restart ask` the run stops once; restart
the editor, run again, and it recognises the new editor process.

## How an autonomous run goes

(An operator's run from the menu carries `--progress`: a floating window with the per cent until the run has ended, then
MetaHuman Creator on the character and a Done notification. An agent's run does not need it - and must not start
one while the operator uses the machine for something else unless asked.)

1. `doctor`. Editor running with the bridge armed, no foreign jobs, ≥ 12 GB free memory.
2. `run --name … --head …`. Do not babysit it stage by stage; it writes every result to the manifest.
3. If it stops, read `status` and `Saved/MHFromMesh/<Name>/<stage>/` (result JSON, `_blender.log`, `_py.log`).
   Decide from the gate's own numbers — do not loosen a gate to get past it.
4. When it finishes, LOOK at `AssetReviews/<Name>_<date>/face_source_vs_built.png` (the source beside the built
   character under one white light - THE likeness picture), `eyes_source_vs_built.png` (source / studio light / level
   light), `level_head_head34_body.png`, `face_texture.png` and (with `--normal`) `face_normal.png` before reporting:
   seams at the neck, a pale mask or grey ovals round the eyes, an iris of another colour, no eyelashes, a tone step
   between head and chest, a hard line or a saw-tooth in the shading, two pairs of brows, a hair colour that is not
   the character's. Judge likeness on the lit sheets, never on a base-colour capture (no strands in it, and an iris
   as it never looks).
5. Report: the character path, the fit numbers (conformed and built), the tone, the neck step, the options applied
   and what they arrived as (groom colours in the built materials, body measurements, the head's scale), what is NOT
   there (clothes unless `--outfit`, animation; the body is parametric, not an existing character's), and where the
   review images are.

## Rules that are not negotiable

- **Never** point the tool at an existing character's folder, and never write under `/Game/Rotrud/` (the cinematic
  character) or the second agent's roots; the runner refuses a job that names them.
- **The startup level is `L_RotrudXR2_Creator` (since 2026-11-01) and its dirt is NOT benign**: unsaved changes there
  stop the run (only an untitled map and the tool's own review levels may go). `L_Rotrud_Medieval_Groom`, the old
  benign startup level, is deleted. A twin shown with `mhfm.py twin` is transient.
- One editor, one run (`Saved/MHFromMesh/_run.lock`). The run restarts the editor before the build (and before the
  rig when under 12 GB of memory are free) only when no other strand has a job in the queue, the editor's state can
  be read, and nothing outside the character is unsaved — wardrobe items (`WI_*`) that were clean when the run first
  met this editor excepted; otherwise it stops with exit 3. Unsaved changes of an untitled map cannot be told
  from benign dirt and ARE dropped when the run switches to a blank map, as is the dirt of the tool's
  own review levels - by exact name only (`mhfm_editor.own_levels`: the registry's `review_level`s and the run's
  `L_<Name>`), never by folder: every project level shares `/Game/Aachen/Maps` since 2026-11-01. Never start a run over
  someone's unsaved level. A new `--name` whose `L_<Name>` is a project level the tool did not make is refused.
- Conform, AutoRig and build are separate editor jobs — chained in one job the build returns in 0 s with nothing built.
- The skin tone is committed in the `sources` stage and never changed afterwards (a change discards the sources).
- A re-bake is a NEW texture asset (`--rebake` → `_vB`): an existing texture asset is not re-imported.
- Delete a test character (`mhfm.py delete`) or the leftovers of earlier builds (`mhfm.py clean`) only inside the
  running editor, with the referencer check they do, and with the operator's go: both are dry without `--yes`.
- What the Creator must show goes on the CHARACTER (texture overrides, wardrobe, groom colour parameters, settings,
  body); a patch of the built folder is invisible to the Creator and dies on the next build - stage `finish` is the
  only place that patches built assets, and it re-runs after every build.

## Measured traps (each cost time on 2026-10-03)

1. **Modals freeze automation.** The Creator's `Save Pose` and (below 10 GiB) `Create Full Rig` open modal dialogs;
   a modal opened by automation blocks MCP and the bridge. The tool calls the functions behind the buttons
   (`export_posed_dna`, `request_auto_rigging`).
2. **`Generate Skeletal Mesh` is a Content Browser menu action only** — unreachable from Python and from the Slate
   inspector. The tool does not need it: the posed DNA is read directly (`dna/read_posed_head.py`), and that head
   equals the FBX of the generated mesh to 0.00026 mm. `--head-fbx` feeds a hand-made FBX in instead.
3. **The portrait exposure moves.** The same capture recipe needed bias −9.7 in the afternoon and gave a black
   frame from −7.7 to −11.7 three hours later (it tracked at −3.7 and best at −0.7). `job_portrait.py` sweeps the
   whole range and chooses by curve count and brightness.
4. **A new character downloads 2K texture sources** unless told otherwise; the tool asks for 4K albedo, 8K normal
   and cavity.
5. **`TextureExporterPNG` on a character's synthesized texture kills the editor.** Read it through the GPU
   (`job_blit_textures.py`), and wait until the full size is resident or the result is plain white.
6. **Specular IOR Level 1.0** on the imported source material darkens a Diffuse bake by 7.6 %; the bake uses a
   material copy with the layer off and gates on the measured ratio.
7. **A head-only solve gives the character its own body** (167.8 cm on the reference, 18.3 cm shorter than the
   cinematic Rotrud). `--height` / `--body` set it parametrically; to keep an EXISTING body use the combined route
   (docs/rotrud/30), not this tool. **The head grows with the body**: 176 cm scaled the reference head by 1.025,
   195 cm by 1.075 - its shape stays (0.3 mm), so the gates compare shapes with the scale taken out.
8. **`build_meta_human` and `new_level_from_template` raise `SystemError … returned NULL` after succeeding.**
   Gates read the artefact (file times, the world path), never the call.
9. **A scene capture does not drive a MetaHuman's LOD**: stills force LOD 0 first, or the head is the lowest LOD.
10. **The editor boots into `L_RotrudXR2_Creator`** (until 2026-11-01 `L_Rotrud_Medieval_Groom`, which froze the game
    thread after a MetaHuman build); every
    heavy stage runs on an untitled blank map, and the build on a freshly started editor.
11. **A deferred job must drop every reference into the world when it ends** (`builtins` state holding a World, a
    render target or a capture component kills the editor at the next map switch); `job_portrait.py` does.
12. **A bust is not a head**: its shoulders and collar would be baked into the chest of the face sheet; the neck cut
    is clamped to 1.44 m and the neck step must be measurable.

13. **A normal bake holds every difference between the two shapes**, not only skin detail: 60–90° tilts along the
    lid margins and the mouth line, and a generated head's 0.2 mm centre ridge as a hard line across the forehead.
    The composite weights by tilt (none below z 0.60), and `--normal source` uses only what the normal MAP adds.
14. **A linear texture read through an sRGB render target is gamma-encoded** (0.5 → 0.735); `job_blit_textures.py`
    picks the target by the texture's own flag. A normal map's blue is not data (BC5): rebuild Z from X and Y.
15. **Wrong texture settings are not an error anywhere** (a `TC_Default` sheet in "Normal" just renders wrong, a
    virtual texture is silently unused): the gate is the texture's read-back and the built materials' parameter.
16. **Wardrobe calls return nothing and dirty nothing**: force the save, read the selection back after it. Groom
    colour parameters exist only after `assemble_for_preview`; without it a job "sets" an empty list and reports ok.
17. **A body constraint read from the array is a copy** - write it back by index. An active constraint reads back
    its target, not what the body reached.
18. **A rebuild keeps the previous hair's assets** in `…/Grooms` (15 packages, 71 MB per change): the gate follows
    the Blueprint's dependencies; `mhfm.py clean` removes the leftovers.
19. **"The same look as the model" is the default expectation**: `--source-look`. Putting Creator grooms over hair the
    texture paints, or taking its painted brows out, is a choice the operator makes, not a default.
20. **The eyes are not in the face texture.** Epic's eye material takes picker coordinates, a saturation and tints.
    Never pick an eye preset by eye (`greengrey` is blue-grey), and never match an eye in base colour: lit, a dark
    iris is far more saturated (ΔE 3 in base colour was ΔE 10 and amber under light). `--eye-color auto` matches
    under a studio light in `finish`; read a lit eye only at pupils found in base colour.
21. **The bake's rays end on the source's eyeball all round the eye.** Which texels did is in the bake's hit map,
    not in where a texel lies; `--lid-fill source` keeps the source's lids by it. Check a sheet on the head with
    `probes/probe_sheet_on_head.py` (20 s) before a build (8 min).
22. **Eyelashes: the Creator's default type is NONE and its default colour is fair** (Melanin 0.3 on the cards,
    Lightness 0.5 on the groom): 75 µm strands that cannot be seen. New characters get `SHORT_THIN`,
    `--lashes-color auto` darkens them. Hair strands write no base colour - an unlit capture has no lashes.
23. **macOS `pgrep` leaves out its own ancestors**: a run started from the Tools menu is the editor's child and the
    relaunch did not find the editor (two editors, `Editor PID changed`). One editor: `mhfm.py doctor` says so.

## When something else is asked

- *"Do it by hand / show me the steps"* → [docs/metahuman/25](../../../docs/metahuman/25-mesh-to-metahuman-manual-recipe.md).
- *"Keep the character's body / replace the cinematic Rotrud's face"* → not this tool; the combined conform on a copy
  of that character ([docs/rotrud/30](../../../docs/rotrud/30-rotrud-likeness-metahuman.md)).
- *"From photos, no mesh yet"* → generate the head first ([docs/rotrud/31](../../../docs/rotrud/31-photohead-from-photos.md)), then this tool.
- *"The texture changed"* → `mhfm.py run --name <Name> --rebake`.
- *"Give it hair / a beard / other eyes"* → `mhfm.py grooms`, then `mhfm.py run --name <Name> --hair … --from style`.
- *"Use its normal map too"* → `mhfm.py run --name <Name> --normal source --rebake`.
- *"Make it taller / a woman's body"* → `mhfm.py body --name <Name> --try "…"` to look, then `--height … --body … --from body`.
- *"I want to edit the skin in the Creator"* → `--skin epic --from bind` (Epic's skin; the likeness stays in the
  shape); back: `--skin baked --from composite`.
- *"Dozens of heads"* → `mhfm.py batch --dir <folder> --config options.json`.
- *"Show it beside X in the open level"* → `mhfm.py twin --name <Name> --beside <label prefix>`.
