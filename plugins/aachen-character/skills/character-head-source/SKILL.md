---
name: character-head-source
description: "STUB - stage 1 of a new AachenUnreal character: the textured head file a MetaHuman is made from (Tripo, Tripo Agentic Canvas, local TripoSG). Inputs unknown: Tripo Agentic Canvas, operator to describe. Today it states the head file's input contract and stops at the operator's account and generator choice; it generates nothing. Use when asked to make or generate a head for a new character, for Tripo or Tripo Agentic Canvas, or a head from a photo or a prompt. · v2026-12-07 12:25"
---

# Character head source (STUB)

STUB 2026-12-07 - **inputs unknown: Tripo Agentic Canvas, operator to describe.** Nothing in AachenUnreal records how
Tripo or Tripo Agentic Canvas is driven (doc `docs/metahuman/35-character-pipeline-plan.md` s3.1, s6 Q1). This skill
generates nothing until the operator has shown one run; the first run writes the route down here.

Stage 1 of `character-from-zero` (`pipeline.json` step 1). The next stage is `metahuman-character` (`mhc new`, P0).

## Stop here: the operator's hands

- Which generator: Tripo web, Tripo Agentic Canvas, a Tripo API, local TripoSG (`Scripts/rotrud_groom/photohead/`,
  MIT, runs on MPS), or something else. Do not pick one.
- The generator's account, its terms or licence dialog and any credit spend. Never sign in, accept terms or spend
  credits; stop at the dialog and ask.
- The prompt or reference photos and the character's name and tier.

## The head file's input contract (from `metahuman-from-mesh`)

- One head, upright and facing -Y after a Blender import (how Tripo and most generators export); a neck or bust may
  hang below it.
- A colour texture with visible eyes, brows and lips, lit flat (the contour tracker needs them; the texture is baked).
- About 100k triangles is fine. A head with hair geometry: `--region face`; a turned head: `--pre-rz-deg`.
- The file is never edited afterwards: a bad head goes back to its source. Save it where the character's manifest
  will own it, with a note of where it came from and under which terms.

## Then

```
mhc new <Name> --head <file> --head-source tripo --tier <tier> --go-words "<YYYY-MM-DD> operator: <words>"
mhc run <Name> --to P0
```

Gate: P0 intake QC (G0-01..G0-20) passes; WARN lines listed. A FAIL goes back to the generator, never to a mesh edit.

## TO BUILD (when the operator has described the route)

The generator's inputs and settings, its export, the time and cost of one head, where heads live and who keeps each
head's licence record (doc 35 s6 Q7).
