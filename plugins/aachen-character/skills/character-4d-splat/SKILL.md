---
name: character-4d-splat
description: "Turn the NEXT MetaHuman character into a 4D Gaussian splat for the XREAL Aura, the web and Arcanum the way Rotrud 2 got there (27-29 Nov 2026), at the best measured quality and without re-deriving anything - L3 capture per take in the open editor, the Mac-only base once per character (own trainer - score growth + opacity reset, joint canon over the takes, eye re-weight), per scene the warm 4D stage (P3 / G100) and F40O (mouth + eyes protected) into the cull, keyclip and GSLBS pack, the 300k hero + 50k far sizes, the continuous-LOD prefix order, the baked Codec 1 stream, the impostor atlas, the device variant / cook / sidecars, the web stream and the Arcanum figure - each stage with its command, its time on the Mac mini, its gate and what to do on a failed gate, plus the refuted ideas and the machine rules. Driver - Scripts/rotrud_splat/char4d.py plan <manifest> prints the ordered commands (dry run). Use when asked to make a new character's splat or 4D splat, to run the 4D splat pipeline for another MetaHuman or NPC, for a character's hero / crowd / impostor splats on the Aura, a new character in the web stream or in Arcanum, or in Turkish - \"yeni karakter splat\", \"karakteri splat'e dönüştür\", \"4D splat pipeline\", \"yeni karakterin 4D splatı\". Playbook docs/splat/77, recipe docs/splat/37 s77. · v2026-12-11 11:20"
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

`run` (doc 130 W1-09) executes the plan on ONE machine (operator 2026-12-04): `--machine mini` copies the manifest + every module
char4d imports (`char4d_run.ship_list()`, test `tests/test_char4d_ship.py`) to `mini:~/char4d/<Name>/` and starts `screen char4d_<name>` there; units = a stage (per scene for S4-S8 / K1-K4);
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
+0.144 dB te / hold); `train4d.py` (keys) defaults `--l2-w 10` + an auto-decay EMA since SOTA-01 (doc 132 s6.3: +0.137 / +0.117 dB te / hold on 8 s170 keys; `--l2-w 0 --ema 0` = the old keys). Studio's `train-keyed4d` / `train-oracle` recipes default the same.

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
| S7 | continuous-LOD prefix order = **the cf (face-protecting) fade order, default for every set and far ring** (lead, 2026-12-08) | `clod.py score`, then `probes/dslv/build_cf_order.sh <sets root> <prep> <out> <set>` (= `clod.py elim --chan --dists 0.7,1.0,1.5,2.0,3.0,4.5` + `dslv_order.py` region floor), its `order_cf.npz` as `<set>/clod/elim.npz` -> `clod.py tiers --order elim --elim`, `gslbs_cluster.py --prefix-score` | per-channel elimination 281 s / 30k, 712 s / 120k, 1,009 s / 200k (mini, 10 threads) | no pop; dolly lines; `build_cf_order.sh`'s per-region table: eyes / mouth above the plain order, whole picture within ~0.3 dB of it (doc 173 s5.5) |
| S8 | device data on the `_clod` sets: Codec 3 palette `.b4dp` + packed set `.gslbz` (Codec 1 `.b4dc` retired by AZ4c) | `pack_baked.py` (+ `--verify`), `b4dp.py`, `gslbs_pack.py pack` | ~5 min / 300k set | verify errors; pack gate >= 50 dB |
| S9 | impostor atlas per animation | `bake_animations.py`, `ue_prep.py --seq-start`, `ue_import.py` | ~60 s / anim | hand-over 6 m passes |
| S10 | device: the character's catalog (`Data/androidxr/characters/<id>.json`, doc 77 s11), variant map, import, built-ins, palettes, cook list, cook, device pass | `character_catalog.py`, `az_variant_map.py --character`, `ue_add_variant.py`, `cook_rotrud2.sh`, `aura_release.py` | cook: doc 41 | device rows (s6); built-ins wait for the C++ catalog (doc 77 s11.4) |
| S11 | web + Arcanum packages, one call (truncated, chunked palette, AVIF, 300k tier-major) | `arcanum_character_packages.py` (doc 77 s8) | ~25 s / 50k, ~60 s / 300k | every package OK; visible <= 1 s, moving <= 5 s at 10 m / 20 Mbit |
| S5k | per take clip at oracle quality (50k): KEYED 4D - keys of 5 frames, rest = the centre frame's per-frame oracle, LBS + k16 residual, 2x steps where the Face moves >= 0.30 cm per step, packed in the clod order | `probes/dbcurve/keyed4d.py run <manifest>` (`plan` = dry; doc 86 s9ag, doc 27 s9) | take 3s (60 frames): doc 86 s9af-s9ag | te / head / hold within 0.1 dB of the oracles, seam, `.b4dp` >= 50 dB - AND the region gate (s2) |
| S12 | TRAIN ONCE (optional): PF2 joint set, 50k CUT, one palette per animation, one multi-clip package | `train4d --residual off` (PF2), `set_cut.py`, `anim_clip.py`, `web_clip_package.py` (doc 84) | PF2 436 s | face ~2.5 dB under per-take (doc 78 s20) |

