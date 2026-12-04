# character-4d-splat - the per-stage commands and the manifest

Every line below was copied from a script's usage / argparse or a recorded run (source in the last column). `<...>` and
`$X` are filled from the manifest (s1); `char4d.py plan` does that and prints them in order. Nothing here runs a job.

Variables: `$D` = `<editor checkout>/Saved/RotrudSplat` (capture runs `$D/<run>`); `$RV` = `$D/.venv/bin/python`;
`$PY` = `~/.venvs/own-trainer/bin/python`; `$BC` = `~/.venvs/b4dcodec/bin/python`; `$OT` = `<checkout>/Scripts/own_trainer`;
`$SR` = `<checkout>/Scripts/rotrud_splat`; `$W` = the character's trainer work dir; `$RB` / `$PB` = the base take's run / H
prep; `$RT_i` / `$PT_i` = the joint takes'; `$RS` / `$PS` / `$SEQ` = a scene's run / H prep / UE sequence.

## 1. The manifest (`char4d.py template` prints it)

```json
{
  "schema": 1,
  "character": "Name",
  "displayName": "Name, the 4D splat set",
  "level": "/Game/Aachen/Maps/L_Char_Name",
  "actorClass": "BP_Name_Scene",
  "heightM": 1.70,
  "skeleton": "metahuman_base_skel",
  "editorRoot": "/Users/zaubar-render/UnrealEngineProjects/AachenUnreal",
  "work": "/Users/zaubar-render/RotrudSplatStore/char4d/Name",
  "initPly": null,
  "vbonesStrips": null,
  "baseTake": "talk1",
  "jointTakes": ["rom", "idle", "talk2"],
  "takes": {
    "talk1": {"sequence": "/Game/Aachen/Scenes/<Scene>/Sequences/SQ_Name_Talk1", "frames": "14-2789:5", "rest": 194,
              "budget": 15000, "gateFrames": "14:554:40"},
    "rom":   {"sequence": "...", "frames": "0-1500:5", "rest": 0, "budget": 15000, "gateFrames": null},
    "idle":  {"sequence": "...", "frames": "30-330:3", "rest": 30, "budget": 15000, "gateFrames": null},
    "talk2": {"sequence": "...", "frames": "2-3164:6", "rest": 1970, "budget": 15000, "gateFrames": null}
  },
  "scenes": [
    {"id": "welcome", "take": "welcome", "sizes": ["300k", "50k"], "ref": null}
  ]
}
```

**Schema 2** (`char4d.py template`; `--v1` prints the schema-1 one; doc 128 s3.1, doc 130 W1-01) adds:

```json
  "tiers": {"welcome": "T", "speech": "K", "walk": "R"},
  "kSegments": {"speech": ["170-227:3"]},
  "regionMap": "Data/splat/regions/metahuman_base_skel.json",
  "machines": {"default": "mini", "hosts": {"mini": {"ssh": "aachen-mini", "repo": "/Users/zaubar-render/UnrealEngineProjects/AachenUnreal"},
               "pc": {"ssh": "zaubar-win", "repo": "C:/AachenUnreal", "oracleCap": "<the PC's cap dir>"}},
               "accelerators": {"oracles": ["pc"]}}
```

- `tiers` per scene id (missing = T). T: S4-S8 + S10-S11 per scene. R: R1 (PF2 canon + its 50k cut + prefix order), R2
  (face basis, not built: prints only), R3 (bones-only pass -> palette -> LBS-only stream -> one `web_clip_package`). K: K1
  writes `<work>/K/<scene>_<seg>.flags.env` and runs the X11 driver (`probes/fast10/x11_run.sh`, doc 125 s18) on ONE machine;
  K2-K4 are gates on its oracles / keys / post-codec frames. R and K takes skip S1-S2 (their capture is R3's / K1's).
