---
name: metahuman-outfit
description: "Bring a finished garment from its Blender hand-off into UE 5.8 as real, simulating clothing - Chaos Cloth Asset (CA_) -> Chaos Outfit Asset (OA_) -> MetaHuman Wardrobe Item (WI_) - with its own simulation mesh, pin map without painting, collider, resize to other MetaHuman bodies, a dressed lab level, a Play proof under the Aura Preview and the cloth's cost on the Mac twin. Use for any MetaHuman clothing, costume or cloth-physics work in Unreal; the Blender side of a garment is the metahuman-garment skill. · v2026-12-11 11:28"
---

# MetaHuman Outfit: a garment's hand-off → Chaos Cloth, resizable outfit, wardrobe item, proof, cost

**The route is decided** (operator, 2026-10-05): `Chaos Cloth Asset (CA_)` → `Chaos Outfit Asset (OA_)` →
`MetaHuman Wardrobe Item (WI_)`. Do not propose the skeletal-mesh "Clothing Data" route or a plain skinned mesh in the
wardrobe. Runbook and resume point: [docs/metahuman/28](../../../docs/metahuman/28-metahuman-outfit-tool.md); flags,
presets, probes, pitfalls: `Scripts/mh_outfit/README.md`.

```bash
PY=/opt/homebrew/bin/python3.13                      # numpy and Pillow import there; python3 has neither
$PY Scripts/mh_outfit/mho.py doctor
$PY Scripts/mh_outfit/mho.py status <Name>
$PY Scripts/mh_outfit/mho.py run <Name> --to fit                                   # the asset stages, no level touched
$PY Scripts/mh_outfit/mho.py run <Name> --from dress --to lab --go dress --go lab --go-words "<date> <the operator's words>"
$PY Scripts/mh_outfit/probes/hold_local.py enter <Name> "<date> <words with: preview>"   # a proof is VOID in plain Play
$PY Scripts/mh_outfit/mho.py run <Name> --only proof --go proof --go-words "..." --end-play
$PY Scripts/mh_outfit/probes/hold_local.py exit <Name> "<date> <words with: preview>"
$PY Scripts/mh_outfit/mho.py run <Name> --only measure --go measure --go-words "..."    # a -game capture beside the editor
$PY Scripts/mh_outfit/mho.py run <Name> --final --go-words "<date> <the operator's words>"   # when the mesh is final
```

18 gated stages: `source intake textures materials mesh simmesh collider cloth outfit bodymask item register fit dress
lab proof preview measure`. A stage is done when its gate read the artefact off disk; a rehearsal is labelled a rehearsal and the
final run replaces it. A garment is registered in `Scripts/mh_outfit/outfits.json`; its Blender project is MIRRORED
(clones) to `Blender/mh_outfit/<Project>/` and the `.blend` is never opened by this tool.

## Three engine facts the design stands on

1. **Creator's Assemble and every `build_meta_human` bake an outfit to a skinned mesh, no simulation.** What simulates on
   a character - and on the Aura - is a `ChaosClothComponent` under `Body` that stage `dress` adds to a COPY of the
   character's Blueprint. The wardrobe route gives fit and reuse.
2. **Resizing runs in the editor only** and replaces authored skin weights with a transfer from the target body; on the
   body the garment was fitted on, the cloth asset itself is worn.
3. **Aura budget**: 13.89 ms per frame at 72 Hz. The cost is measured on the Mac ES3.1 twin (cloth on against off) and
   stated as a device ESTIMATE through one measured pair (×4.31 at 1.9 GHz, ×3.16 at Boost, ± 30 %). No device run
   until the operator asks. The operator wants the highest quality that holds 72 fps, not the cheapest that works.

## What makes a tailored garment simulate like it was tailored (measured 2026-10-06, the crimson gown)

- **Bending stiffness** (preset `nodes`): the cloth template's fabric values are a soft cloth - a tailored skirt
  collapses and its inner layers show through. Bending 10 / buckling 2.5 kept the bell and the pleats.
- **Sew what is tailored closed** (`remesh.close_openings_cm`): a panel's own two borders a few centimetres apart part in
  Play and turn over.
- **The cloth's own floor**: environment collision takes WorldStatic simple shapes only, and a scaled convex floor
  stands 2 cm × its scale too high. The lab places a hidden box 2 cm under the floor line. Check a real scene's floor
  with `probes/ue_probe_floor.py`.
- **Iterations, not substeps**, when more quality is wanted - and judge by stills IN PLAY (`probes/sweep_local.py
  --stills`), not by the editor viewport, and not by one number: "longest edge" reads the mesh before it reads the cloth.
- The solver that held the gate: 1 substep × 1 iteration, no self-collision (self-collision is a 179 ms cliff on the
  device), about 1,900 particles at 4 cm.
