---
name: metahuman-character
description: "Add a new MetaHuman - a Tripo head and its own hair - and bring it to the Android (Aura) Preview the way Rotrud 2 got there, without her mistakes, through one tool - the editor menu Tools > MetaHuman Character (New Character, New Cast, the Character Board with its review) or Scripts/mh_character/mhc.py (new, run, plan, gates, audit, sign, serve, cast, doctor) - 22 fingerprinted stages P0-P10 whose 227 gates are keyed to her lessons, the never-again table, the stops (go words, one bind click, coordination, the review) and the traps that stay. Use when asked to add a new MetaHuman, character or NPC, to make many MetaHumans or a batch (a cast), to give a character Rotrud 2's Android form, to run, resume, review or approve a character, to read a failed gate or a waiting run, after an Assemble of a non-Rotrud character, or how to do the next one the same way. Runbook docs/metahuman/32. · v2026-12-11 11:20"
---

# MetaHuman Character: a Tripo head and its own hair → the Android Preview, by one button

Runbook - the menu, the dialogs, the board and the review, cast mode, the stage table, the gates, what re-runs when,
coordination, the stops, the traps: [docs/metahuman/32](../../../docs/metahuman/32-metahuman-character-pipeline.md).
Every rule, gate and invariant: [33](../../../docs/metahuman/33-metahuman-character-gates.md) (generated). Every Rotrud 2
lesson: [31](../../../docs/metahuman/31-metahuman-lessons-registry.md). Method:
[30](../../../docs/metahuman/30-many-metahumans-methodology.md). The night run's state:
[34](../../../docs/metahuman/34-metahuman-character-night-run-2026-11-02.md). Code:
[Scripts/mh_character/README.md](../../../Scripts/mh_character/README.md).
The 2D-image entry is character-from-image (`Scripts/chargen/chargen.py chain run <Name> --image <file>`: its S6 calls `mhc new --head-source tripo --hair none -- --texture-size 8192`, then `mhc run`).

## The one button

