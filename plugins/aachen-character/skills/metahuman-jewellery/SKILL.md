---
name: metahuman-jewellery
description: "Make a piece of jewellery (an earring, a ring) for a MetaHuman in UE 5.8 as a wardrobe item of the MetaHuman Creator - built or fitted in Blender on the character's own lobes or finger, a skeletal mesh on a skeleton of its own with LODs and a 4K PBR set, an earring with Chaos rigid-body physics (a post-process AnimBP) that survives an Assemble, worn and taken off in the Creator's SkeletalMesh slot several at once - through Scripts/mh_jewellery/mhj.py. Use when asked for an earring, a ring, a necklace-like hanging piece or other jewellery on a MetaHuman, for jewellery physics, to put a delivered ring model on a finger, to retopologise or bake such a piece, to put jewellery on a character asset or on a scene's fork of a built Blueprint, or for its device (Aura) copy. · v2026-12-11 11:20"
---

# MetaHuman Jewellery: earrings and rings as wardrobe items, with rigid-body physics

Runbook, source evidence and pitfalls: [docs/metahuman/29](../../../docs/metahuman/29-metahuman-jewellery-tool.md).
Pieces and their wearer: `Scripts/mh_jewellery/pieces.json`.

```bash
PY=/opt/homebrew/bin/python3.13
$PY Scripts/mh_jewellery/mhj.py status
$PY Scripts/mh_jewellery/mhj.py wearer <Character>                 # her built body (and --face) as FBX for Blender
$PY Scripts/mh_jewellery/mhj.py run <Piece> [--from <stage>] [--to <stage>] [--only <stage>]
$PY Scripts/mh_jewellery/mhj.py run <Ring> --wearer <Character>    # the same ring on another character's finger: <Ring>_<Character>
$PY Scripts/mh_jewellery/mhj.py proof [pieces] [--blueprint <BP> --on-blueprint | --scene]   # a -game process, ~1 minute
$PY Scripts/mh_jewellery/probes/device_swing_local.py --scene-set <proof set> --frame <take frame>   # on the Aura
```

Stages - an earring: `build bake mesh physics look animbp item device`; a ring: `build masks textures mesh look item
device`; a rigid piece (kind `rigid`: brooch, pin, crown, clasp) the ring's stages, its build putting the delivered
model on one bone at `offset_cm` / `rotate_deg` / `size_cm` and pushing it clear of the skin (doc 29 s4b). Blender stages run headless on `Blender/mh_jewellery/<project>.blend`; the same scripts run in an open
Blender through the Blender MCP (`exec(compile(open(p).read(), p, "exec"), {"MHJ": {...}})`). Engine stages are jobs in
the shared editor under its lock (`run_job.sh`).

## The four facts the design stands on (read in the 5.8 source, doc 29 §1)

1. **Slot `SkeletalMesh`**: the one visible wardrobe slot that takes several items at once - earrings, each ring and
   the gown together, each taken off by itself.
2. **Physics = a post-process AnimBP on the piece's mesh** (Copy Pose From Mesh → Local To Component → Rigid Body →
   Component To Local). The pipeline and Epic's template Blueprint keep such a mesh off the leader pose, so the
   swing survives an Assemble. A cloth asset would be baked rigid. A piece that does not hang (a ring) has no AnimBP
   and follows by leader pose.
3. **Its own skeleton**, with the body's chain from `root` down to the bone it hangs on (names must match: copy pose
   and leader pose go by name; the Creator's check wants more than four body bones under their own parents) plus its
   own bones. Every bone carries vertices or is an ancestor of one that does (Assemble drops the others).
4. **Fitted to one character**: built on her lobes / finger from her BUILT face / body FBX. Another head, another
   build - for a ring one command (`--wearer`: the character's body exported, its own Blender project, a piece
   `<Ring>_<Character>`). A ring's fit is CLEAR (2026-11-03): its own inner surface against every skin vertex of the
   finger where the ring is, per angle bin, 0.3 mm off the skin; a stone's underside that dips into the hole is pushed
   out from the inside (at most 80 % of the wall). Never the old 85th-percentile rule: it sank rings 0.3 - 1 mm.

## What to keep in mind

- **Triangles**: the drawn mesh is small and the detail is baked. The earring builds `high` (bake source) and
  `lod0..3` from the same numbers on one atlas - 3,712 triangles the pair at LOD 0. A delivered ring stays at its
  delivered count; never subdivide it.
- **Blender "selected to active" has two units**: cage extrusion in the low object's own space (centimetres under the
  FBX's 0.01 empty), ray distance in world metres.
- **A generated model's base colour is a photo**: take the painted light out (`prep_ring_textures.py`); find a stone on
  the MESH (face attribute, baked mask), not by colour. A ring with several stones: `gems` in `pieces.json` (`hue` for
  blue / green stones, `discs` for one of gold's own hue), each filled to its convex hull.
- **Which hand**: `build.side` `r` or `l` (the left frame is the right one mirrored). Rotrud 2 wears three a hand, in
  the reference's order: right index / middle / ring = Ruby / Sapphire / Band, left = ThreeStone / Filigree / Signet.
- **Joints are written whole**: the engine's `PhysicsAssetToolset.AddConstraint` leaves both frames at their own
  bone's origin; `FConstraintInstance` and the AnimGraph node structs are written as JSON through
  `unreal.ToolsetLibrary`.
- **An Assemble is not this tool's**: `jobs/ue_wear.py` puts items on the character asset and saves it; the session
  that owns the character assembles, once. A scene's fork of a built Blueprint gets the pieces by
  `jobs/ue_wire_fork.py` (`status | apply | remove`).
- **The editor is shared**: one job at a time under `Saved/AndroidXR/.lock_*`; no level switch, no Play; proofs run in
  a separate `-game` process on an engine map, and not while another session captures or cooks.
- **Physics on the device is proven by pictures, with the right switches** (2026-10-12): `proof --scene` reads the
  placed actor in her own level and gives the bead's place per take frame; `probes/device_swing_local.py` puts the eye
  there on the Aura - stills with `p.RigidBodyNode.EnableSimulation` 1 / 0 / 1 (NOT `p.RigidBodyNode`: a running node
  ignores it) and a release with `p.RigidBodyNode.GravityScale -1` → `1` (switching the simulation on is a snap, not a
  swing). Cost: the device session's blind fps tool, on / off / on - about 0.1 ms of a worker thread, 72 fps held.
  Ask the device session before any adb use; close the app at the end.
- **Close Blender when the Blender work is done** (operator, 2026-10-11).
