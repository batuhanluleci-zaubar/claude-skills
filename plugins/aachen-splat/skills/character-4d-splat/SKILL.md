---
name: character-4d-splat
description: "Turn the NEXT MetaHuman character into a 4D Gaussian splat for the XREAL Aura, the web and Arcanum the way Rotrud 2 got there (27-29 Nov 2026), at the best measured quality and without re-deriving anything - L3 capture per take in the open editor, the Mac-only base once per character (own trainer - score growth + opacity reset, joint canon over the takes, eye re-weight), per scene the warm 4D stage (P3 / G100) and F40O (mouth + eyes protected) into the cull, keyclip and GSLBS pack, the 300k hero + 50k far sizes, the continuous-LOD prefix order, the baked Codec 1 stream, the impostor atlas, the device variant / cook / sidecars, the web stream and the Arcanum figure - each stage with its command, its time on the Mac mini, its gate and what to do on a failed gate, plus the refuted ideas and the machine rules. Driver - Scripts/rotrud_splat/char4d.py plan <manifest> prints the ordered commands (dry run). Use when asked to make a new character's splat or 4D splat, to run the 4D splat pipeline for another MetaHuman or NPC, for a character's hero / crowd / impostor splats on the Aura, a new character in the web stream or in Arcanum, or in Turkish - \"yeni karakter splat\", \"karakteri splat'e dönüştür\", \"4D splat pipeline\", \"yeni karakterin 4D splatı\". Playbook docs/splat/77, recipe docs/splat/37 s77. · v2026-12-05 17:23"
---

# Character 4D splat: a MetaHuman → hero + crowd 4D splats on the Aura, the web and Arcanum

