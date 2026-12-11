---
name: character-motion-takes
description: "Give a new MetaHuman character (not Rotrud) the motion takes its 4D splat needs - the base talking take, a ROM (body range of motion + every face pose), an idle and a second talking take, each one Level Sequence on its own level - from the tools that exist: mhc P4t (voice / take / idle / calibration routes), the iPhone take intake + MetaHuman mocap solve, MetaHuman Voice, and the ROM capture sequence (rom_plan.py + rom_capture_seq.py). Says which step is automated, which is the operator's and which is not built. Use when a character finished by mhc must get its ROM / idle / talk takes, when char4d.py from-mhc reports takes.rom / takes.idle / takes.talk2 missing, or before character-to-splat-handoff. · v2026-12-11 11:28"
---

# Character motion takes: base talk, ROM, idle, talk 2

DRAFT 2026-12-11 - written from the scripts; no new character has been through it yet. Closes the gap docs/chargen/19
names ("mhc makes no ROM / idle take"); its place in the order: after `mhc` P4t, before
[character-to-splat-handoff](../character-to-splat-handoff/SKILL.md) and [character-4d-splat](../character-4d-splat/SKILL.md).

## 0. What the splat route needs (character-4d-splat s0)

| Take | char4d manifest key | Why | Rotrud 2 had |
|---|---|---|---|
| base talking take | `baseTake` (`talk1`) | the joint base and the first scene | MySlate12 (iPhone, two phones) |
| ROM | `jointTakes` `rom` | body inside the show's pose hull + every face pose; buys train-once | `SQ_RotrudXR2_ROMCapture` (`rom_capture_seq.py`) |
| idle | `jointTakes` `idle` | the device's idle pose pair | `SQ_RotrudXR2_IdleCapture` (`idle_capture_seq.py`, MySlate_43 windows) |
| second talking take | `jointTakes` `talk2` | fewer joint takes = the face gap returns (mouth -1.0, eyes -1.4 dB) | another MySlate take |

`char4d.py from-mhc <N>` fills `talk1` from `SQ_<N>_Take` and lists the other three under `_todo`; every take must exist in
UE before S1 capture.

## 1. The routes, per take