One scene end to end (S4-S5) = **573 s** on a quiet mini on the LichtFeld-base route (E2E4), ~10 min Mac-only (E2EM3).

**S7, the fade order (doc 173 s4.5 / s5.5, doc 178).** An order is a permutation of ONE set's rows: it never carries over to
another set or count, so every set and every far ring gets its own. The plain elimination order drops eyes and mouth first
at distance (x2b at 6 m keeps 10 % of its eye rows); the cf order keeps them whole down to F 0.41 and costs the whole picture
nothing on three sets (30k / 120k / 200k: -0.2 to +0.3 dB, eyes +5 to +13 dB, mouth +6 to +13 dB; price on the 30k = the hem,
-2.6 to -5.2 dB, still 41.6 dB at 6 m). `build_cf_order.sh` refuses a `clod.py` without `--chan` (a stale copy ignores the
flag with rc 0 and hands back the plain order) - check `elim_chann.npz` has `chan=True`. It needs the slots prep's regions.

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
   **S2a recipe since 2026-12-04 = `--l2-w 10 --ema 0.999`, the `train.py` defaults** (doc 132 s4.4: +0.19 dB te / +0.17-0.19
   hold on the 15k oracle gate, MPS + CUDA, LPIPS +0.0003-0.0005; the EMA decay shortens itself for a short finish).
   `--l2-w 0 --ema 0` reproduces the doc 81 start; the 3.3k start's own check: doc 132 s4.5.
2. `vbones.py ... --component OutfitCloth --strips 1800:1866,1866:1948` - the strip rows are **Rotrud's gown** (her belt's straps); a
   new garment needs its own (or none): not verified.
