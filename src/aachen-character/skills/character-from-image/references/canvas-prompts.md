# Canvas prompts and the critic's questions

## 1. Templates

`Scripts/chargen/prompts.json` holds the templates: one `common` block plus one per sheet. Each per-sheet block has its
views and the words for each view. Its sha256 is part of CG1's fingerprint, so editing a template re-makes the canvas.
Rules:

- **Image order:**
  - Image 1 is always the operator's reference.
  - Image 2 is the accepted S1 portrait once it exists.
  - The sheet's own earlier accepted views come after them.
  - At most 10 images with Tripo's banana series (14 with Gemini direct); Tripo's prompt syntax `image[n]` is written
    by the adapter.
- **Every sheet asks for:** a neutral plain mid-grey background, flat even diffuse light, no cast shadows, no text, and
  the whole subject inside the frame with a margin. These are what the numeric gates CG1-04 and CG1-05 measure.
- **A retry appends `Fix: <the failing gate details>`.** The gate itself never changes.

## 2. Revising a prompt yourself

You may edit a template when a sheet keeps failing for a reason the gate cannot name, for example the critic says "the
clasp differs between views". The edit is a commit, and it changes the fingerprint, so CG1 runs again. Record why in the
commit message.

## 3. The critic's questions per sheet (CG1-07)

Give the `image-verdict` subagent `canvas/<sheet>/contact.png` and the reference. Ask it to answer yes or no, with one
line of reason, for every question that applies to that sheet:

| Sheet | Questions |
|---|---|
| all | Is it the same person / object as the reference in every view? Is anything added that the reference does not have? Is anything missing? Is the light flat, with no strong shadow side? |
| S1 | Neutral expression, mouth closed, eyes open, facing the lens? Same facial hair? |
| S2 | Are the angles right (0, ±45, ±90, 180) and is the head level? Are the ears and skull visible? |
| S3 | A-pose with the arms at about 45°, legs straight, feet hip-width? Underlayer only? (also answers CG1-06) |
| S4 | Is the garment alone, with its colour, weave, seams, hem and closures as in the reference? Do the flat and worn views show the same garment? |
| S5 | Are the length, parting, wave and colour as in the reference? Is the scalp visible at the parting? |
| S6 | Same shape and detail in every view? Is there a scale cue in the `scale` view? |
| S7 | Is the tile seamless, top-down, the right material and colour? |

Record each sheet with `chargen.py verdict <Name> --gate CG1-07 --scope <sheet> --pass|--fail --why "<the critic's
reasons, short>"`. A `--fail` blocks the stage, and the reasons go into a template fix or a re-run.