`Tools > MetaHuman Character > New Character…` - the head file, its hair, your go in your own words, OK. The run starts
detached (it outlives an editor restart), shows a progress window, and ends with a notification and a review sheet on
the Character Board (http://127.0.0.1:8781/). `New Cast (Batch)…` does a folder of heads (P0 for every head first). The
same from a shell (`/opt/homebrew/bin/python3.13`; `python3` has no numpy):

```bash
mhc() { /opt/homebrew/bin/python3.13 Scripts/mh_character/mhc.py "$@"; }   # a function: zsh does not word-split a variable
mhc doctor                                     # no FAIL first: Blender 5.2, disk, RAM, one editor, lease, Epic login, Houdini
mhc new <Name> --head <file> --head-source tripo --hair creator:<item> --go-words "<YYYY-MM-DD> operator: <your words>"
mhc plan <Name>                                # what would run, the NA reasons, estimates - writes nothing
mhc run <Name> --to P9 --progress [--coordinated "<YYYY-MM-DD HH:MM> <who acked> until HH:MM"]   # resume = the same line
mhc serve                                      # the board; the sheet at /c/<Name> - Approve / Flag / Waive
mhc sign <Name> --item review --verdict approve|flag --words "<YYYY-MM-DD> operator: ..."
mhc gates <Name> [--offline] ; mhc audit <Name> ; mhc guard --rotrud     # read-only
mhc lessons --stage P5                         # a stage's never-again list, before working in it
mhc cast new <Cast> --dir <heads> --go-words "..." ; mhc cast run <Cast> --until 06:00 --progress
```

Exit codes: 0 done · 1 infrastructure / NOT BUILT · 2 a gate or an option · 3 waiting · 4 editor down or busy · 130 / 143
interrupted / killed. Judge by the record and the artefacts, never by the exit code alone.

## The stages (what each runs, its gates, its time: doc 32 §5)

P0 intake QC → P1a From Mesh to the composite → P1q template-UV map QC + repair → P2h the character's own hair → P1b
build #1 → [P2o outfit · P2j jewellery · P2w wear → P3a dressed Assemble] → P3r after-Assemble refresh → P4l `L_Char_<N>`
from the hall set → P4f the fork `BP_<N>_Scene` → P4a the face AnimBP (Slot + `UAuraFaceAnimInstance`) → P4t the take →
P5 the device port (her form by the delta rule) → P7h / P7w device hair / wardrobe → P6p look pairs → P6f fits → P8 Mac
budget → P9 the sheet → review → P10 batch cook preparation. A done stage stays done until what it was made from moves:
an Assemble re-runs P3r and every stage after P4l, never P4l or anything before P3.

## Reading what the tool says

- **Verdicts** `PASS FAIL WARN NA BLIND WAIVED STALE NOTBUILT`; **severities** H hard (the stage stops, exit 2), W warn
  (the run goes on), B blind (device-only: listed on every sheet), **R review-blocking** (the character reaches the
  preview; Approve and P10 refuse until fixed or WAIVED with dated words).
- **A FAIL block** names the gate, its lessons, what was read, observed vs expected, why, the **fix** line and the
  evidence: fix the cause, run the fix line, then the same `mhc run` - it resumes there. Never loosen a gate to get a head
  through; the head goes back to the source.
- **WAITING (exit 3)** says what it needs: your dated words (GO stages P2h `groom`, P2o `outfit`), the one bind click for
  a new Houdini groom ("Create Binding on GB_Hair_<N> in the Groom editor, then Continue"), a peer's ack for a restart or
  a level switch (`Saved/MHCharacter/_coordination.json`: message the peer, then the same command with `--coordinated`),
  the editor on the character's level, or the editor closed (P10).
- **NOT BUILT** is never PASS: the Approve form asks you to acknowledge the hard ones.
- **A run without `--to` ends at P10**, which refuses a character not yet approved (G10-14, exit 2): give `--to P9`
  until the Approve (`mhc refresh <N> --to P9` after a hand Assemble).
- **Loud in four channels**, all automatic: the terminal block, the progress window turning red (orange = waiting), a
  macOS notification, the board / sheet cell. A sheet is never green while one hard gate is red (G9-12).

**A new symptom = a registry record + a rule / gate + `mhc regress` over every character, never a hand fix.** The record
goes into `rules/lessons.json`, the row into `rules/catalogue.json` (with a dated origin), doc 33 is regenerated
(`python3.13 Scripts/mh_character/mhc_catalogue.py md`), then `mhc regress --all` shows no regression.

## The never-again table

What bit Rotrud 2, and what makes it impossible to repeat silently. "Rule" is applied automatically; the gates fail
loudly in the stage named first; the later gates are tripwires that catch it again if something downstream undoes the
rule. (The night run's DESIGN.md section E, verbatim; the same rows in doc 33.)

| # | Rotrud 2's failure (where it surfaced) | root cause (lesson ids) | rule | gates: first catch -> tripwires |
|---|---|---|---|---|
| N1 | **hair bald on Android** (Aura Preview, device) | strands never draw on mobile; LODSync drives the groom to LOD 0 = strands; the Creator's Optimized build deletes card LODs (hair-strands-never-draw-on-android, hair-lodsync-drives-groom-to-strands-lod, hair-creator-build-strips-card-lods) | R2-01, R5-13 | G2-H02, G2-H03, G2-H08 -> G3-05, G5-14, G8-02, **G9-01** (pixel bald test) |
| N2 | **hair wrong** - grey, blurred, too bright, bake carved 83 % (desktop pair) | card material usage flag only in memory; sampler default texture; atlases stream at 512; bake from the LIBRARY cards while the Assemble re-fits them (hair-cards-material-usage-flag-saved, process-material-sampler-default-texture-mismatch, hair-device-hair-textures-never-stream, hair-assemble-refits-card-meshes) | R2-02, R2-03, R7-01..R7-04 | G2-H05, G2-H06, G2-H09 -> G7-H01, G7-H02, G7-H06, G9-10 |
| N3 | **hair dead / too costly on the device** | solver off per Android profile; `r.HairStrands.Simulation=0` carried to every level; Niagara solver ~10 ms GT (hair-engine-solver-off-on-android, hair-p5-solver-cvar-follows-hair-route, hair-device-groom-solver-costs-10ms) | R5-14, R2-12, R7-08 | G2-H07, G2-H13 -> G5-15, G7-H10, G8-01 |
| N4 | **teeth light-baked, stained, glowing, black outlines** (client tickets 10-10 .. 10-12) | a look / AO bake with the mouth closed; no SSS on mobile; teeth master's root pins inert (teeth-no-light-or-ao-in-base-colour, teeth-crown-side-walls-device-master, teeth-master-material-attributes-reroutes, teeth-tint-acts-3x) | R5-11, R6-04 | G5-11 -> G6-F04, **G9-02** |
| N5 | **teeth / lips without depth** (no lip shadow) | the lip shadow is driven by UAuraFaceAnimInstance - absent when the face ABP is not re-parented (teeth-lip-gap-shadow-per-frame, mouth-face-abp-aura-anim-parent) | R4-02 | G4-A02 -> G4-M01, G8-08 |
| N6 | **the eyelid line** (device only; invisible on the Mac) | Android cannot read the tangent-recompute colour mask; LOD >= 21,845 vertices not skin-cached (eyes-eyelid-line-tangent-recompute-mask, eyes-lids-prove-on-device-not-preview) | R5-04 | G5-04, G5-05, G5-06 -> **G9-09 BLIND** (on every sheet), G10-13 |
| N7 | **mitten hands** (Android) | Creator writes MinLOD Mobile 3, every Assemble writes it again (intake-creator-minlod-mobile-3, intake-assemble-rewrites-build-folder) | R5-01, R3-02 | G5-01 -> **GA-08**, G9-06 |
| N8 | **missing wrinkles, simplified skin** | Lookdev mobile gates; `Use Delta Maps` off in a lite skin; judged at a smile (face-skin-lookdev-mobile-gates, face-skin-lite-device-skin, face-skin-judge-wrinkles-at-frown) | R5-02, R5-06 | G5-02, G5-12 -> G9-07 |
| N9 | **white sclera** under the lid | eye occlusion reads SceneColor, draws nothing on ES3.1 (eyes-shell-occlusion-scenecolor-device-shell) | R5-09 | G5-09 -> **G9-03** |
| N10 | **lashes over the iris** | card lashes point forward; fixed curl vector; lid cut needs the anim instance; the drawn LOD's lash slot is 11 (eyes-lashes-card-curl-wpo-own-eye-centres, eyes-lashes-curl-follows-lid-skinned-normal, eyes-lashes-lid-cut-from-lid-joints, eyes-lashes-device-lash-on-every-drawn-lash-slot) | R5-08, R4-02 | G5-08, G4-A02 -> G8-08, **G9-04** |
| N11 | **brows invisible on Android** | brow grooms are strands; painted brows removed for the groom; `Use Baked Grooms` off (brows-device-brows-from-skin-not-groom, eyes-lashes-strands-never-draw-device-lash-instance, brows-painted-or-groom-not-both) | R1-03, R5-06, R5-13 | G1-Q07, G2-W06 -> G5-12, G5-14, **G9-05** |
| N12 | **light baked into the face** | the head's own texture carries light (Q); a look map learnt under one rig puts its direction into the albedo (intake-source-texture-baked-light, face-skin-device-bc-from-source, face-skin-view-dependent-light-never-in-albedo) | R6-01, R6-03 | **G0-11** (source), G1-Q09 -> G5-13, G6-F01, G6-L01, G9-08 |
| N13 | **source defects found days late** (lip lines, nose / chin strokes, neck specks, collar print) | strokes / specks in the source maps, both renderers (face-skin-source-normal-strokes, face-skin-source-bc-specks-collar, intake-source-maps-strokes-specks, intake-p0-source-qc-gate-not-built) | P0 / P1.q | **G0-12..G0-19**, **G1-Q01..Q11** |
| N14 | **level save serialises MIDs** | every save of a level with a MetaHuman writes its face MIDs (face-skin-level-save-serialises-face-mids, process-cook-level-save-serialises-metahuman-mids) | R10-01 | G4-S06 (counted) -> **G10-01** |
| N15 | **incremental cook: grey / checker materials on the device** | shader library of an incremental cook; never-stream; master default textures (process-cook-full-cook-only-incremental-drops-shaders, wardrobe-device-textures-never-stream, process-material-usage-flag-in-memory-only) | R10-02, R5-15, R5-21 | G5-20, G5-21, G9-10 -> **G10-03**, G10-07, G10-08, G10-13 BLIND |
| N16 | **sequence bindings lost in the cook copy** (audio, no animation) | bindings stored per level package; rebind needs exactly one match (process-cook-sequence-bindings-stored-per-level, process-layer-actor-assumes-one-metahuman-per-level) | R4-12, R10-03 | G4-T05, G4-T07, G5-19 -> **G10-02**, **G10-05** |
| N17 | **editor crashes on preview exit / Play stop** | layer restored in the same frame as the platform switch; kill with the preview on; stop right after a still (process-editor-preview-exit-layer-restore-same-frame, process-editor-never-kill-with-aura-preview-on, process-editor-play-stop-asserts) | runner invariants | GA-02, GA-04, G6-R03 |
| N18 | **stale desktop references** (every number off) | `--left-from` after any desktop change; device cvars leaked into a desktop capture (process-look-reference-dies-recapture-both-sides, process-layer-device-cvars-leak-into-desktop) | R6-02, R6-10 | **G6-R01** |
| N19 | **the take plays no face / the head sinks / snaps** | no Slot node; slot overwrites copy-pose; head curves at frame 0 (intake-face-abp-needs-slot-node, mouth-face-slot-replaces-copy-pose, mouth-head-curves-snap-frame-zero) | R4-02, R4-06, R4-07 | **G4-A01**, G4-T02, G4-T03, G4-T04 |
| N20 | **device form stale after an Assemble** (her recurring regression) | the Assemble rewrites the build folder; device copies do not follow (intake-assemble-rewrites-build-folder, intake-device-copies-do-not-follow-assemble, intake-scene-fork-not-reached-by-assemble) | R3-02 | **GA-08** (every command), G3-07, G3-08 |
| N21 | **Rotrud 2's numbers on another character** | the clone keeps her catchlight, corner normals, tints, strengths (D10) | R5-09, F2, F7 | G5-26 -> **G6-F00**, G6-F05, G9-12 |
| N22 | **a shared device master edited for one character changes all** | her LookBake masters are shared by every clone (skill metahuman-character, traps) | R5-21 | G6-F08 -> **G5-25** (Rotrud golden) |
| N23 | **the Assemble ends the editor** | a cards-only groom group (hair-every-group-strands-row-for-assemble) | R2-01 | **G2-H02** (before P3, hard) |
| N24 | **a male voice on a female character / take on the wrong skeleton** | profile looked up by label, class, then project default (king_voice/run.py:35-45); face anims on another face skeleton (mouth-face-anim-on-own-face-skeleton) | R4-05, R4-14 | G4-T01, G4-T08 |
| N25 | **(new) her build's Lookdev under every clone** | the shared device masters import HER Common (D13; face-skin-device-masters-depend-on-source-build) | R5-24 (deferred, WP25) | **G5-29** (W tonight) + **G5-31** (H: her Assemble makes every clone STALE) -> G5-25 |
| N26 | **(new) a P5 re-run drops the character's wardrobe rows** | `write_layer` replaces the class's whole row list (D14; wardrobe-mhc-p5-rewrite-drops-wardrobe-rows) | R5-23 | **G5-27**, G7-J01, G7-W01 |
| N27 | **(new) a new device-master parameter silently carries her place / light / tint** | the delta rule keeps every value her device copy changed as a "device setting" (process-p5-delta-rule-keeps-places-and-fits) | R5-25 | **G5-30**, G5-26 -> G6-F00 |
| N28 | **(new) a Tripo head's normals resolved to `full`** (the centre ridge on both renderers) | the `source` mode falls to `full` on a map-less head (face-skin-tripo-centre-ridge-normal-source) | R1-02 | **G0-10**, G1-07 |
| N29 | **(new) long hair rigid or solver-priced on the device** (a 'boa', or 71.9 -> 66.8 fps) | device hair that must move needs bones; the groom solver costs ~10 ms GT (hair-device-motion-through-bones, hair-device-groom-solver-costs-10ms) | R2-12, R7-08, R5-14 | G2-H13 -> **G7-H10** (review-blocking) -> G9-14, G10-14 |
| N30 | **(new) a job's environment aims the next `rotrud2_*` job at the wrong character** (or at her) | env outlives a job; an unset MH_PROFILE means Rotrud (process-editor-env-leaks-between-jobs, process-mh-profile-unset-means-rotrud) | E-02, E-08 | **G5-24**, GA-06 |
| N31 | **(new) taste decided by the tool** (hair swapped, teeth brightness, eye colour) | the hair is identity (hair-is-part-of-identity, hair-each-character-own-groom); T class is the operator's | R2-13, R9-02 | G2-H15 -> T items on the sheet -> G9-14 |

## Traps that stay

- **Rotrud 2 is the source, never a target**: `mhc run RotrudHeadWithoutLight` is refused; her assets, levels, manifest
  and layer keys are refused by every writer; `plan`, `audit` and `gates` only read her. Her own chain is the skill
  `metahuman-android-parity`.
- **One MetaHuman per device level** (G4-T07): the layer actor binds the first head, its sequence rebind needs one match,
  `aura.Mouth.*` are per-level console variables - two characters in one level wait for WP24's C++.
- **Long hair is rigid on the device and review-blocking** (G7-H10): `cards_rigid` with `r.HairStrands.Simulation=0`;
  `cards_sim` only with `device_hair_sim: on` and a measured price (~10 ms of game thread: 71.9 → 66.8 fps on Rotrud 2).
- **The G5-29 coupling**: P5's clones are made from her device instances, whose masters import her build's Lookdev.
  P5's step `own_masters` (WP25, `jobs/ue_device_masters.py`, coded 2026-11-03, editor-unproven) re-roots every chain onto
  the character's own Common (master copies in `<device>/Chain/`, equal shader statistics, overrides read back); until
  G5-29 reads PASS, G5-31 makes her next Assemble mark every character's P5..P9 STALE. Never edit a shared device master
  for one character: it changes all of them.
- **Houdini**: G2-H00 refuses a new style hair unless the licence on record outlives tomorrow - refused since 2026-11-02
  (the Apprentice licence on record expires 2026-11-03), and only one style preset exists (`crown_braids_gold`). Until it
  is renewed: a Creator stand-in (labelled on the sheet, G2-H15), our library hair, an adopted groom, the painted hair.
  An `mhg_adopt` hair published with its binding and item is taken as it is without Houdini (1e, 2026-11-03).
- **No device run** (operator, 2026-11-01): the BLIND items (G9-09 the eyelid line, G4-T11, G10-13 and every device-only
  lesson of the stages that ran) are printed on every sheet; P8 says only "Mac Play holds X / device bound Y-Z ms /
  device unconfirmed".
- **Coordinate**: P1a / P1b / P3a restart the shared editor, P3r / P4l / P4f / P4t / P7h switch its level (P2h / P2o /
  P6p / P8 only when they must); after any restart it stands on her startup map. The dialog's "may restart" box asks the
  other sessions - it is never an ack. While you work in the Creator yourself, `mhc watch <N> --notify-only`.
- **A P6f that records anything runs the P5 -> P6p -> P6f ring once more** (~2 h of capture: P5's inputs hold the fits) -
  plan `mhc run <N> --from P5 --to P9` after the first P6f; the output-based fix is open (doc 34 §7.1).
- **Plan the editor's memory**: it grows to 22-29 GB over a few Plays on a character level; GA-05 wants 8 GB free, P8 10 GB -
  restart it (nothing dirty first) rather than wait. P6p takes 30-45 min, P6f 50-70 min per pass (measured on ManTest).
- **The calibration take's frames may show nothing**: MySlate_12's open-mouth frame keeps the teeth behind the lips, its
  neutral frame has the lids low, and the fixed `mouth` views end inside the head when the take bows it - F-TEETH and the
  P9 tripwires fall back to the frame that shows the region (said in their notes); the capture plan is open (doc 34 §7.1).