3. **The hair prep (`probes/hair_motion/hairbones.py`, the H prep's guide-segment owners) - two defaults for every new
   character (lead, 2026-12-08; evidence doc 172):**
   - **Swing frames (`probes/hairbind/prep_swing.py <prep> <prep>_sw` right after `make_hprep.sh`; written + self-tested
     2026-12-08, doc 172 s8.2; `--frame swing` below = this step)**: a twist-free segment frame (the head's rotation + the minimal swing onto the segment's direction),
     not the Kabsch fit - on Rotrud the Kabsch left the angle about each segment's own axis free: 3,778 owner steps > 30 deg
     on 251 owners, 99.8 % pure twist, 391 rows popping (the hair "not following the head" on the puck, v0.3.3).
     `--frame kabsch` only to reproduce an old set.
   - **Hair-labelled rows at / above the 1.45 m line that carry neck weight are bound to the head bone alone** (their
     neck weight moved to `Face/head`): on Rotrud 779 nape rows rode `FACIAL_C_Neck2Root` up to 15.8 mm off the skull and
     opened the cut seam (260 pairs, p50 9.2 mm; with the rows on the head 4.5 mm [counterfactual]). The line itself stays;
     a blend band at the line is refuted (9.2 -> 9.3 mm).
   - **The frame is WRITTEN (`prep_swing.py`, its gate decides the exit status), fix A is SPECIFIED, not written
     (2026-12-08):** doc 172 s7 / s8 (the frame) and s6.5 fix A (~20 lines beside
     the binding step). Write them before the first new character's H prep; until then the prep is Rotrud's, and the pack
     route must run `b4dp_deroll.py --mode dirsmooth --max-fix-deg 60 --only-flip-deg 30` (PACK60 `DEROLL=1`).
   - **Stage gate (CPU, minutes, on the prep's output; a FAIL stops before S3):** (1) owner steps > 30 deg: ~0 apart from
     real whips, count and owners reported; (2) twist about the own axis against the head, per owner, max < 5 deg;
     (3) rest frame identity (R = I, t = 0 to 1e-6); (4) guide reproduction: segment points carried by the frame against the
     recorded points, p99 <= the Kabsch prep's p99 + 1 mm; (5) `probes/hairbind/hair_twist.py <prep> <hair dir> <post dir>`:
     popping rows (step > 5 mm and > 4x the row's median step) not above the Kabsch prep of the same take;
     (6) `b4dp_deroll.py` on the first pack reports ~0 flips before and after (then `DEROLL` stays off for that set).
     Plus for the nape: `probes/hairbind/seam_deroll.py <dec.gslbs> <pal> <pal> <lbs.json> <regions>` - no hair row at /
     above the line with neck weight > 0.05, cut pairs' opening reported.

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
**DRAFT (2026-12-08, doc 162 s25): scale-reg 3.2 (v0.3.4) is the default candidate for a crowd / many-copies set, pending its device row; 1.6 (v0.3.3) is the measured fallback.**
A 31,753-step continuation of the shipped slots set with `train4d.py --resume <set>/ --resume-iter 31753 --scale-reg 1.6` (else
the slots recipe, `Scripts/videosplat4d/proto/winx/mini_sr50.sh` with `SRC=<set> SR=1.6`) kept every gate region at or above
v0.2.0 and cut the overdraw proxy at 3 m by 35 % at the same 67k count (curve: 0.2 -7 %, 0.4 -16 %, 0.8 -25 %, 1.6 -35 %, 3.2 -44 %;
`fill_proxy.py`). Device, 1.6 [M, Aura, CLOD]: five figures at 3 m 12.06 / 12.34 ms vs 13.13 / 13.53 for v0.2.0, ten 19.0 vs
20.5 ms - the proxy overstates the gain (-35 % proxy = -8 % ms). Every arm costs the gown hem 0.1-0.6 dB held (operator saw the
pale lower skirt on build F); hem seeds + low-camera weight made it worse (v0.4.0, -1.19). The slots recipe's 0.0042 stays for
a single character until the device row decides.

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
- **Close-up detail gate - "oracle level" is claimed only with it** (2026-12-08, doc 162 s19 / s20): region means at 62 cm
  tied the oracle (eye 30.19 vs 30.10) while the operator saw soft teeth and irises at ~0.35 m. Run
  `Scripts/rotrud_splat/probes/e2e/detail/detail.py` (close cameras ~0.35 m, teeth / eye / lips vs truth AND vs the oracle,
  teeth sharpness ratio) on every set that ships; report it beside the 62 cm rows. Rotrud reference rows (10-s clip, 40
  frames): oracle teeth 34.38 / sharp .98, eye 32.98; slots set teeth 26.75 / sharp .98, eye 27.32. The eye sharpness ratio
  is invalid (needle splats) - use PSNR there.
- **Hem gate - HARD since the operator's ruling 2026-12-08 18:50** ("the hem, seen from a low camera, becomes a hard check. A new
  splat that fails it does not ship"; doc 162 s26 context, proposal E2E 2026-12-08). Against the reference set (Rotrud:
  `Rotrud_10s_67k_20261208_v0.2.0` = `slots31753`), all strict: **(a)** hem held mean delta >= -0.20 dB (paired per crop on
  the same frame and view, FIT's `Scripts/videosplat4d/fit/probes/hem/hem_diag.py`), **(b)** worst held frame >= -0.35 dB,
  **(c)** hem train delta >= -0.20 dB, **(d)** 2.9 m figure delta >= -0.10 dB (region gate, `tr0_body` grid cells), **(e)** hem
  mean-colour bias |dL| <= 1.0 vs the reference (Lab, held cameras; + dL = paler, the operator's "pale lower skirt"; region rows
  from `Scripts/rotrud_splat/probes/e2e/cap_g/dist_gate.py` with `COLOR=1`). One line per set: `probes/e2e/cap_g/hem_gate.py
  <tag>` prints `HEMGATE` and `VERDICT`; **SHIPS = close-up rule (teeth AND eye within -0.3 dB of the reference) AND the hem
  gate**. The paired 95 % CI on (a) is about +-0.10 dB (80 crops), so -0.20 is twice the noise. Measured 2026-12-08: every
  scale-reg >= 0.4 continuation lost hem held -0.44..-0.60 (beyond its CI), the hem-seed arm -1.20; only scale-reg 0.2 at 67k
  (`sr67_02`) passed. `sr_gates.sh` runs it per arm.
- **Slots: the teeth and eyeball joints must own splats** (2026-12-08, doc 162 s20, `Scripts/videosplat4d/fit/probes/
  slots_prep.py`, `proto/winx/mini_face_slots.sh`): a rig-bound set had 0 splats owned by `FACIAL_C_TeethUpper/Lower`, 1 by
  the tongue, 2 by the eyeballs - the cause of soft teeth and irises. Seed them before training (Rotrud: 700 / 700 / 350 /
  350 on teeth upper / lower / left eye / right eye), check the owner counts after a 30-step smoke and again in the pack
  (a cut or prefix can drop them). Measured: close-up teeth +1.92 dB, LPIPS .163 -> .086, eye +1.39, 62 cm rows unchanged
  or better, 0 fails. A new character's first check: count splats per face joint owner; any teeth / eyeball / tongue owner
  at ~0 is a failed prep, not a training problem.
- **Full take: capacity and steps stack, shortcuts fail** (doc 162 s18.1-18.4, 926 frames): k32 + 3x warm steps passes the
  eye rule; k16, k32 at 1x and k32 at 2x do not. A cut set (27.6k / 10.5k) must be RE-FIT from the slots binding, not taken
  as a prefix (10,500 prefix eye 17.41 vs re-fit 24.99).
- **A link is not proof.** Before a set is called done: it plays on the GLASSWORKS compare lab without stalls (skill
  `splat-compare-link`), and the operator's eye at close range agrees with the close-up rows.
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
| S2 (hair prep) | swing frames: `probes/hairbind/prep_swing.py` (written, CPU-tested, no training run yet, doc 172 s8); head-only binding of neck-weighted hair rows above the line: **not written**, spec doc 172 s6.5; probes `probes/hairbind/` | `claude/monofar` (spec + probes) |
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

## 9. Naming a set: the release name (operator, 2026-12-08)

Every packed 4D set gets ONE release name, used in chat, Asana, docs, compare-lab labels and the pack's file names
from now on. The working name of the recipe (`slots31753`, `cut27635w`) stays in the log line only.

`<Character>_<clip>_<N>k_<YYYYMMDD>_v<M>.<m>.<p>` - example `Rotrud_10s_67k_20261208_v0.2.0`

| Field | Meaning | Rule |
|---|---|---|
| `Character` | whose splat | the character's short name, CamelCase (`Rotrud`) |
| `clip` | what it plays | duration of the take piece: `10s`, `60s`, `full` (the whole take) |
| `N k` | splat count | the packed count rounded to 1k (67,044 -> `67k`, 10,465 -> `10k`) |
| `YYYYMMDD` | pack date | the day the pack was written, year first so names sort |
| `M` | generation | 0 until a set ships in an archived Aura build; +1 on a new capture or a new base |
| `m` | recipe | +1 when the training recipe changes (ring -> slots, a new loss, a new sampler) |
| `p` | patch | +1 for a re-pack, re-cull or bug fix of the same recipe and data |

- Size variants of one recipe share the version and differ in `N k` only.
- A set that fails a gate keeps its name; the verdict goes beside it, never into the name.
- Never reuse a name for different bytes: a changed pack is a new patch.
- Do not rename a set another session's running job or a hosted manifest reads; give it the release name in the
  registry and use the new form for the next pack.

Registry (append a row per pack; the working name is the folder under `Saved/videosplat4d/xh2pack/`):

Since 2026-12-08 18:50 a set ships only if the close-up rule AND the hem gate (s2) pass; a "ships" in the State column
written before 18:50 means the close-up rule alone. Hem gate (e) colour rows are being back-filled.

| Release name | Working name | Splats | Pack | Hem gate (hard, 2026-12-08 18:50) | State on 2026-12-08 |
|---|---|---|---|---|---|
| `Rotrud_10s_65k_20261208_v0.1.0` | `ring3_clod` | 64,937 | - | not gated | ring arm, the reference before slots |
| `Rotrud_10s_67k_20261208_v0.2.0` | `slots31753` | 67,044 | 17.0 MB | reference | best set: 62 cm and close-up gates passed |
| `Rotrud_10s_28k_20261208_v0.2.0` | `slots27635w` | 27,635 | 9.6 MB | not gated | 62 cm clean; close-up eye -0.74 |
| `Rotrud_10s_10k_20261208_v0.2.0` | `slots10500w` | 10,465 | 5.5 MB | not gated | close-up failed (eye -3.42) |
| `Rotrud_10s_50k_20261208_v0.3.0` | `sr50_04` | 49,967 | gslbz 14.06 + b4dp 6.71 = 20.8 MB ring | FAIL (a,b,c) | **ships**: the 50k protected cut + 31,753 steps at scale-reg 0.4 (mini); overdraw 3 m 1.21 Mpx (-22 % vs v0.2.0); close-up teeth/eye/lips +0.26/+0.13/+0.26, 62 cm +0.10..+0.33, 2.9 m +0.00/+0.15; hem held -0.59 (the bare 50k prefix lost close-up eye -3.21) |
| `Rotrud_10s_67k_20261208_v0.3.0` | `sr67_04` | 67,053 | gslbz 16.95 + b4dp 6.99 = 23.9 MB ring | FAIL (a,b) | **ships**: v0.2.0 + 31,753 steps at scale-reg 0.4 (mini); overdraw 3 m 1.295 Mpx (-16 %); close-up teeth/eye/lips +0.37/+0.13/+0.35, 62 cm +0.16..+0.58, 2.9 m +0.14/+0.19, fails 0; hem held 26.67 (v0.2.0 27.11) |
| `Rotrud_10s_67k_20261208_v0.3.1` | `sr67_02` | 67,056 | 23.9 MB ring | **PASS** | **ships**: scale-reg 0.2 (mini); overdraw 3 m 1.428 Mpx (-7 %); close-up teeth/eye/lips +0.35/+0.19/+0.23, 62 cm +0.22..+0.60, 2.9 m +0.21/+0.21; hem held -0.11 (the hem cost grows with scale-reg: 0.4 -0.44, 1.6 -0.48) |
| `Rotrud_10s_67k_20261208_v0.3.2` | `sr67_08` | 67,060 | 24.0 MB ring | FAIL (a,b) | **ships**: scale-reg 0.8 (PC CUDA); overdraw 3 m 1.148 Mpx (-25 %); close-up teeth/eye/lips +0.30/+0.18/+0.23, 62 cm +0.15..+0.60, 2.9 m +0.10/+0.19, fails 0; hem held 26.67 (-0.44) |
| `Rotrud_10s_67k_20261208_v0.3.3` | `sr67_16` | 67,062 | 23 MB ring | FAIL (a,b,c) | **ships, the pick (crowd)**: v0.2.0 + 31,753 steps at scale-reg 1.6 (mini); overdraw 3 m 0.997 Mpx (-35 %); close-up teeth/eye/lips +0.31/+0.14/+0.27, 62 cm +0.16..+0.63, 2.9 m +0.07/+0.20, fails 0; hem held 26.63 (-0.48) |
| `Rotrud_10s_67k_20261208_v0.3.4` | `sr67_32` | 67,060 | 23.9 MB ring | FAIL (a,b) | **ships, new crowd pick candidate**: scale-reg 3.2 (PC CUDA); overdraw 3 m 0.853 Mpx (-44 %); close-up teeth/eye/lips +0.22/-0.02/+0.19, 62 cm eye -0.07 (rest +0.17..+0.61), 2.9 m -0.03/+0.21, fails 0; hem held 26.81 (-0.30); device rows pending |
| `Rotrud_10s_64k_20261208_v0.3.4` | `sr67_16` pruned | 64,447 | 23.7 MB ring | not gated | v0.3.3 with the 2,615 never-visible rows dropped (`codec/gslbs_drop.py --rule never,alpha`, all past level 1, level counts 1..6 unchanged); render-identity check vs v0.3.3 pending; not N_eff-truncated (`gslbs_truncate.py` would cut 7,591 rows, 11.3 %) |
| `Rotrud_10s_70k_20261208_v0.4.0` | `sr67h_16` | 69,452 | 24.2 MB ring | FAIL (a,b,c,d) | **ships by the rule, worse hem - do not use**: v0.3.3 recipe + 2,500 hem seeds (`fit/probes/hem_seed_set.py`) + low-camera view weight; overdraw 3 m 1.054 Mpx (-31 %); close-up +0.03/-0.04/-0.09, 2.9 m figure -0.46; hem held 25.92 (-1.19) while low-camera sharpness rose to 1.037/1.000 of the oracle |
| `Rotrud_10s_50k_20261208_v0.3.1` | `sr50_02` | 49,970 | 20.8 MB ring | FAIL (a,b) | **ships**: 50k cut + scale-reg 0.2 (mini); overdraw 3 m 1.339 Mpx (-13 %); close-up +0.36/+0.04/+0.30, 62 cm +0.02..+0.30, 2.9 m +0.09/+0.16; hem held 26.82 (-0.29) |
| `Rotrud_10s_50k_20261208_v0.3.2` | `sr50_08` | 49,972 | 20.8 MB ring | FAIL (a,b,c) | **ships**: 50k cut + scale-reg 0.8; overdraw 3 m 1.072 Mpx (-30 %); close-up +0.33/+0.13/+0.27, 62 cm +0.07..+0.21, 2.9 m +0.03/+0.18; hem held 26.75 (-0.36) |
| `Rotrud_10s_50k_20261208_v0.3.3` | `sr50_16` | 49,969 | 20.7 MB ring | FAIL (a,b,c) | 50k cut + scale-reg 1.6 (PC CUDA); overdraw 3 m 0.923 Mpx (-40 %); gate pending |
| `Rotrud_10s_67k_20261208_v0.5.0` | `sr67x_32` | - | - | not gated | running: v0.3.4 recipe with no scale-reg on rows below z 0.35 (`OWN_TRAINER_SR_HEM=0.35@0`, the hem exemption) |
| `Rotrud_10s_67k_20261208_v0.2.1` | `sr67_00` | - | - | not gated | running (mini): the control - the same +31,753 continuation at scale-reg 0, to tell the continuation's hem cost from the regulariser's |
| `Rotrud_10s_30k_20261208_v0.6.1` | `v0.6.0 lad30k` re-key | - | - | as its source | same splats and palette as its source; only the GSLBS info gains `"mip2d": 0.1` (the run's, `codec/gslbz_info.py rekey-ring`) so the device draws the trained 2D Mip instead of the 0.3 rule; not on the device until CLOD proves it |
| `Rotrud_10s_30k_20261208_v0.8.3` | `v0.8.1 x2b` re-key | - | - | as its source | same splats and palette as its source; only the GSLBS info gains `"mip2d": 0.1` (the run's, `codec/gslbz_info.py rekey-ring`) so the device draws the trained 2D Mip instead of the 0.3 rule; not on the device until CLOD proves it |
| `Rotrud_10s_30k_20261208_v0.8.4` | `v0.8.0 x2_30k` re-key | - | - | as its source | same splats and palette as its source; only the GSLBS info gains `"mip2d": 0.1` (the run's, `codec/gslbz_info.py rekey-ring`) so the device draws the trained 2D Mip instead of the 0.3 rule; not on the device until CLOD proves it |
| `Rotrud_10s_30k_20261208_v0.9.3` | `v0.9.0 lad30k_cut` re-key | - | - | as its source | same splats and palette as its source; only the GSLBS info gains `"mip2d": 0.1` (the run's, `codec/gslbz_info.py rekey-ring`) so the device draws the trained 2D Mip instead of the 0.3 rule; not on the device until CLOD proves it |
| `Rotrud_10s_30k_20261208_v0.9.4` | `v0.9.1 lad30k_mob` re-key | - | - | as its source | same splats and palette as its source; only the GSLBS info gains `"mip2d": 0.1` (the run's, `codec/gslbz_info.py rekey-ring`) so the device draws the trained 2D Mip instead of the 0.3 rule; not on the device until CLOD proves it |
| `Rotrud_10s_40k_20261208_v0.6.1` | `v0.6.0 lad40k` re-key | - | - | as its source | same splats and palette as its source; only the GSLBS info gains `"mip2d": 0.1` (the run's, `codec/gslbz_info.py rekey-ring`) so the device draws the trained 2D Mip instead of the 0.3 rule; not on the device until CLOD proves it |
| `Rotrud_10s_50k_20261208_v0.3.4` | `v0.3.0 sr50_04` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_50k_20261208_v0.3.5` | `v0.3.1 sr50_02` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_50k_20261208_v0.3.6` | `v0.3.2 sr50_08` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_50k_20261208_v0.3.7` | `v0.3.3 sr50_16` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_50k_20261208_v0.6.1` | `v0.6.0 ladw50k` re-key | - | - | as its source | same splats and palette as its source; only the GSLBS info gains `"mip2d": 0.1` (the run's, `codec/gslbz_info.py rekey-ring`) so the device draws the trained 2D Mip instead of the 0.3 rule; not on the device until CLOD proves it |
| `Rotrud_10s_59k_20261208_v0.3.5` | `v0.3.3 sr67_16` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_59k_20261208_v0.3.6` | `v0.3.4 sr67_32` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_64k_20261208_v0.3.5` | `v0.3.4 sr67_16 pruned` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_67k_20261208_v0.2.2` | `v0.2.0 slots31753 (the shipped release; RING_slots31753 untouched)` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_67k_20261208_v0.2.3` | `v0.2.1 sr67_00` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_67k_20261208_v0.3.12` | `v0.3.11` re-key | - | - | as its source | same splats and palette as its source; only the GSLBS info gains `"mip2d": 0.1` (the run's, `codec/gslbz_info.py rekey-ring`) so the device draws the trained 2D Mip instead of the 0.3 rule; not on the device until CLOD proves it |
| `Rotrud_10s_67k_20261208_v0.3.13` | `v0.3.7` re-key | - | - | as its source | same splats and palette as its source; only the GSLBS info gains `"mip2d": 0.1` (the run's, `codec/gslbz_info.py rekey-ring`) so the device draws the trained 2D Mip instead of the 0.3 rule; not on the device until CLOD proves it |
| `Rotrud_10s_67k_20261208_v0.3.14` | `v0.3.0 sr67_04` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_67k_20261208_v0.3.15` | `v0.3.1 sr67_02` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_67k_20261208_v0.3.16` | `v0.3.2 sr67_08` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_67k_20261208_v0.3.17` | `v0.3.3 sr67_16` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_67k_20261208_v0.3.18` | `v0.3.4 sr67_32` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_67k_20261208_v0.3.19` | `v0.3.5 sr67_64` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_67k_20261208_v0.3.20` | `v0.3.6 sr67_02s1` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_67k_20261208_v0.3.21` | `v0.3.8 sr67_02r` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_67k_20261208_v0.3.22` | `v0.3.10 sr67_02` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_50k_20261209_v0.3.23` | `sr50_08` re-ring | 49,972 | 20.8 MB ring (same .gslbz / .b4dp bytes as v0.3.2, sha256 c91e174c / bc9b0bd7) | FAIL (a,b,c) as v0.3.2 | v0.3.2 bytes, ring end 2015 (was 1595: the residual already spans 1415..2012), gate-failed (hem a,b,c), cost only; made by CROWD50 for docs/splat/182 s8 |
| `Rotrud_10s_67k_20261208_v0.5.2` | `v0.5.0 sr67x_32` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_67k_20261208_v0.5.3` | `v0.5.1 sr67f_32` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_67k_20261208_v0.7.1` | `v0.7.0 mty67_02` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_70k_20261208_v0.4.1` | `v0.4.0 sr67h_16` re-key | - | - | as its source | batch 2: same splats + palette, info `"mip2d": 0.1` (device proof E2E 5b39bb5c3) |
| `Rotrud_10s_120k_20261208_v0.10.0` | `up120k` | 118,121 | 30.8 MB ring | not gated here | upper count ladder: v0.3.11/v0.3.7 recipe grown to 120k (--grow-all-to, 30k hem rows held), full-res views (mini); not gated |
| `Rotrud_10s_200k_20261208_v0.10.1` | `up200k` | 195,358 | 42.8 MB ring | not gated here | upper count ladder: the same recipe grown to 200k (mini); not gated |
| `Rotrud_10s_20k_20261208_v0.6.0` | `lad20k` | 19,995 | 13.1 MB ring | not gated here | count ladder 20k (PC CUDA); not gated |
| `Rotrud_10s_30k_20261208_v0.6.0` | `lad30k` | 29,993 | 15.9 MB ring | not gated here | count ladder 30k (lad30k); od3 1.202; no mip2d key (see its re-key row) |
| `Rotrud_10s_30k_20261208_v0.8.0` | `x2_30k` | 29,990 | 15.9 MB ring | not gated here | x2_30k; no mip2d key (see its re-key row) |
| `Rotrud_10s_30k_20261208_v0.8.1` | `x2b` | 29,953 | 15.0 MB ring | not gated here | x2b; no mip2d key (see its re-key row) |
| `Rotrud_10s_30k_20261208_v0.8.2` | `x2c` | 29,947 | 15.0 MB ring | not gated here | x2c = x2b + nose region (regions.py nose sphere, --region-w nose=3, nose owners protected in the cut); packed with mip2d 0.1 |
| `Rotrud_10s_30k_20261208_v0.8.5` | `x2b` | 29,953 | 15.1 MB ring | not gated here | x2b in GEO's cf order (clod elim --chan + dslv_order floors, doc 178; order md5 911d5ed3), pack60 route, no fade step; mip2d 0.1; CLOD cook default (lod_system_ring) |
| `Rotrud_10s_30k_20261208_v0.9.0` | `lad30k_cut` | 29,994 | 16.2 MB ring | not gated here | lad30k_cut; no mip2d key (see its re-key row) |
| `Rotrud_10s_30k_20261208_v0.9.1` | `lad30k_mob` | 29,671 | 14.9 MB ring | not gated here | lad30k_mob; no mip2d key (see its re-key row) |
| `Rotrud_10s_40k_20261208_v0.6.0` | `lad40k` | 39,993 | 18.5 MB ring | not gated here | count ladder 40k; no mip2d key (see its re-key row) |
| `Rotrud_10s_50k_20261208_v0.6.0` | `ladw50k` | 49,994 | 20.8 MB ring | not gated here | count ladder 50k (ladw50k); no mip2d key (see its re-key row) |
| `Rotrud_10s_59k_20261208_v0.3.3` | `sr67_16` | 59,471 | 22.9 MB ring | not gated here | sr67_16 pruned/cut; no mip2d key (see its re-key row) |
| `Rotrud_10s_59k_20261208_v0.3.4` | `sr67_32` | 59,269 | 22.9 MB ring | not gated here | sr67_32 pruned/cut; no mip2d key (see its re-key row) |
| `Rotrud_10s_67k_20261208_v0.3.10` | `sr67_02` | 67,056 | 24.2 MB ring | not gated here | sr67_02 in GEO's DSLV region-floor order; no mip2d key (see its re-key row) |
| `Rotrud_10s_67k_20261208_v0.3.11` | `sr67_02` | 67,056 | 24.2 MB ring | not gated here | sr67_02 in the cf order (fade order checked 256/256); no mip2d key (see its re-key row) |
| `Rotrud_10s_67k_20261208_v0.3.5` | `sr67_64` | 67,065 | 24.0 MB ring | not gated here | sr67_64 (scale-reg 6.4); no mip2d key (see its re-key row) |
| `Rotrud_10s_67k_20261208_v0.3.6` | `sr67_02s1` | 67,055 | 23.9 MB ring | not gated here | sr67_02s1 (seed 1 of sr67_02); od3 1.438; no mip2d key (see its re-key row) |
| `Rotrud_10s_67k_20261208_v0.3.7` | `sr67_02sw` | 67,049 | 22.9 MB ring | not gated here | sr67_02sw; od3 1.451; no mip2d key (see its re-key row) |
| `Rotrud_10s_67k_20261208_v0.3.8` | `sr67_02r` | 67,047 | 22.5 MB ring | not gated here | sr67_02r; no mip2d key (see its re-key row) |
| `Rotrud_10s_67k_20261208_v0.3.9` | `sr67_02n` | 67,056 | 23.9 MB ring | not gated here | sr67_02 re-packed with the hair de-roll (DEROLL=1 dirsmooth): flips >30 deg 1740 -> 5, >90 deg 408 -> 0; mip2d 0.1 |
| `Rotrud_10s_67k_20261208_v0.5.1` | `sr67f_32` | 67,047 | 24.0 MB ring | not gated here | sr67f_32; no mip2d key (see its re-key row) |
| `Rotrud_10s_67k_20261208_v0.7.0` | `mty67_02` | 67,055 | 24.0 MB ring | not gated here | mty67_02 (E2E reference); no mip2d key (see its re-key row) |
| `Rotrud_10s_30k_20261208_v0.9.2` | `lad30k_tch` | 29,888 | 15.0 MB ring | FAIL (E2E ff31d65b8: audit nose 2 m -0.08, vs x2b -0.13/-0.41/-0.53 dB at 1/2/3 m, close-up + hem FAIL; plain _slots prep, hair jitter) - do not ship | A3: PC CUDA resume of ladc30k_src@31753 to step 66560 (scale-reg 0.2, hem hold, refine to 0.6, region-w face/eyes/mouth 2, region-recycle 0.02); packed at IT=66560, pack gate PASS; mip2d 0.1 |
