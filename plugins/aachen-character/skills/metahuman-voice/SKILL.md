---
name: metahuman-voice
description: "Give a MetaHuman its own voice and a lip-synced talking take in UE 5.8: Tools > MetaHuman Voice (Content/Python/king_voice) turns text into the actor's ElevenLabs voice, runs the pitch and bandwidth gates, the MetaHuman audio face solve, the face-sync measurement and the Sequencer wiring on the one face route that renders, or the same through mhc stage P4t route voice. Use when asked to give a character a voice, make a text to speech take, lip-sync a line, add a voice profile, or when G4-T08 fails (wrong sex voice). Per-actor voices live in Data/audio/voice_profiles.json. · v2026-12-11 11:28"
---

# MetaHuman voice: text → the character's own voice → wired talking take

DRAFT 2026-12-07 - not yet run on a new character

Source: doc 35 s3.4. Runbook: [docs/spatial180/18-voice-pipeline.md](../../../docs/spatial180/18-voice-pipeline.md) (a 2026-09 King-banquet runbook; the tool is generic).
Code: `Content/Python/king_voice/{tts,solve,measure,wire,run,config,ui}.py`; in `mhc`: `Scripts/mh_character/stages/s_p4t_take.py`, `adapters/voice_adapter.py`.

## Inputs
The actor in the OPEN level; the text; an ElevenLabs key held by the operator in `Saved/.tts_key` as `{"elevenlabs": "sk_..."}` or env `ELEVENLABS_API_KEY`
(never ask for or print it); a voice (a name from the voice menu, or a raw id); the sex the pitch gate expects.

## Steps
1. **Voice profile.** Rows of `Data/audio/voice_profiles.json` keyed by actor label or Blueprint class (e.g. `BP_Ludwig_V`); fields:
   `voice`, `expect` (male/female/any), `language`, `stability`, `similarity`, `style`, `speed`, `mood`, `mood_intensity`, `blinks`. Lookup order: label, class, project default -
   a character with no row silently speaks with the default (the wrong-sex take of G4-T08). Find / audition voices (runs both gates on each):
   `python3 Scripts/spatial180/voice_library.py --mine | --search | --design <text> | --audition <ids...> [--gender --age --accent --language]`.
2. **Route A, by hand:** editor menu `Tools > MetaHuman Voice` (text, actor label, voice, take suffix). Stages in `king_voice/run.py` order: TTS → pitch gate →
   bandwidth gate → SoundWave → audio solve (moods in `solve.MOODS`, solver max 30 s per chunk) → export onto the actor's OWN face skeleton →
   `measure.face_sync` (refuses a hinged jaw on a dead face; `MIN_ALIVE = 20` moving curves) → wiring (face possessed, slot section, `force_custom_mode=False`,
   Face running its own AnimBP) → manifest → optional Sequencer preview. Each stage is refused unless the one before passed.
3. **Route B, through `mhc`:** manifest `voice` {profile, expect, language, line} and `performance.route` voice (or `auto`: voice when profile + line + a key exist, else the calibration take).
```bash
mhc() { /opt/homebrew/bin/python3.13 Scripts/mh_character/mhc.py "$@"; }
mhc new <N> --head <file> --voice <profile row> --line "<text>" --performance voice --go-words "<date> operator: ..."
mhc run <N> --only P4t --progress          # a line longer than ~30 s is split at sentence ends; the row BP_<N>_Scene_C is written add-only FIRST
mhc gates <N> --stage P4
```
4. **Command-line chain (script file in, wired take out):** `bash Scripts/spatial180/voice_pipeline.sh <script.txt> <take-suffix>` with `SPATIAL180_ACTOR`,
   `SPATIAL180_VOICE_ID`, `SPATIAL180_EXPECT`, `SPATIAL180_STOP_AFTER=audio|solve` (listen before spending the solve).

## Gates (doc 18 "Verify" table + `mhc`)
- `python3 Scripts/spatial180/gate_voice.py <wav> --expect male|female`: median F0 <= 155 Hz for male. `gate_voice_band.py <wav>`: HF ratio >= -45 dB over >= 40 loud frames.
- `check_voice_take.py --audio <wav>`: SHA-256 matches the manifest. `gate_lipsync.py <clip.mp4> <wav>`: offset <= 2 frames (a render, only when a clip exists).
- `mhc`: G4-T01..G4-T12 and G4-M01 (T08 = the voice belongs to this character; T02 the take plays the face; T04 no snap at frame 0).
- macOS `say` is never acceptable (band-limited); the report's measurements decide, not listening alone.

## TO BUILD / unknown
- The tool's own stage times: not documented (P4t voice route 3-6 min and calibration ~3 min are `mhc`'s, doc 32 s5).
- Whether the audio face solve runs on the Mac as well as on Windows for a new character: the doc's runs are on macOS, but nothing I read states a split. Not verified.
- A skill-level default for a character's `voice.profile` (the operator chooses the voice).

## Pitfalls
- One MetaHuman per level for the device (G4-T07). Export target = the actor's own face mesh (two `Face_Archetype_Skeleton` assets exist).
- Never re-add a body-carried or component-driven face route for renders (CLAUDE.md s0a). Never write `/Game/Spatial180/Audio` for a character (the `mhc` adapter redirects `king_voice.config.DEST`).

## Report
Voice and row used, pitch F0 and band numbers, face-sync result, the sequence path, G4-T verdicts, what the operator still has to listen to.