- **The body under the garment is removed, not fought** (stage `bodymask`): a hidden-face map baked from what the
  garment covers, on the wardrobe item for every assembled character and stripped off a COPY of the lab wearer's body.
- **Whose skin** (`sim.skin_weights: held_by_body`): a MetaHuman body is skinned on its corrective bones, a tailored
  garment on the base bones, and where the cloth is HELD the render mesh goes by skinning alone - the body comes through
  (the gown's shoulder). The held particles of the simulation mesh take the body's skin, the free ones keep the
  tailor's, and the render mesh takes the simulation mesh's. Not the body's skin straight onto a render mesh in layers:
  the lining comes through whenever the cloth does not simulate. Judge BOTH pictures: in Play and not simulating
  (stage `preview`).
- Tight parts with no capsule under them are held (`rules.free_gain`), and toes need the `ball_l` / `ball_r` capsules
  (a MetaHuman's feet are boxes; the collider is capsules only).
- **A skirt's volume is held by an anim drive, not by the legs** (`sim.add_nodes` `MHO_AnimDrive`, stiffness 0.25): at
  1 × 1 a cone of cloth hangs limp and only LOOKS full while it lies on the leg capsules - the proof's "off the skinned
  shape" read 5.2 cm - and in the Dataflow editor's Simulation viewport, which has no body and no capsules, it collapsed
  with the lining through it (the operator saw it there). 0.25 leaves 1.7 cm; a backstop held the shape too but threw the
  pleated hem's edges in a turn.
- **No slivers in the simulation mesh** (`remesh.min_altitude_factor`): a render vertex beside a sliver is tied to it on
  a lever and flies out as a shard (`probes/ue_probe_binding_levers.py`). The pass welds two vertices at one place where
  that sews a seam's end, and a sliver that stays STOPS stage simmesh (2026-10-10). A kept simulation mesh (same file,
  same recipe) skips the pass and its gate: raise `RECIPE` in `jobs/ue_simmesh.py` whenever the pass changes.
- **A render vertex can ride a lever with no sliver near it** (2026-10-10: a gold bar from the right cuff across the
  picture on every body but the fit source, while every share of stage fit passed). The engine binds a render vertex to
  its nearest simulation triangle MOVED ALONG ITS VERTEX NORMALS (`ClothingMeshUtils::GetPointBaryAndDistWithNormals`);
  on a coarse held tube the normals converge, the moved triangle collapses 2-3 cm in, and a vertex about that far from
  several near-tied triangles takes the collapsing root (barycentric -99 / 13 / 88). Stage simmesh finds such vertices
  and moves that triangle's particle by millimetres (`remesh.lever_cm_max`, `mho_weights.binding_levers` /
  `relieve_levers`); stage fit stops on a THROWN render vertex (`render.thrown`: a move more than 10 cm off the move of
  the garment within 6 cm) and judges the FREE particles only - a held particle inside the body is a note. On a dressed
  actor: `probes/ue_probe_render_outliers.py`.
- **A drawn part with no simulation triangle under it is crumpled by the resize** (2026-10-11, the gown's collar: a
  ragged rim under her chin on both renderers, in Play and in the Creator - with NO vertex inside the skin and every
  share of stage fit passing). The cloth graph binds each drawn vertex to its nearest simulation triangle; a part that
  lies off the cloth panels (a collar inside the neckline) hangs on the panel's border triangles from OUTSIDE them
  (439 of 538 vertices, up to 4.9 cm off), exact on the fit source, and on another body each vertex goes along its own
  triangle's plane (25 edges over 1.3 times their length, 35 new folds). Name the slot in the sim preset's `carriers`
  ({slots, edge_cm, min_island_cm2}): its islands become HELD panels of their own, remeshed apart from the cloth and
  not sewn - the cloth's particles stay as they were. Follow a part stage by stage with `probes/collar_follow_local.py`
  (`handoff`, `binding`, `rest`, `play`): a ragged part is not always skin coming through. A carrier is held: in a
  pose it goes with the body's skin under it.
- **Read the hand-off before blaming the tool or the engine**: Blender headless on the FBX, five seconds, no editor
  (`import_scene.fbx`; per material the bounds, faces with a long edge, loose vertices). The gown's `CentrePanel` holds
  two vertices 19 cm inside the body in every LOD, since the hand-off of 2026-10-05 - hidden by the gown's own front,
  taken for a resize defect for two hours. A mesh matter goes back to the gown side with the sha.
