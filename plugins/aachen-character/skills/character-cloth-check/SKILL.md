---
name: character-cloth-check
description: "Check that a character's Chaos Cloth outfit holds up: the standing proof (mho stage proof, limits from the proof preset) under the held Aura Preview, the motion trials walk, run and sit through the trial proof presets, the cost on the Mac twin (stage measure), and a per-motion table with the operator deciding which failures are stated limitations. Use after mho dress/lab, when asked does the cloth hold up, cloth physics check, a walk or sit test of a gown, or before approving a character with an outfit. Building the cloth is the metahuman-outfit skill. · v2026-12-11 11:28"
---

# Character cloth check: standing proof + motion trials + cost

DRAFT 2026-12-07 - not yet run on a new character

Source: doc 35 s3.3. Tool: `Scripts/mh_outfit/mho.py` (stages `proof`, `measure`), runbook
[docs/metahuman/28](../../../docs/metahuman/28-metahuman-outfit-tool.md), skill [metahuman-outfit](../metahuman-outfit/SKILL.md).

## Limits (read from `Scripts/mh_outfit/stages/s_proof.py` LIMITS and `presets/proof/default.json`)
`stretch_edge_p99_max` 1.2 (the cloth as a whole), `stretch_max` 1.5 (longest moving edge), `hem_below_floor_cm` 2.0,
`rest_rms_cm` 1.0, `motion_rms_cm_min` 0.2, `non_finite_particles` 0, `frame_ms_max` 50. The preset states the live value: read it.
The proof is VOID in plain Play (16 fps): it needs the Aura Preview held, and it judges `valid`, `simulates`, `keeps_shape`.

## Steps
1. Standing proof (the gated one):
```bash
PY=/opt/homebrew/bin/python3.13
$PY Scripts/mh_outfit/probes/hold_local.py enter <Name> "<date> <words with: preview>"
$PY Scripts/mh_outfit/mho.py run <Name> --only proof --go proof --go-words "<date> <operator's words>" --end-play [--wearer <Character>]
$PY Scripts/mh_outfit/probes/hold_local.py exit <Name> "<date> <words with: preview>"
```
   Result: `Saved/MHOutfit/<Name>/` stage `proof` `result.json`. Re-judge offline: `$PY Scripts/mh_outfit/stages/s_proof.py <result.json> [<preset.json>]`.
2. Motion trials, one per motion, each its own invocation inside the same hold (they are trials: the run's preset is not changed):
```bash
$PY Scripts/mh_outfit/mho.py run <Name> --only proof --go proof --go-words "..." --trial --preset proof=walk   # also run, sit; settle = 2400-tick warm-up
```
   Presets in `Scripts/mh_outfit/presets/proof/`: `walk` (`A_OutfitLab_Walk`, motion 432 ticks), `run`, `sit` (`/Game/King/Anims/A_Sit_Down`), `settle`. Each says
   "TRIAL ... Not a preset to gate a run by". Stills inside a stride: `probes/motion_stills_local.py <Name> <preset> <tag> --go-words ... --hold-go ...`;
   particle trace: `MHO_PROOF_TRACE=<file>`.
3. Cost on the Mac twin: `$PY Scripts/mh_outfit/mho.py run <Name> --only measure --go measure --go-words "..."`. Refuses a run whose pairs differ by > 0.15 ms: look
   at `top` first. Device cost is an ESTIMATE (x4.31 at 1.9 GHz, x3.16 at Boost, +-30 %); no device run unless the operator asks.
4. Table per motion (stretch p99, longest edge, hem under floor in cm, motion rms) + the cost row, numbers read from each `result.json`, never from stills alone.
   One command runs steps 1-2 and writes it: `$PY Scripts/mh_outfit/proof_all.py <Name> --go-words "<date> <operator's words>" [--wearer <C>] [--hold-words "<date> <words with: preview>"]`
   -> `Saved/MHOutfit/<Name>/proof_all/{<motion>.result.json,table.md,table.json}`; `--dry` prints the four commands and tables the results on disk (test
   `Scripts/mh_outfit/tests/test_proof_all.py`). Standing PASS / FAIL on the standing limits + the job's verdict; walk / run / sit REPORTED against the same numbers
   (lead 2026-12-07). The cost row stays `--only measure` (step 3).

## TO BUILD
- ~~One command that runs standing + walk + run + sit in one hold and writes the table of step 4~~ BUILT 2026-12-07: `proof_all.py` (step 4); not yet run live.
- Motion limits: lead's ruling 2026-12-07 - the standing limits gate standing only, motion rows are REPORTED until one new character has been measured, then the lead sets motion limits from data. Was: a decision on whether the standing limits apply to motion. Doc 28 measured the walk at stretch 2.18 / longest edge 5.7 / hem 2.2 cm under the floor, run 1.97 / 5.2 / 2.9, sit 1.96 / 3.4 / 2.7
  against standing 1.112 / 1.27 / 0: a FAIL on the standing limits, unresolved. Until the operator decides, a failing motion is a
  stated limitation on the sheet or a stop - never silently dropped (`metahuman-outfit`: "Say that number; do not call a walk passed on stills").
- `wearer.animation` for a new wearer (registry) and a check that `A_OutfitLab_*` plays on the new body's skeleton: not verified.

## Pitfalls
- A timed run on a loaded machine is not a number; a proof at another frame rate proves another cloth (the job holds 72 Hz; `rate_off` is logged).
- Editor shared: tell the peer before Play or the Preview; never kill the editor with the Preview on.

## Report
The standing verdict, the motion table, cost row, which motions fail and the operator's decision (or "pending").
