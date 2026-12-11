---
name: character-from-zero
description: "Entry skill for a brand new character from a head file to the Aura and the 4D splat: it sequences the stages, names the skill that owns each one (metahuman-character mhc P0-P10, metahuman-groom, character-garment-handoff, metahuman-outfit, character-cloth-check, metahuman-jewellery, metahuman-voice, mocap-take-intake, metahuman-mocap, metahuman-android-parity, aura-ship, character-to-splat-handoff, character-4d-splat), lists where the operator's hands are needed, and keeps one rule: no stage starts while the previous gate is not PASS or WAIVED with dated words. Use when asked to make a new character from scratch, the next MetaHuman, or to run the whole character pipeline. · v2026-12-11 11:28"
---

# Character from zero: head file → Android Preview → 4D splat

DRAFT 2026-12-07 - not yet run on a new character

Owns no tool. Source: doc 35 (`docs/metahuman/35-character-pipeline-plan.md`) s2 stage table and s5 test. Install/know the skills named below; whether a plugin may depend
on another is unverified. Resume rule (from `metahuman-character`): a stage stays done until what it was made from moves; no stage starts while the previous gate is not
PASS or WAIVED with dated words. Never loosen a gate; a bad head goes back to its source. Judge by records and artefacts, never by exit code.

## Order, owner, command
| # | Stage | Owner skill | Command / gate |
|---|---|---|---|
| 0 | machine ready | metahuman-character | `mhc doctor` (no FAIL: Blender, disk, RAM, one editor, lease, Epic login, Houdini) |
| 1 | the head + parts from one picture: S0 cutout, S1 part images, S2 one HD model per part, S3 UV, S4 4K texture, S5 Blender assembly (S6 = row 2-3) | character-from-image + tripo-studio-mcp | `chargen.py chain run <N> --image <file> --approve-by "<YYYY-MM-DD> <who>: <words>"`; gates per stage in character-from-image; heads are never edited after S5 |
| 2 | manifest | metahuman-character | `mhc new <N> --head <file> --head-source tripo --tier supporting --hair creator:<item> --go-words "<date> operator: ..."` |
| 3 | P0 intake, P1a, P1q, P2h, P1b | metahuman-character (+ metahuman-from-mesh, metahuman-groom) | `mhc run <N> --to P1b`; G0-01..20, G1-.., G2-H..; a new Houdini groom waits for one bind click |
| 4 | garment hand-off | character-garment-handoff | `mho.py run <Outfit> --to fit [--wearer <N>]`; then `mhc new ... --outfit <Outfit>` |
| 5 | P2o outfit, cloth proof | metahuman-outfit via P2o; character-cloth-check | G2-W04, G2-W07; motion trials |
| 6 | P2j jewellery | metahuman-jewellery | `mhj.py run <Piece>`; G2-W05 |
| 7 | P2w, P3a, P3r | metahuman-character | `mhc run <N> --to P3r`; G2-W01..03, G3-01..09, GA-08 |
| 8 | P4l level, P4f fork, P4a face AnimBP | metahuman-character | `mhc set make hall` once; `mhc run <N> --to P4a` |
| 9 | P4t take: voice, then iPhone take | metahuman-voice; mocap-take-intake + metahuman-mocap | `mhc run <N> --to P4t`; G4-T01..12, G4-M01; solve is Windows-only (docs/rotrud/29) |
| 10 | P5, P7h, P7w device port | metahuman-character (causes: metahuman-android-parity) | `mhc run <N> --to P7w` |
| 11 | P6p, P6f, P8, P9 | metahuman-character | `mhc run <N> --to P9`; G6-.., G8-01..10, G9-01..15 |
| 12 | review | metahuman-character | `mhc serve` (board `/c/<N>`) or `mhc sign <N> --item review --verdict approve --words "<date> operator: ..."` |
| 13 | P10 cook prep, cook, device pass | metahuman-character, aura-ship | `mhc cook-prep <N>`; cook and pass on the operator's words |
| 14 | splat hand-off | character-to-splat-handoff | `char4d.py plan <manifest>` resolves |
| 15 | 4D splat S0-S12 | character-4d-splat, splat-gate | `char4d.py run <manifest>` |
A run without `--to` ends at P10, which refuses an unapproved character (G10-14): give `--to P9` until the Approve.

## Operator's hands (stop and ask; never invent the words)
Head generator account/terms/credits; dated go words (P2h `groom`, P2o `outfit`); the bind click; Creator/Assemble clicks; a peer's ack for an editor restart or level switch
(`Saved/MHCharacter/_coordination.json`; `--coordinated "<date time who until>"`); iPhone takes (plug in, Trust; look into the tripod lens); the mocap solve on Windows;
ElevenLabs key and voice; the review verdict; the cook go; the device pass. One editor at a time; no agent fleet during a render; one heavy job per machine.

## Run log
Append dated lines (stage, command, verdict, who gave which words) to the character's notes; the manifest and `Saved/MHCharacter/<N>/` hold the records. TO BUILD: a dated
run log written automatically by this skill - doc 35 s3.5 asks for one in the manifest; `mhc` has no such field today (not verified).

## Done means (doc 35 s5)
`mhc gates <N>` shows no H or R FAIL (BLIND listed, NOT BUILT not read as PASS); the Approve signed; P10 passes G10-01..15; cloth: standing PASS and each motion within limits
or written on the sheet; `char4d.py plan` resolves, then one scene through S5 with the region and window gates PASS. Any skill found wrong is fixed in the same session; a new
symptom = a lessons-registry record + gate + `mhc regress --all`, never a hand patch.

## Report
Stage table with verdicts, what waits on the operator, the TO BUILD gaps hit, and a Branch / Commits / Left out / Merge-ready block (CLAUDE.md s0c).