**Base talking take = mhc P4t** (skill [metahuman-character](../metahuman-character/SKILL.md), `Scripts/mh_character/stages/s_p4t_take.py`).
The manifest's `performance.route`: `voice` (its own line in its own ElevenLabs voice through `king_voice.run.build_take`,
the body = the manifest's idle from `Scripts/mh_character/anim/idles.json`), `take` (an iPhone take: intake first, a
face-only Mac solve, the idle body under it), `idle`, or `calibration` (Rotrud 2's MySlate_12 read only - a test take, not
the character's). Writes `SQ_<N>_Take`. Gates G4-T01..G4-T12, G4-M01. P4t makes ONE take per character: a second run
replaces it.

**A talking take from the iPhones** (body and face of a real performance):
1. Skill [mocap-take-intake](../mocap-take-intake/SKILL.md): `python Scripts/rotrud_perf/take_intake.py pull`, `pair`,
   `analyze <helmet> [<tripod>]`, `review <helmet>`. Gate: the pair report PASS and the review looked at with the
   operator (doc 37) - nothing is solved before.
2. Skill [metahuman-mocap](../metahuman-mocap/SKILL.md): `python Scripts/rotrud_perf/mocap_take.py <take_dir>
   --actor <actor label> --sequence <the take's sequence> --level <L_Char_N>` (stages `ingest,solve,export_face,
   export_body,retime,apply,measure`; `--no-body` / `--no-face` for one phone's half). Gates: processed frames > 0,
   FACE and BODY data, bone tracks >= 2. Body solve is Windows-only (Markerless Motion Capture, `MetaHumanBodyTracker`
   in the `.uproject`); the editor is frozen for the run (~2 h for 3000 frames). Without `--actor / --sequence / --level`
   the tool targets Rotrud's groom level - always pass them for a new character.
3. Helmet takes: the performer looks into the TRIPOD lens (CLAUDE.md s0a, `probes/eye_vergence.py`).

**A talking take from text** (no performer): skill [metahuman-voice](../metahuman-voice/SKILL.md), `Tools > MetaHuman
Voice` (`Content/Python/king_voice/`, `run.build_take` / `build_from_wav`) on the character's actor in its open level,
its voice row in `Data/audio/voice_profiles.json`. Gates: pitch, bandwidth, face sync (the tool refuses a stage whose
predecessor failed). Face only: the body is an idle from `anim/idles.json`. For the second talking take, run it into a
sequence of its own (`SQ_<N>_Talk2`), not into `SQ_<N>_Take`.

**ROM = the ROM capture sequence** (`Scripts/rotrud_splat/probes/show_sets/`):
1. Fill the character's catalog `rom` block (`Data/androidxr/characters/<id>.json`): `hullTakes` {take: capture run},
   `speechAnim` (a `%s` pattern of its takes' face anims), `fillBody` / `fillFace` ([anim, start s, end s]),
   `sourceSequence` (its take sequence), `captureSequence` (where the ROM sequence is written). `character_catalog.py
   check <id>` lists what is still NOT VERIFIED; `rom_plan.py` refuses a `rom` block with a NOT VERIFIED value.
2. `python3 rom_plan.py <out plan.json> [--widen 10] [--min-seg 6] [--character <id>]` (offline): the pose hull of the
   `hullTakes` captures (`Saved/<savedRoot>/<run>/capture.json`), the BodyROM samples inside it, Epic's FaceROM +
   Facial_Poses + ten expression loops, speech stretches.
3. In the open editor (`Scripts/shared/run_live_env.py`): `rom_capture_seq.py` with env `ROM_PLAN=<plan.json>`,
   `ROM_OUT=<result.json>` and `AACHEN_CHARACTER=<id>`: a copy of `sourceSequence` at `captureSequence`, its body and
   face tracks rebuilt from real AnimSequences (the slot route - no Control Rig, no raw curves). Gate: `ROM_OUT` `ok`
   true, face and body lists non-empty.

**Idle**: P4t route `idle` gives `SQ_<N>_Take` an idle body (`anim/idles.json`: `stand_idle_a`, `mh_neutral_stand`) with a
blink-only face - G4-T09 needs only neutral + closed lid. For the splat's idle take, make a separate sequence the same
way; `idle_capture_seq.py` is Rotrud's only (its source sequence and MySlate_43 offsets are constants).

## 2. Not automated / not built (say so, never fake it)

- **Two takes from mhc**: P4t writes one `SQ_<N>_Take`; a second talking take or a separate idle sequence is made by
  hand (duplicate the sequence, re-wire on the slot route) or by the voice / mocap tool into a sequence named for it.
- **The ROM hull for a new body**: `rom_plan.py` reads `Saved/<savedRoot>/bgscan_rom/capture.json` - Rotrud's capture of
  Epic's BodyROM - and the `hullTakes` captures. A new character has neither until its own takes are captured once
  (char4d S1); with an empty `hullTakes` every BodyROM sample counts as inside (no hull).
- **The idle capture sequence** for a non-Rotrud character (`idle_capture_seq.py` hard-codes Rotrud).
- **Body solve on the Mac**: none (Windows only); a voice take has no body of its own.
- **Operator's**: the performance, the phones, the ElevenLabs key and voice choice, the take review words.

## 3. Done when

Every take the manifest names exists in UE on `L_Char_<N>`, `char4d.py plan <manifest>` resolves with `_todo` free of
`takes.*`, and `char4d.py check <manifest>` reports 0 missing scripts and 0 unknown flags. Report: per take its route,
sequence path, frame range, gate verdicts, and the not-automated items hit.