- **A skirt that has to walk and sit follows the legs** (`sim.skin_follow_legs` 0.6, each leg's share laid across the
  skirt's width by `skin_follow_ramp` 1.0): the tailor's pelvis skin turned it as one stiff cone in a sit-down (hem 33 cm
  under the floor). Even so a stride reads 2.0-2.2 on the stretch number that reads 1.11 standing: a converged solver
  reads 1.10 without collision and 1.74 with leg capsules, and the following skin alone 1.77 (the lever of a loose
  skirt on a rotating bone). No leash, drive, friction, substep or iteration count the Aura can pay moves it (doc 28,
  the tables). Say that number; do not call a walk passed on stills. The cure is a skirt skin in the mesh.
- **Capsules only where the cloth needs them**: under a body the mask hides, pelvis and thighs (3 capsules) read less
  stretch than the whole leg (9) in walk, run and sit, at the same cost.
- **Hands and forearms are capsules of the collider** (operator 2026-10-10: the hands went into the skirt in the mocap
  takes): `lowerarm_l/_r` and `hand_l/_r` in `collider_bones`. A MetaHuman's hand is one BOX in its physics asset -
  `collider_box_bones` turns it into capsules along the hand. A fitted outfit kept for a character references
  `PHYS_Outfit_<Name>` directly: a collider change reaches the dressed character without a cloth build
  (`run_live_env.py jobs/ue_collider.py`, or stage collider). **Fit the collider to the wearer**: capsules copied from
  another body's physics asset are that body's limbs (her forearm 3.7 cm under a 5.1 cm capsule). Measure with
  `probes/ue_probe_collider_fit.py` and write the wearer's own numbers into the registry's `wearer.collider` (`radius` per
  bone, `capsules` per bone in the bone's own space): a hand is two capsules on the palm, two on the fingers
  (`middle_01`), one on the thumb. Eight more capsules cost nothing measurable on the Mac.
- **A kept fit draws a SKINNED gown unless the cloth graph carries the render binding** (found 2026-10-10): the outfit's
  resize graph marks every render vertex fully skinned when the cloth collection has no proxy-deformer data - the solve is
  paid for and nothing of it is seen (no dent under a hand, no swing). The cloth graph must hold, per branch, two
  ProceduralSelection nodes -> `ProxyDeformerNode_v3` with ONE wired filter set, and a `SkinningBlend` node behind the
  max-distance node (`jobs/ue_cloth.py` `set_cords`). Never more than one filter set on a node (the editor dies), never
  data on some patterns only (the resize leaves the others where they were). Today only a preset with a `cords` block
  builds it.
- **A hanging cord, tassel or ribbon end is a strip of its own** (sim preset `cords`, `mho_cords.py`): its own slot,
  LAST in the slot order, its own simulation strip and branch of the cloth graph; held under the knot, no anim drive.
  It collides with the cloth for real through `cords.collide`: point-face self-collision with every face disabled but
  the cords' and the cloth within reach, layers so a cord stays on the front - 0.18 ms on the Mac for 383 particles.
  Whole-garment self-collision stays out (182 ms on the Aura).
- **Judge a fitted character in her own scene**: `probes/ue_probe_scene_cloth.py` (Play under the Aura Preview, particles
  + arm bones + stills, `CSV=1` for a profile), `probes/scene_cloth_local.py --map` (cloth inside the arm capsules, how
  the cords lie and swing), `probes/csv_cloth_local.py` (the physics column). Once the gown really simulates on her, a
  free sleeve rim crosses its own trim band at a bent elbow: hold both sleeves (`free_gain.upperarm` 0).
- **A lining that is a second layer is not drawn on the cloth** (`sim.render_drop_slots`): tied to the same simulation
  surface it crosses the cloth at every sharp fold - white patches in each walk, run and sit-down.
- **A floor-length gown hides the feet** (registry `hides: ["feet"]`, stage `bodymask`): the operator's decision of
  2026-10-06, after a drawn foot with a guard capsule round it still came out under the hem in a stride (the skirt is
  6 cm short of the floor ahead of a leading foot). Feet that must be DRAWN and covered need a longer hem in the mesh.
- **"The hands go inside the dress"** (2026-10-10): a body solve of a person in ordinary clothes rests the hands on the
  thighs; hand and hip capsules of the body's own size then touch, a skirt particle has no place between them and the
  cloth ends up OVER the hand. Measure the side, not "particles inside capsules" (`probes/hand_side_local.py`,
  `hand_side_series_local.py`). **Collider side first** (operator's rule): hidden hip cores (the body is masked, the
  anim drive holds the skirt) and ONE-SIDED hand / forearm capsules moved to the back of the hand (registry
  `wearer.collider`, stage `collider` alone) took 28-90 % to 0-4 %. Where a hand still splits the cloth, compare per
  height the retreat the cloth needs (arm depth inside the tailored shape + collision thickness) with the LEASH there:
  just under the waist it was 1-2 cm short (`rules.pin_cm` 1, `fade_cm` 16 closed the clasp). A shoulder turn baked into a COPY of the take
  (`probes/arm_room_local.py` -> `Scripts/rotrud_perf/arm_room_bake.py` -> `arm_room_wire.py`) cures both, but it
  changes the performance: propose it with its numbers, apply it only on the operator's word.
- **Where a cloth stretches**: `MHO_PROOF_TRACE=<file>` on a proof run writes every particle of the motion samples; look at
  the edges by height and side before turning a knob. Motion proofs are trials (`--trial --preset proof=walk|run|sit`),
  stills inside the stride come from `probes/motion_stills_local.py`.
- **Look where the operator looks**: a cloth asset opens in the Dataflow editor; judge its Simulation viewport too
  (bring the editor to the front - the viewport pauses unfocused - and only while the operator is idle).

## Another MetaHuman wears it (first done 2026-10-06, RotrudHeadWithoutLight, 160 cm)

In the Creator: `mhfm.py run --name <Character> --only style --outfit /Game/Aachen/Shared/Outfits/WI_Outfit_<Name>` - the preview
wears a fitted Chaos Outfit on a cloth component; Assemble bakes it (`MetaHumanOutfitEditorPipeline.cpp:141-151`, read in 5.8.3).
Simulating, on her own body: export her combined body (`probes/ue_wearer_body.py`), make her the registry's `wearer`
(`blueprint` = her BUILT Blueprint, `body`, `body_mesh`, `takes_off` = the baked gown's component, `lab` = her tag; keep
`source_body_mesh` on the body the gown was made on), then `mho.py run <Name> --from bodymask --to lab --keep ...`, proof,
preview, measure. Numbers of the first: fitted gown 0 of 3,947 render vertices inside her body, proof stretch 1.28 (hem on
the floor; a fitted outfit's rest lengths are the skinned pose), cost 0.953 ms. No animation played in her lab yet.
A character whose Hair is `WI_Hair_RotrudBraids` must not be assembled until the hair session says build-safe.
**Reading a dressed character and the Creator's preview without touching them** (2026-10-10):
`probes/ue_probe_scene_wearer_read.py` (the component's asset, slots, overrides, simulation flags, collider),
`probes/ue_probe_scene_stills.py` (stills in Play from eyes placed against her bones, under the hold; pass `FOV=58.74` -
the pawn's camera reads 90 at spawn), `probes/ue_probe_creator_outfit.py` (`MHO_MODE=slots`: which character's `Outfits`
slot holds the item; `preview`: the fitted outfit on the Creator's preview actor - slots, vertices, thrown vertices,
share inside the body) and `probes/ue_probe_creator_stills.py` (a transient capture in the preview's world, bias 1.5;
open and close with `mhfm.py creator --name <Character> [--close]`, nothing assembled, nothing saved).

## Traps that ended the editor, or a build (2026-10-06)

- **A node moved inside a Dataflow chain must close the chain behind it**: the second build with two added nodes left the
  import nodes feeding nothing ("the regenerate left no simulation particle"), and the broken graph stayed in memory until
  the asset was reloaded (`probes/ue_probe_reload.py`). Every sim preset is built twice by the tests now.
- An outfit (any skinned-type asset) **loaded and rebuilt in one tick**: fatal "FRenderResource was deleted without
  being released first". `mho_dataflow.regenerate` settles first; a new job that rebuilds by another call must too.
- **Never move parts of a mesh far apart** to keep an engine operation off them: Geometry Script's snap on a mesh spread
  over kilometres took 84 GB. Put positions back afterwards instead; run a new engine call under
  `probes/watch_editor.sh <limit GB> <seconds> -- <command>`.
- **A timed run on a loaded machine is not a number**: stage `measure` refuses a run whose pairs differ by more than
  0.15 ms. Look at `top` first; the idle editor alone costs it 0.2-0.3 ms (`taskpolicy -b -p <pid>` for the 90 s, `-B`
  after). No `footprint` polling (`probes/watch_editor.sh`) during a proof.
- The editor is SHARED: message the other session before a level switch, Play or the Aura Preview; restart only with
  `Scripts/keentools/relaunch_editor.sh` (`BACKGROUND=1 SKIP_BUILD=1`) after telling it; after a restart the editor is in
  the cinematic level, which nobody saves.

## Where things are

Assets `/Game/Aachen/Shared/Outfits/` (`OA_`, `WI_`, `Outfit_<Name>/{Meshes,Cloth,Materials,Textures}`), lab
`/Game/Aachen/Scenes/OutfitLab/`, runs `Saved/MHOutfit/<Name>/` (per stage `result.json`, `run.log`,
`tuning_rows.jsonl`), pictures `/Volumes/AachenAPFS/AssetReviews/<Name>_Review_<date>/`. Never write
`/Game/Rotrud/`, `/Game/Aachen/Scenes/RotrudXR/` or the second agent's folders; never save the cinematic level.