- `kSegments`: take frames `first-last:step` inside the take; a K scene needs at least one.
- `takes.<t>.motionCache` + `kBase` (scene or take): the K driver's motion cache / base capture; without them K1 is BLOCKED
  (x11_run.sh still reads Rotrud's `s12_14_2789` cache - de-Rotrud W1-02).
- `scenes[].web`: an animation's published package inputs (`{50k|300k: {set, stream}, impostor}`) used by S11 as they are;
  `webHeight` the package height (Rotrud: 1.694; her capture `heightM` is 1.609).
- `machines.default` = where `run` goes; the other hosts are accelerators for K's oracles only (`run --farm`).

- `takes.<t>.frames` = `first-last:step` of the capture plan (the shot step; train every 4th shot frame rotated by 4,
  test views every 2nd). `rest` = a TRAIN frame with a neutral, open pose (it is the canon's rest pose); `gateFrames` =
  `a:b:c` over held-out frames (`c` a multiple of 2 x step; ~20-25 frames). A scene's take is listed in `takes` too.
- `run` names default to `<character>_<take>_L3`, character jsons to `<character>_<take>` (S0), H preps to
  `$D/_show/port/lbs_port_<character>_<take>h`. Override with `"run"`, `"prep"` (the C prep) and `"hprep"` (the H prep the trainer reads) per take when they exist already.
- `initPly` = the 50k rest set the base take's prep starts from (S2 gap 1); `vbonesStrips` = the gown's strap rows (S2 gap 2).
- `scenes[].ref` = the previous production set dir `@iter` of that scene (the band's REF), null for a new character.

## 2. The commands

| Stage | Command (in order) | Source | Branch |
|---|---|---|---|
| S0 | `Scripts/rotrud_splat/characters/<c>_<t>.json`: `{"schema":1, "base":"rotrud", "name":"<c>_<t>", "displayName", "level", "actorClass", "sequence", "heightM", "heightSource", "audio": null}` then `python3 rsplat.py characters` | `characters/seneca_bgidle.json`, `character.py` (REQUIRED, inherited presets scaled by heightM) | dev |
| S1 plan | `python3 rsplat.py plan --name <run> --character <c>_<t> --preset dyn --frames <frames> --size 1080 --ss 2 --warm 300 --settle 16 --lead 15` | `show_sets/captures.sh` `plan()` | dev |
| S1 bones | `python3 rsplat.py capture --name <run> --bones-only --record-cloth --budget 3600 --lock-wait 600` | `captures.sh` `shoot()` | dev |
| S1 shot | `python3 rsplat.py capture --name <run> --record-hair --record-cloth --redo --train-every 4 --train-rotate 4 --test-every 2 --hrshot aurabench --lights '<L3>' --budget <budget> --lock-wait 600 --train-include <rest>` | `captures.sh` `shoot()` + `s17L3)` case; `--train-include` from rsplat argparse | dev |
| S1 gate | `python3 rsplat.py stutter --name <run>` (needs `STUTTER PASS`) + the pose check: `python3 -c "...pose_off_cm... sys.exit(1 if (not o or max(o) > 0.02) else 0)"` | `captures.sh` `verify()` | dev |
| S2 datasets | `seq <first> <step> <last> \| xargs -P 6 -n 1 sh -c "cd $SR && $RV dataset.py $D/<run> --frame \$0 --light"` then `touch $D/<run>/.datasets_done` | `show_sets/az_post.sh` | dev |
| S2 gown | `(cd $SR && $RV vbones.py $D/<run> <rest> $D/<run>/vbones_strips_b.json --clusters 64 --frames <first>:<last+1>:<step> --component OutfitCloth --strips <vbonesStrips> --seg-rows 4)` | `show_sets/mac_prep_h.sh` step 2 | dev - **strips not verified** for a new garment |
| S2 prep | `(cd $SR && $RV lbstrain.py prep $D/<run> seqL15 <prep> --rest <rest> --every <4 x step> --init-ply <initPly> --vbones $D/<run>/vbones_strips_b.json --seed-strips 6)` | `mac_prep_h.sh` step 3 | dev - **initPly source not verified** (s3 below) |
| S2 H prep | `zsh $OT/probes/make_hprep.sh $D/<run> <prep> <prep>h` then `$RV $SR/probes/show_sets/hprep_regions.py <prep> <prep>h` | `mac_prep_h.sh` (HPREP) | dev |
| S3 A1 | `cd $OT; OWN_TRAINER_CACHE_GB=10 BASE_GROW=score P1_EXTRA="--opa-reset 3000" zsh probes/az_base_mac.sh $PB $RB $W/MD` (1,218 s) | doc 37 s77 A1 | dev |
| S3 A2 | per joint take: `$PY probes/warm_base.py $W/MD/set@15000 $RB $PT_i $RT_i $W/map_<t> --src-prep $PB --save-map $W/map_<t>.npz` (~20 s) | doc 37 s77 A2 | dev |
| S3 A3 | `$PY -u train4d.py $PB $W/MD/set/canon_15000.ply $W/MJ --owners none --resume $W/MD/set/ --resume-iter 15000 --steps <6000 x takes> --patch 1080 --k 16 --refine-every 1000000 --lr-set P=2.1376e-5,B=P,C=1e-2,Cc=1e-2,Bc=2e-3,Bo=1e-2,dc=2.5e-3,w=0 --scale-reg 0.05 --smooth 0.01 --seed 0 --device mps --fused-update 2 --compile 1 --compile-loss 1 --cache-pictures 2 --patch-early 540 --patch-early-until 0.5 --joint $PT_1::$W/map_<t1>.npz,...` (24k for 4 takes, 1,445 s); then `cp $PB/palette.bin $W/MJ/` + lbs.json's `aachen_train` / `rest` from `$PB/lbs.json` | doc 37 s77 A3, `s73/runMJ4.sh` (the lbs.json one-liner) | dev |
| S3 A4 | `$PY probes/eye_weights.py $W/MJ@24000 $RB $W/MJe` (seconds; `--radius 0.0125 --target 0.6` defaults) | doc 37 s77 A4 | dev |
| S3 gate | `WG_RULES=device $PY probes/window_gate.py $PB $RB $W/wg_base.json --frames <gateFrames> --cpu MJe=$W/MJe/@24000` | `s73/runMJ4.sh` (gate12) | dev |
| S4 B1 | `$PY probes/warm_base.py $W/MJe@24000 $RB $PS $RS $W/<scene>/warm --src-prep $PB --mean-row` | doc 37 s77 B1 | dev |
| S4 B2 | `OWN_TRAINER_CACHE_GB=10 SRC_PREP=$PB WARM_EXTRA="--lr-set P=2.1376e-5,B=P,C=1e-2,Cc=1e-2,Bc=2e-3,Bo=1e-2,dc=2.5e-3 --patch-early 540 --patch-early-until 0.5 --prune-pup 0.6 --pup-views 64 --pup-k 1 --grow-all-to 300000 --pup-protect-owners ^Face/FACIAL_.*(EyeParallel\|Eyelid\|Eyesack\|Lip\|Jaw\|Mouth\|Teeth\|Tongue)" zsh probes/az_warm_mac.sh $W/MJe@24000 $RB $PS $RS $W/<scene> --steps 20000 --out-iter 15000 --device mps` (B1's `warm/canon_0.ply` exists, so the script skips its own warm_base) | doc 37 s77 B2, `s76/runEM2.sh` | dev |
| S5 B3 | `OWN_TRAINER_CACHE_GB=10 OD_EXTRA="--od-protect mouth,eyes --color-excess 1.0 --od-target 60 --od-w 0.0013" zsh probes/make_pruned_od.sh $W/<scene>/set $PS $RS $SEQ $W/<scene>F --iter 15000 --keep 300000` (env `SR`, `VP` = the cull / pack checkout + venv) | doc 37 s77 B3 | dev |
| S5 fill | `$RV $SR/probes/overdraw/overdraw.py $W/<scene>F/setc5/canon_5000.ply --dist 40` → `frags_per_px` <= 58.5 | doc 37 s77 C, `s76/runEM2.sh` (numpy only; the run used show-sets' venv) | dev |
| S5 band | `WG_RULES=device $PY probes/window_gate.py $PS $RS $W/wg_<scene>.json --frames <gateFrames> --cpu NEW=$W/<scene>F/setc5/@5000 [REF=<ref>]` | doc 37 s77 C | dev |
| S6 50k | `OD_EXTRA="--od-protect mouth,eyes --color-excess 1.0" zsh probes/make_pruned_od.sh $W/<scene>/set $PS $RS $SEQ $W/<scene>F50 --iter 15000 --keep 50000 --k 16 --device mps --check-frame <rest>` (no od target → the 200-step calibration smoke runs) | `show_sets/az_mac.sh` `f50()` | dev |
| S7 score | `$PY -u $SR/probes/continuous_lod/clod.py score <SF>/setc5@5000 <out>/scores.npz --prep $PS` (~1 min 50k, 4-5 min 300k) | `continuous_lod/score_az50k.sh` | dev |
| S7 elim | `$PY -u clod.py elim <SF>/setc5@5000 <out>/elim.npz --prep $PS` (~3 min 50k, ~12 min 300k) | `score_az50k.sh` | dev |
| S7 tiers | `$PY -u clod.py tiers <SF>/setc5@5000 <out>/scores.npz <out>/tiers --prep $PS --gslbs <SF>/set.gslbs --order elim --elim <out>/elim.npz` | `score_az50k.sh` | dev |
| S7 device set | `$PY $SR/gslbs_cluster.py <SF>/set.gslbs <out>/<id>_clod.gslbs <the args of tiers.json "cluster_cmd" after "<out.gslbs> ">` (`--prefix N.. --prefix-idx <kept .npy..> --prefix-score prefix_score.npy`) | `score_az50k.sh` | dev |
| S7 web set | `$PY $SR/web/stream4d/web_pack.py lod <SF>/set.gslbs <out>/<id>_clod.gsweb --score <out>/tiers/prefix_score.npy --counts <tiers.json counts>` | `score_az50k.sh` | dev |
| S8 baked | per scene and size on the `_clod` set: `$BC $SR/probes/baked4d/pack_baked.py <out7>/<id>_clod.gslbs <SF>/setc5/palette.bin <SF>/setc5/lbs.json $W/Baked4D/<asset>.gsb4d --zstd` (300k: 76 s; the .gsb4d is temporary but feeds S11) | pack_baked usage, doc 78 s5 | dev |
| S8 verify | `$BC pack_baked.py --verify <same four paths>` | pack_baked usage | dev |
| S8 Codec 3 | `$BC $SR/codec/b4dp.py $W/Baked4D/<asset>.gsb4d $W/Baked4D/<asset>.b4dp` (the device's one-stream compact palette; AZ4c) | b4dp.py usage, doc 65 s8 | dev |
| S8 GSLBZ | `$BC $SR/codec/gslbs_pack.py pack <out7>/<id>_clod.gslbs $W/Baked4D/<asset>.gslbz` + `gslbs_pack_gate.py` >= 50 dB (device import: bench BF3 pending) | doc 78 s2-s3, docs/androidxr/76 | dev |
| S8 Codec 1 (retired) | `$BC $SR/codec/b4dc.py encode <out>/<asset>.gsb4d <out>/<asset>.b4dc --gslbs <SF>/set.gslbs --pred lbs --pstep 0.2 --cabs 1.5` (300k: 3:21, ~434 MB) | `codec/README.md` "the chosen variant", doc 73 s8.84 | dev |
| S9 atlas | `$PY $SR/impostor/bake_animations.py <out dir> [--only <anim>] [--map <variant map>]` - **Rotrud's five animations hard-coded** (`ANIMS`, `CLOCK`): generalise first | `bake_animations.py` usage | dev |
| S9 UE prep | `$PY $SR/impostor/ue_prep.py <atlas without extension> <out dir> --take-fps 60 --seq-start <the clock sequence's playback start frame>` | ue_prep argparse | dev |
| S9 UE import | `UnrealEditor-Cmd AachenUnreal.uproject -run=pythonscript -DisablePlugins=ModelContextProtocol -unattended -script="Scripts/rotrud_splat/impostor/ue_import.py --ue <prep dir>/<name>_ue.json --exit"` (then `--check`); asset folder is Rotrud's | ue_import usage | dev |
| S10 variant | `ADDV_SRC=<abs .gslbs> ADDV_ASSET=/Game/.../<Name> ADDV_MAP=<cook map> ADDV_OUT=<json> UnrealEditor-Cmd <proj> -run=pythonscript -script="Scripts/rotrud_splat/ue_add_variant.py" -DisablePlugins=ModelContextProtocol -unattended -nullrhi` (editor CLOSED) | `ue_add_variant.py` usage | dev |
| S10 catalog | `python3 az_variant_map.py record <ue_add_variant.json>`, `... scenes <in scenes.json> <out scenes.json>`, `python3 Scripts/androidxr/sync_builtin_splats.py <scenes.json> [--check]` - **Rotrud's map and built-in scene ids** | their usage | dev |
| S10 gates | `python3 Scripts/androidxr/console_names_gate.py`, `self_add_gate.py`, `crowd_place_gate.py` (exit 0 = clean; cook_rotrud2.sh runs the crowd gate itself) | their usage | dev |
| S10 cook | `bash Scripts/androidxr/cook_rotrud2.sh` (editor CLOSED; archives the release) - Rotrud's cook copy | its header, doc 41 | dev |
| S10 deploy | `aura_release.py deploy <id> [--smoke]`; sidecars: `aura_release.py baked4d publish [--sidecars F]` | aura_release usage | dev / **aura-asset-feed** |
| S11 web | `$BC $SR/web/stream4d/arcanum_character_packages.py $W/packages.json $W/arcanum` (the config: per animation `{50k|300k: {set: <_clod.gslbs>, stream: <S8 .gsb4d>}, impostor: <S9 json>}`; per package: N_eff truncation, frozen owners, chunked palette, tiered static, AVIF impostor, 300k `set.gslbzt`) | doc 77 s8, doc 78 s17 | dev |
| S11 check | dogfood's splat harness + `ttv.mjs` (20 Mbit): visible <= 1 s, moving <= 5 s at 10 m; `demo/serve_demo.sh` for a side-by-side | doc 84 s8 | dev |
| S11 Arcanum | import button on a character added under Cast (`fig_...`); `manifest.json` route palette | dogfood #11718-#11723 | staging |
| S12 PF2 | `$PY -u train4d.py $PB $W/MJe/canon_<steps>.ply $W/PF2 --resume $W/MJe/ --resume-iter <steps> --steps 5000 --residual off --prune-pup 0.497627 --pup-protect-owners '<eyes+mouth>' --od-protect mouth,eyes --joint <S3's maps>` (436 s; the rest of the rates as doc 80's PF2 row) | doc 80 s2.2 | dev (rates NOT VERIFIED) |
| S12 cut | `clod.py score $W/PF2@5000 ...` then `probes/set_cut.py $W/PF2@5000 <scores.npz> 50000 $W/PF2c50` (the 50k is CUT, doc 71 s8 F2), then S7 on it | set_cut usage | dev |
| S12 clips | per animation: `rsplat.py capture --bones-only --record-cloth` -> `anim_clip.py palette $W/PF2c50 $RB <anim run> <out> [--hair-record]` -> `pack_baked.py --lbs-only <PF2c50_clod.gslbs> <out>/palette.bin <out>/lbs.json <clip>.gsb4d` | doc 71 s7, doc 84 s1 | dev |
| S12 package | `$BC $SR/web/stream4d/web_clip_package.py <PF2c50_clod.gslbs> <out> --clip <id>:<Name>:<clip .gsb4d> ... --tier-major` (Rotrud: `demo/build_pf2_clips.sh`, 11.5 MB / 4 clips) | doc 84 s1, s7 | dev |
| S0r | `python3 -c "...every region has >= 1 bone..." <regionMap>` (schema 2 with `regionMap`) | doc 130 W1-03 (map format: `{regions: {...}}` or flat; check again when W1-03 lands) | `claude/w1-region-temporal` |
| R1 | S12's PF2 line, `clod.py score $W/PF2@5000`, `set_cut.py $W/PF2/@5000 ... 50000 $W/PF2c50` (set_cut joins `<dir>` + `lbs.json`: the dir ends in `/`; S12's `PF2@5000` lacks it), **NOT VERIFIED** cull + pack of PF2c50 (BLOCKED), then S7's four lines on `PF2c50/setc5@0` | doc 80 s2.2, `demo/build_pf2_clips.sh` | dev |
| R2 | prints only: the rig-curve face basis is W2-01 | doc 128 M2 | - |
| R3 | per R scene: `rsplat.py plan --name <c>_<scene>_bo ...` + `capture --bones-only --record-cloth --record-hair`, `anim_clip.py palette $W/PF2c50 $RB $D/<run> $W/clips/<scene> --hair-record`, `pack_baked.py ... --zstd --lbs-only`; then ONE `web_clip_package.py ... --clip <scene>:<Name>:<.gsb4d> ... --id <c>-tonce --tier-major` | doc 71 s7, doc 84 s1 / s7 | dev |
| K1 | per K segment: `<work>/K/<scene>_<seg>.flags.env` (x11_flags_x4hold.env's candidate A, `FRAMES` = the segment, `QGATE=0`; `--farm` adds `ORACLE_REMOTE` / `_CAP`), then `TOP=<work>/K/<scene>_<seg> RESUME=<0|1> BASE=<kBase> MAN=<motionCache> zsh probes/fast10/x11_run.sh <flags>` - **MAN is not read from the env yet** (BLOCKED for any take but Rotrud's s12) | doc 125 s18 | dev |
| K2-K4 | gates on the driver's run dir: `work/base/oracle/f*.ply` = frames, `stamps.tsv` has `refine end`, `work/postcodec/f*.ply` = frames, then `x11.py report <top>` | doc 125 s18 | dev |

## 3. Not verified - what a new character still needs

1. **S2 `initPly`** (the 50k rest set): LichtFeld made Rotrud's on Windows (`lfrest/b118_<t>_R50b.ply`). The Mac source is
   now S2a, the own static trainer (`train.py --fast-static 1`, doc 79 N33, 22 s on the MacBook; doc 81 base-fast). Caveat
   measured: the RECIPE from that start loses the welcome mouth -0.36 / -0.58 dB vs a LichtFeld start (doc 81 F4) - a
   speaking hero still wants the LichtFeld start when the Windows PC is up; a crowd / far character takes the own start.
2. **S2 `--strips`** (her belt's strap rows) and **S1 L3's light labels** (lights of `L_RotrudXR2_Creator`).
3. **S9-S10 Rotrud-bound code**: `bake_animations.py` ANIMS / CLOCK, `az_variant_map.py` (map, UE folder, sequences),
   `AuraScenes.cpp` built-ins (`sync_builtin_splats.py`'s BUILTIN set), `ue_import.py`'s asset folder, `cook_rotrud2.sh`'s cook
   copy. A second character on the device = a per-character variant map + scenes rows + its asset folder - a design step.
4. **S1 ROM**: `rom_plan.py <out plan.json>` + `rom_capture_seq.py` build Rotrud's ROM sequence (her face anims, MySlate_43's
   calm window); a new character's ROM sequence is not verified.
5. **Times** of S2 (datasets, prep) and the cook were not in the docs read; S6 = 216 s (doc 80 s1); the per-stage times
   above are Rotrud's.