Backbone: [docs/splat/77](../../../docs/splat/77-new-character-4d-splat-playbook.md) (the route, the device defaults, the
refuted list, the run rules). Trainer commands: [docs/splat/37 s77](../../../docs/splat/37-own-trainer.md) ("RECIPE for a
new character"). Every 4D lesson: [docs/splat/27](../../../docs/splat/27-4d-splat-lessons.md) - read it before the first
capture. Per-stage command table + the manifest: [references/stages.md](references/stages.md). Everything here was copied
from a script's usage / argparse or a recorded run; **"not verified"** marks what was not.

```bash
python3 Scripts/rotrud_splat/char4d.py template > Saved/char4d/<Name>.json   # fill it in (references/stages.md s1)
python3 Scripts/rotrud_splat/char4d.py plan Saved/char4d/<Name>.json         # the ordered commands; runs NOTHING
python3 Scripts/rotrud_splat/char4d.py plan <manifest> --stage S5            # one stage
python3 Scripts/rotrud_splat/char4d.py check <manifest>                       # every script exists, every --flag is in its source
python3 Scripts/rotrud_splat/char4d.py run <manifest> --dry                   # each unit: TODO / DONE / FAILED / BLOCKED (by which placeholder)
python3 Scripts/rotrud_splat/char4d.py run <manifest> [--machine mini] [--from S4 | --stage S5,S6] [--scene <id>] [--farm]
```

`run` (doc 130 W1-09) executes the plan on ONE machine (operator 2026-12-04): `--machine mini` copies the manifest + the two
scripts to `mini:~/char4d/<Name>/` and starts `screen char4d_<name>` there; units = a stage (per scene for S4-S8 / K1-K4);
`<work>/.char4d/<unit>.DONE | .FAILED | .BLOCKED`, `logs/<unit>.{sh,log}`, `status.log`; a rerun resumes at the first unit
not DONE; a `# GATE:` line stops its unit (STUTTER PASS, frags_per_px, file exists; the WG band goes to `<unit>.REVIEW`); a
`<...>` placeholder stops it BLOCKED before it runs (S10 / S12 / R2 are leaves: the run goes on); GPU units write slot
lines into `<editorRoot>/Saved/lead_handoff_<date>.md`. `--farm` adds the PC's oracles to K (W1-10) - never required.
The one-host scheduler (doc 131 O-01): each stage holds `gpu`, `editor` and / or a `cpu` slot (`char4d_run.RES`); host locks
`~/char4d/locks/{gpu,editor}.lock` are shared by every char4d run; a GPU unit waits for the lead's slot (`--gpu-slot
'<slot line>'`, else exit 4), for no foreign trainer (train4d / train.py / clod / keyed4d / flk_train / oracle_win / x11_run)
and no busy screen (`--busy-screens`, default flk_train,c1push,w1kbf), and for >= 25 GB free memory; an editor unit waits for
a free `wt-clod-twin` twin.lock and no running editor / cook; a capture below its disk floor fails `<unit> FAILED disk`;
`REFINE_WORKERS=3` on <= 48 GB; CPU units of one scene overlap the next scene's GPU unit. `run --dry` prints the host state
and the schedule.
Manifest schema 2 adds `tiers` (R / T / K per scene, default T), `kSegments`, `regionMap`, `machines` (references/stages.md
s1); examples `Data/splats/char4d/rotrud2.json` (every tier T = the schema-1 plan, byte for byte) and `einhard_example.json`.
Tests: `python3 Scripts/rotrud_splat/probes/char4d/test_char4d.py`.
**Route defaults (operator 2026-12-04, `char4d.ROUTE_DEFAULTS`; `plan` prints them, manifest `routeDefaults` or `--set
keyed.stillMin=0` turns one off):** K - `split.still_min 5` (doc 131 s8: key boundaries 11.7 -> 8.0 /s; plan stage only, a no-op under split.mode gate = the K
route's refine, where flicker is fought by key quality = B55k oracles), `split.mean_cut
-0.3` on mouth / eyes / hands (doc 130 W1-12: S3 mouth -0.881 -> -0.099), waist ring + 55k oracles = B55k (doc 131 s7:
te_waist +2.47 dB, gold flicker -19 %, te / hold -0.19 / -0.16 = noise); S2a `train.py --l2-w 10` (doc 132: +0.158 /
+0.144 dB te / hold); `train4d.py` keeps `--l2-w` off. Studio's `train-keyed4d` / `train-oracle` recipes default the same.

## 0. Before you start

- **The character is a MetaHuman already**, made by [metahuman-character](../metahuman-character/SKILL.md) (`mhc run <Name>`):
  its level `L_Char_<N>`, the fork `BP_<N>_Scene`, a face AnimBP and at least one take sequence (P4t). Skeleton
  `metahuman_base_skel` (the gown's cloth recorded per frame as virtual bones).
- **Takes to capture** (each one LevelSequence on that level; doc 77 s1, doc 37 s73.3): the **base take** (a talking take,
  Rotrud's MySlate12), a **ROM** take (body ROM inside the show's pose hull + every face pose, `rom_capture_seq.py`), an
  **idle** take, and one more talking take - the joint base is trained over base + 3. Then every **scene** = one more take
  (welcome / advisers / table for Rotrud). Fewer joint takes = the face gap comes back (MD alone: mouth -1.0, eyes -1.4).
- **The ROM also buys train-once**: a joint canon plays ANY animation on her skeleton (head 23.2 / mouth 15.5 dB, below a
  per-take set - speaking close-ups stay per-take; doc 77 s4, doc 71 on `claude/trainonce-anims`). Record cloth in the bones-only pass.
- Pythons: `~/.venvs/own-trainer/bin/python` (trainer, clod, impostors), `<Saved>/RotrudSplat/.venv/bin/python` (capture
  datasets, cull, keyclip, pack), `~/.venvs/b4dcodec/bin/python` (codec, web). `python3` has no numpy.
- Disk: a full take capture peaks at ~9.6 GB raw stills (mask) - the capture's floor is 25 GB free, the AZ queue started a
  capture only at >= 60 GB free and >= 20 % memory free (`az_captures_mini.sh`). Read `kern.memorystatus_level` first.

## 1. The stages (times = Mac mini, measured on Rotrud unless marked)

| # | Stage | Tool | Time | Gate |
|---|---|---|---|---|
| S0 | character json per take | `characters/<name>_<take>.json` (`"base": "rotrud"`) | min | `rsplat.py characters` validates |
| S1 | L3 capture per take (editor) | `rsplat.py plan / capture` | 1.87 s/shot; s17 (543 frames, 4,895 shots) 2.8 h | stutter PASS + pose <= 0.02 cm |
| S2 | datasets + gown clusters + H prep | `dataset.py --light`, `vbones.py`, `lbstrain.py prep`, `make_hprep.sh` | not measured | prep has `owner_regions.bin` |
| S3 | base, once per character (A1-A4) | `az_base_mac.sh`, `warm_base.py`, `train4d --joint`, `eye_weights.py` | ~45 min | base take's own lines (s4) |
| S4 | per scene: warm 4D stage (B1-B2) | `warm_base.py --mean-row` + `az_warm_mac.sh` (P3) | 7 s + 432-506 s | - (gated after S5) |
| S5 | per scene: F40O → cull → keyclip → pack (B3) | `make_pruned_od.sh` | ~180 s | fill <= 58.5 + band (s4) |
| S6 | 50k far / crowd size (`--od-protect mouth,eyes`, doc 80 s1); sizes under 50k are CUT from it, not trained | `make_pruned_od.sh --keep 50000` | 216 s (doc 80) | fill; mouth >= base - 2.5 dB |
| S7 | continuous-LOD prefix order | `clod.py score / elim / tiers`, `gslbs_cluster.py --prefix-score` | ~3 min / 50k, ~12 min / 300k | no pop; dolly lines |
| S8 | device data on the `_clod` sets: Codec 3 palette `.b4dp` + packed set `.gslbz` (Codec 1 `.b4dc` retired by AZ4c) | `pack_baked.py` (+ `--verify`), `b4dp.py`, `gslbs_pack.py pack` | ~5 min / 300k set | verify errors; pack gate >= 50 dB |
| S9 | impostor atlas per animation | `bake_animations.py`, `ue_prep.py --seq-start`, `ue_import.py` | ~60 s / anim | hand-over 6 m passes |
| S10 | device: the character's catalog (`Data/androidxr/characters/<id>.json`, doc 77 s11), variant map, import, built-ins, palettes, cook list, cook, device pass | `character_catalog.py`, `az_variant_map.py --character`, `ue_add_variant.py`, `cook_rotrud2.sh`, `aura_release.py` | cook: doc 41 | device rows (s6); built-ins wait for the C++ catalog (doc 77 s11.4) |
| S11 | web + Arcanum packages, one call (truncated, chunked palette, AVIF, 300k tier-major) | `arcanum_character_packages.py` (doc 77 s8) | ~25 s / 50k, ~60 s / 300k | every package OK; visible <= 1 s, moving <= 5 s at 10 m / 20 Mbit |
| S5k | per take clip at oracle quality (50k): KEYED 4D - keys of 5 frames, rest = the centre frame's per-frame oracle, LBS + k16 residual, 2x steps where the Face moves >= 0.30 cm per step, packed in the clod order | `probes/dbcurve/keyed4d.py run <manifest>` (`plan` = dry; doc 86 s9ag, doc 27 s9) | take 3s (60 frames): doc 86 s9af-s9ag | te / head / hold within 0.1 dB of the oracles, seam, `.b4dp` >= 50 dB - AND the region gate (s2) |
| S12 | TRAIN ONCE (optional): PF2 joint set, 50k CUT, one palette per animation, one multi-clip package | `train4d --residual off` (PF2), `set_cut.py`, `anim_clip.py`, `web_clip_package.py` (doc 84) | PF2 436 s | face ~2.5 dB under per-take (doc 78 s20) |

One scene end to end (S4-S5) = **573 s** on a quiet mini on the LichtFeld-base route (E2E4), ~10 min Mac-only (E2EM3).

### S0-S1 Capture (editor; `captures.sh`'s recorded case, doc 47 s30.14 / s31)

`cd Scripts/rotrud_splat; export AACHEN_LIVE_ROOT=<the checkout whose editor is open>` - the capture is ONE Play session
under `Saved/AndroidXR/.lock_splat`. Plan, bones-only pass (cloth recorded), the shot pass (hair guides + cloth), verify:

```bash
python3 rsplat.py plan --name <run> --character <name>_<take> --preset dyn --frames <first>-<last>:<step> --size 1080 --ss 2 --warm 300 --settle 16 --lead 15
python3 rsplat.py capture --name <run> --bones-only --record-cloth --budget 3600 --lock-wait 600
python3 rsplat.py capture --name <run> --record-hair --record-cloth --redo --train-every 4 --train-rotate 4 --test-every 2 \
    --hrshot aurabench --lights '<L3 JSON>' --budget 15000 --lock-wait 600 [--train-include <rest frame>]
python3 rsplat.py stutter --name <run>            # + the pose check (references/stages.md S1)
```

- **Light L3** (decision D4, doc 47 s30.14), in the Play world only: `{"HL_FaceFill":[0.6,1.2],"HL_WindowBack":[0.45,2.0],
  "_sky":[0.45,0.9],"HL_WindowKey":[2.4,1.8]}` - these are labels of lights in `L_RotrudXR2_Creator`; **not verified** that a
  character's `L_Char_<N>` (made from the hall set) carries the same labels - check before the first capture.
- **Backdrop: black + mask** is the production capture (doc 47 s32 decision 2026-11-28 21:3x: on the one-pass pair the
  two-backdrop matte equals the mask on LPIPS / hair box / head, it only cleans the edge fringe by 30-40 %; white alone is
  worse everywhere). Doc 77 s1 quotes the earlier two-pass verdict (doc 37 s58: matte -12 % LPIPS) - **a conflict for the
  lead**; the matte (`--matte '{"settle":8,"level":1.5}'`, 1.6-2.7x the editor time, 3.2-3.5x the raw stills) stays an
  option for a hero close-up.
- Camera poses come from the camera component, never the PlayerCameraManager (one shot late); the rest frame must be a train
  frame. GATE: `STUTTER PASS` (0 identical consecutive palettes) and every pose within 0.02 cm of the bones-only pass. On
  FAIL: the capture is void - re-shoot the passage (doc 47 s26); never train on it.

### S2 Datasets, gown clusters, the H prep (`mac_prep_h.sh`'s steps 1-3 + H, doc 47 s31)

Per shot frame `dataset.py <run> --frame F --light` (6-8 in parallel), then `vbones.py` (gown clusters), `lbstrain.py prep
... --init-ply <50k rest set>`, `make_hprep.sh` + `hprep_regions.py`. **Two gaps for a new character:**
1. **The 50k rest set (`init.ply`) = the OWN static trainer** (2026-11-30, doc 81): `train.py --fast-static` (doc 79's N33:
   3.3k steps, 22 s on an M4 Pro) on the base take's rest-frame static dataset - it beats LichtFeld's start on held-out
   (black 34.11 vs 33.44, grey 33.31 vs 27.08) and the base from it is inside the band (mouth +0.36, eyes +0.29); no Windows. **But the full RECIPE from it
   is not (doc 81 F4): the welcome take's mouth -0.36 / -0.58 dB vs a LichtFeld start on two seeds (eyes +0.5, LPIPS
   -4..-5 %, fill PASS)** - the only Mac-only start, its mouth gap open; gate the first scene's mouth against it.
   `char4d.py` S2a prints it (manifest `restDataset`; `initPly` overrides).
2. `vbones.py ... --component OutfitCloth --strips 1800:1866,1866:1948` - the strip rows are **Rotrud's gown** (her belt's straps); a
   new garment needs its own (or none): not verified.

### S3 The base, once per character (doc 37 s77 A1-A4, Mac-only route)

`cd Scripts/own_trainer; PY=~/.venvs/own-trainer/bin/python; export OWN_TRAINER_CACHE_GB=10`; a QUIET machine (load1 < 3,
no editor / UAT / cook / busy python). A1 MD `BASE_GROW=score P1_EXTRA="--opa-reset 3000" zsh probes/az_base_mac.sh $PB $RB $W/MD`
(1,218 s) → A2 `warm_base.py ... --src-prep $PB --save-map` per joint take (~20 s each) → A3 `train4d.py ... --joint` (24k for
4 takes, 1,445 s) + palette / lbs.json copy → A4 `probes/eye_weights.py $W/MJ@24000 $RB $W/MJe` (seconds). Full lines:
references/stages.md S3. The production alternative (a LichtFeld base on Windows CUDA) is off: the operator wants Mac-only.

### S4-S5 Per scene (doc 37 s77 B1-B3)

B1 `warm_base.py $W/MJe@24000 $RB $PS $RS $W/S/warm --src-prep $PB --mean-row` → B2 `az_warm_mac.sh` with **P3**
(`--prune-pup 0.6 ... --grow-all-to 300000 --pup-protect-owners '^Face/FACIAL_.*(EyeParallel|Eyelid|Eyesack|Lip|Jaw|Mouth|Teeth|Tongue)'`;
G100 = `--prune-pup 0.799051` without protection is for an opaque LichtFeld base) → B3 `OD_EXTRA="--od-protect mouth,eyes
--color-excess 1.0 --od-target 60 --od-w 0.0013" zsh probes/make_pruned_od.sh $W/S/set $PS $RS $SEQ $W/SF --iter 15000 --keep 300000`.
B3 already runs cullv6 → keyclip → `ue_lbs_pack.py` → sha256: **no package without the cull** (doc 27 s8). Its `SR` / `VP`
default to the `wt-aura-diag` checkout and its venv - point `SR=<checkout>/Scripts/rotrud_splat` at one that has the parallel
cull (`CULL_JOBS`, on development) when that tree is gone.
**DRAFT (2026-12-03, doc 27 s8.3): a character with a hem below the lowest bone (a floor-length gown) is packed with
`CULL_BOUNDS_ARGS=--floor-capture`.** Without it, cull_bounds cuts the hem; you see it as blurred hem tips in side views and
as `hem` rows in the region gate. A `hem` gate row means: read the bounds step's `removed` in `<seg>/setc5/cull.json`
before suspecting the codec or the skinning.

## 2. The gates (doc 77 s6, doc 37 s77 C)

- **Fill**: `overdraw.py <SF>/setc5/canon_5000.ply --dist 40` → `frags_per_px` **<= 58.5** at 40 cm.
- **Band**: `WG_RULES=device window_gate.py $PS $RS out.json --frames <a:b:c> --cpu NEW=<SF>/setc5/@5000 REF=<previous set>` -
  every line (head, mouth box, eyes box, body, gown, strands, LPIPS, hair box, strand box, hair IoU, flicker) in the band or
  better: head / mouth / eyes ~0.1-0.2 dB, LPIPS ~1-2 %, flicker ~0.05. Score on the **subject's pixels + face / mouth boxes**,
  never full-frame PSNR (it hides a broken subject); against the **capture truth** when the reference shares a pose source
  with one candidate. `--frames` = held-out frames (`dataset_f*/test`, every 2nd shot frame; Rotrud s17 `14:2182:96`).
- **Region gate - no set ships without it** (doc 27 s9.4, hand-off 2026-12-02 P0-A): `region_gate.py score <out.json> --test
  <ply pattern> --ref <per-frame oracle pattern> --capture <capture.json> --frames a:b:step` on EVERY frame of the clip; the
  verdict is the **worst region-frame** (named regions from that frame's joints + a grid over her), never a mean. Why: take 3s
  f1457 shipped with no teeth - mouth 26.1 dB against the oracle (33.7-35.7 at f1424) while the whole picture read +0.1 / +0.2.
  Thresholds proposed, not ruled: `*` 30 dB, `grid` 28 dB. A FAIL = stop, as below; first suspect in keyed 4D: a key whose rest
  frame has the mouth (or lids) closed while the key opens it (task A2, mechanism still open).
- **A brand-new character has no REF.** Its first packed scene is its baseline (record it in the manifest); later runs gate
  against it. Sanity row (Rotrud welcome, E2EM3 Mac-only): head 27.80, mouth 29.25, eyes 33.37, LPIPS 0.0554, flicker 1.987,
  fill 54.6 - a new character far below it (several dB on the face) is a failed stage, not a new normal.
- 50k: fill <= 58.5; mouth >= its 300k base - 2.5 dB (information only: a 50k cannot meet a 300k's mouth band, doc 47 s33).
- Baked stream: `pack_baked.py --verify` (Rotrud: position 13 um, rgb 0.75 / 255, alpha 0.5 / 255, rotation 0.023 deg) and,
  on the twin, baked >= live skin against the capture truth (8 of 8 held-out views for Rotrud).
- **On a failed gate**: stop, do not package or ship, hand the stage to an Opus-class worker with the gate JSON; first suspects
  (measured): face lost in F40O → `--od-protect mouth,eyes` missing; eyes / gaze frames → the eye re-weight (A4) skipped;
  flicker after F40O → open item (`--smooth 0.01` lowers it but pushed the fill to 60.7: doc 37 s76.6-7); fill FAIL with a
  softer prune → the larger splats of a semi-transparent base (s73 WMCF 63.3).

## 3. What runs on the device (doc 77 s2) - and where its code is

| Default | Setting | Where |
|---|---|---|
| 300k + 50k = skin on the Codec 3 palette (AZ4c) | `r.GaussianSplat.Mobile.Baked4D=1`, `Baked4D.Codec=3`, `Mobile.ResidualFP16=3`; the `.b4dp` in the package | development (`Config/DefaultDeviceProfiles.ini`) |
| packed set `.gslbz` (GSLBZ001, decoded at load) | `GaussianSplatLBSFactory` imports `.gslbz`; `codec/ue_reimport_gslbz.py` | development; bench BF3 (twin look, cook MiB, device rows) pending |
| streams are sidecars | `<Saved>/Baked4D/<asset>.b4dc` (Firebase: APK + OBB <= 2048 MiB) | list `Data/androidxr/az3_sidecars.json` (dev); publish `aura_release.py baked4d publish` = **`claude/aura-asset-feed`** |
| Mesh mode auto-splat | `aura.Mesh.MinDistanceCm=60` | development |
| continuous distance LOD | `r.GaussianSplat.Mobile.ContinuousLod 1`, curve `1.3:1, 2.6:0.65, 5.2:0.40, 10.4:0.30, 15.5:0.21, 26:0.12, 52:0.08, 150:0` x N_eff | development (AZ4c) |
| thermal governor (safety net) | `aura.Thermal.Governor` 1 / 2 / 3 (default 0 = off: steps the LOD curve, then Mesh mode, then 300k -> 50k on the Android thermal status) | development (`AuraThermalGovernor.cpp`); not in a release profile yet |
| cubic stream interpolation | `Baked4D.Cubic 1` - device look pending, not a default | development |

Crowd: > 4 splat copies break 72 fps - far copies are impostors (+0.3 ms for 49), hand-over at 6 m (5 m fails the look).
The 50k sets stay on the skin path.

## 4. Code that is NOT on development yet (the lead merges it)

| Stage | Needs | Branch |
|---|---|---|
| S10 | Codec 1 sidecar publish (`aura_release.py baked4d publish`) - only for the retired Codec 1 route | `claude/aura-asset-feed` |
| every gate (s2) | `Scripts/rotrud_splat/region_gate.py` (f55c76ce1, 2026-12-02); not yet called from `keyed4d.py gate` / `eval_keyed.py` - run it by hand until it is | `claude/region-gate` |

Merged since 29 Nov (verified on development 2026-11-30): `clod.py` / `gslbs_cluster.py --prefix-score` (S7), `pack_baked.py`
with `--lbs-only` (S8, S12), `impostor/bake_animations.py` / `ue_prep.py` (S9), ContinuousLod / thermal governor / Cubic (S10),
the `.gslbz` reader, the web packagers (S11, S12); Arcanum's `StreamFigure`, palette route, tier-major set, multi-clip and the
shared static set are on dogfood staging (#11718-#11723).

**Rotrud-bound code (a new character needs it generalised first - not verified for anyone else):**
`bake_animations.py` (its `ANIMS` and `CLOCK` are her five scenes), `az_variant_map.py` (her map, her UE folder, her
sequences), `AuraScenes.cpp`'s built-in scenes (`sync_builtin_splats.py` writes only `idle, welcome, advisers, table, take,
timeline, veil`), `ue_import.py`'s asset folder (`/Game/Aachen/Characters/RotrudHeadWithoutLight/Splat/Impostor/`),
`cook_rotrud2.sh` (her cook copy `L_RotrudXR2_Creator_Cook`), the show_sets chain scripts (their REST / FIRST / LAST tables).

## 5. Refuted - do not retry without new evidence (doc 77 s3)

- Per-step kernel speed-ups as the road to 10x (AccuTile + SR fold -3.6 %/step; bf16 moments lose the mouth; PERF-GS's short schedule loses quality).
- Fewer warm steps (17k / 14k / 10k), with or without view importance / half-res early: eyes or body leave the band on 2 seeds.
- A global LBS-weight learning-rate raise (`w 1e-2`): eyes -1.5, mouth -1.2..-1.4. Only the targeted eye-row re-weight works.
- F40O's overdraw term folded into the warm stage (whole / late / 3x): fill 81-100 or face loss. Keep F40O a separate 5k stage.
- Zero-mean coefficient tables (`--zero-mean-c`) and `--mean-row` as the face fix: the joint base closed the gap, they did not.
- A lower F40O overdraw target to buy the fill back: costs the hair (doc 37 s76.7).
- SplatBudget 0 + ClusterLod 1 on sets without cluster tables: nothing to drop.
- HairSkel light LOD / HairSwap, FaceMinLOD / NoShadows in Mesh mode: look FAIL. GroomOff: 0 ms on the device.
- CUDA / Windows as production (operator: Mac-only); Vulkan via MoltenVK (no 64-bit atomics); Slang → Metal does not build.
- Train-once residual predictors (linear, MLP, ROM, joint): refuted - the joint CANON is what generalises.
- G20F (prune to ~150k): missed the eyes on both seeds - G100 / P3 replace it.

- **5-frame keys on fast motion** (keyed 4D, doc 86 s9ak): Welcome moves 0.73-2.97 cm per step at the Face and its gate FAILS
  (te -0.20); 3-frame keys halve the loss for +47.5 MB and still miss 0.1 dB. Not refuted, a limit: denser keys or a richer
  residual are unmeasured.

## 6. Machine rules (doc 77 s6, memories)

- **Mac mini** = builds, cooks, trainer production, twin. **MacBook** (`devbatuhanluleci@192.168.175.204`, M4 Pro) = second
  GPU (timings) + the puck (UnrealWorker session). Windows PC off since 28 Nov. **One train4d per GPU** - two make both timings worthless.
- Every GPU job takes a slot in `Saved/lead_handoff_<date>.md`: a START line, then exactly `<HH:MM> <job> done - mini GPU free`;
  a failure writes `<job> FAILED`, never "free". Waiters match the exact NEW line; jobs are found by their FULL command line.
- Timings only on a quiet machine (load1 < 3, checked twice a minute apart): a busy CPU ate the whole G100 gain once (E2E3).
- Device passes: logcat streamed to a file, cool start per case (thermal status <= 1), A-B-B-A order, the release profile.
- A main move = a device-tested build. The build clone has `lfs.fetchexclude=*`: `build_tree.sh` lifts it and refuses pointer
  files - never cook from a tree with LFS pointers. After a crashed UE run kill `CrashReportClient` (100 % CPU); commandlets
  with `-unattended -nocrashreports`. **Every asset a runtime names is in git** (an untracked sequence shipped a 30 fps clock).
- A splat map is never loaded or saved in an editor without the splat plugin; the editor's open project is `AACHEN_LIVE_ROOT`.

## 7. Who runs what (doc 77 s7)

S0-S12 are mechanical once the takes exist: a lighter model (Claude Fable 5.2 `claude-fable-5-2`, or a Sonnet) runs them
from this skill, **one character per worker**, gates as written. A failed gate, a face / eye / flicker gap or a device
regression goes to an **Opus-class** worker with the gate JSON - that is where Rotrud's batch spent its time.

## 8. Open at the end of 29 Nov (doc 77 s5) that touch a new character

Shrink the 300k streams to fit inside the package (1.79 GB for Rotrud's five, target <= ~300 MB) or ship them as sidecars;
the Mac-only packed flicker (+0.155) and fill headroom (54.6 vs 42.6); the BC device pass (ContinuousLod `_clod` rows,
walk-away, Cubic look); the testers' asset feed (`AuraAssetFeed.cpp`, `aura.feed.Assets`).
