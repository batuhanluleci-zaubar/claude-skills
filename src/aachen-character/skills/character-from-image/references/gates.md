# Gates - the chain (main route since 2026-12-10)

| Stage | Gate | Threshold | Read from |
|---|---|---|---|
| S0 | alpha coverage | 3-70 % | Tripo's split PNG alpha (`s0_cutout.py measure`) |
| S0 | figure components | exactly 1 per split image | the same |
| S0 | background left | <= 0.5 % | the same |
| S0 | edge band | <= 4 px | the same |
| S0 | interior translucency | <= 1 % | the same |
| S1 | every part has its front | all parts of `chain/parts.json` | `s1/parts/` |
| S1 | likeness / consistency vs the source, bald head bald | critic verdict (BLIND until judged) | `image-verdict` subagent |
| S2 | faces | reported (asked: 5,000,000, HD v3.5 detailed max) | `parts_chain.py measure` |
| S2 | open boundary | 0, or loops <= the part's named openings | `parts_chain.py holes` (welded at 1e-6 of the bbox diagonal) |
| S3 | UV coverage | reported (stretch / overlap: NOT BUILT) | `parts_chain.py measure` |
| S4 | texture px | >= 4096, read off the file | `parts_chain.py measure` |
| S5 | object count, head / figure | objects = parts with a height band | `s5/s5_report.json` |
| S6 | mhc gates | mhc's own; G1-09 face albedo >= the 8192 bake | `mhc gates <Name>` |

Measured on RedGown01 2026-12-10: S0 PASS on all three Tripo split figures (coverage 30.931 / 31.81 / 56.849 %, edge
band 1.854 / 1.717 / 1.907 px, holes 0); the local BiRefNet reference row 30.581 %, 2.447 px. Cross-check figure model:
4,999,450 faces, 0 open boundary edges, 3 textures at 4096 px, UV coverage 63.83 %.

---

## Superseded (2026-12-10) - the CG gates

## Gates built so far (thresholds in `Scripts/chargen/gates.py` TH; design in docs/chargen/01 s2, s5)

A gate row is `{gate, scope, verdict, value, threshold, detail}` in `records/<Name>.json` → `stages.<CG>.gates`.

| Verdict | Meaning |
|---|---|
| PASS | the gate was measured and met its threshold |
| FAIL | the gate was measured and missed its threshold |
| BLIND | the gate could not be measured here. It is never a pass: the critic or the operator decides |
| NOT BUILT | the gate belongs to a later stage |
| WAIVED | a FAIL the operator waived with dated words |

| Gate | What | Threshold | How measured here |
|---|---|---|---|
| CG0-01 | reference long side | >= 1536 px | PIL |
| CG0-02 | one person, whole figure | critic yes | `chargen.py verdict --gate CG0-02` |
| CG0-03 | source, origin, licence, every provider's licence recorded; the reference still matches its sha256 | all present | manifest |
| CG0-04 | every part has a class and its tool, unique ids, a head and a body part, garment layer and physics, accessory physics, colours | all | brief.json |
| CG1-01 | identity vs S1 (ArcFace cosine >= 0.55 frontal, 0.40 profile) | | **BLIND**: insightface is not installed; the critic checks identity |
| CG1-02 | silhouette: front vs back row widths (S3; S4 worn_front vs worn_back) | p90 <= 0.03 of the height | border-colour mask |
| CG1-03 | palette: each dominant sheet colour (>= 10 % of the figure) vs the reference palette, plus the part's brief colour (S4/S6/S7) | dE00 <= 8 | k-means in Lab; the reference palette is k=8 plus every brief colour |
| CG1-04 | baked light: r^2 of a linear luminance ramp over the figure, after each colour group's own mean is removed | <= 0.35 (flat sheets measure < 0.1) | a first proxy for the P0 detector `face-skin-source-baked-light` |
| CG1-05 | framing: figure off the border (<= 0.2 % of border px), covers >= 4 % of the frame, plain background (std <= 6) | all | border-colour mask; S7 swatches: std < 40 |
| CG1-06 | A-pose arms 35-55 deg | | **BLIND**: no pose model; the critic checks it |
| CG1-07 | the critic per sheet (canvas-prompts.md s3) | all yes | `chargen.py verdict --gate CG1-07 --scope <sheet>` |
| CG1-08 | the head views agree in 3D | IoU >= 0.90 | NOT BUILT (CG2) |

Known limits, measured on the synthetic Steward01 2026-12-09:

- A small accessory is under 1 % of the reference figure. In a global k=8 palette its colour sat 15.9 dE00 away, which
  is why the brief colours are added to the reference palette.
- The border-colour mask assumes the plain background the prompts ask for. A real photo as the reference needs rembg or
  BiRefNet (doc 01 s5).
