---
name: splat-gate
description: "Gate an AachenUnreal 4D splat set the project's way before any claim: post-codec te / hold against its own per-frame oracles, the region gate (worst region-frame decides), the temporal gate, n >= 8 oracles per arm for mouth and eyes, and every number labelled with set, machine, trainer and frames. Use when judging, comparing or reporting a splat set, a training change or a pack. · v2026-12-04 11:58"
---

# Splat gate: the protocol behind every splat number

Authorities: `docs/splat/131-one-machine-4d-roadmap.md` (section 2.2 targets per tier, 1.1 rules), `docs/splat/120-region-gate.md`
(region gate, thresholds, section 12.5 commands), doc 130 row W1-07 (temporal gate), `docs/splat/86-s9-db-curve.md`
(te / hold definitions, ship route). Read the tier's row before gating; this skill is the order and the rules.

## The order

1. **Decode first.** Gate the post-codec set (what ships), not the trainer's raw output. A raw-only number is labelled
   "pre-codec".
2. **te / hold.** te = the te_orbit views, hold = the held-out ring views (doc 86). Scored against the set's OWN per-frame
   oracles (`Scripts/rotrud_splat/probes/dbcurve/v3_score_frames.py`, or `kp_gates.sh` for the keyed runs). The bar is
   the tier's row in doc 131 section 2.2 (K: v3 te / hold >= its oracles - 0.05).
3. **Region gate.** `Scripts/rotrud_splat/region_gate.py score ... --truth` with `region_gate_thresholds.json` at the
   commit named in doc 120 section 11 (exact command: section 12.5). The worst region-frame decides; a good mean never
   overrules a failing region-frame. Report the fail rows (region, frame), not only a count; compare against the
   reference set's rows ("RG 0 delta rows").
4. **Temporal gate.** `Scripts/rotrud_splat/temporal_gate.py` (cameras held per window, per-region verdicts) for any
   set that plays as a take. A flicker the stills do not show is still a FAIL.
5. **Mouth and eyes.** MPS oracle noise is large: a mouth / eye comparison needs **n >= 8 oracles per arm**; fewer is
   "inconclusive", never PASS or FAIL.

## Labelling every number

Each number carries: set name and path, post- or pre-codec, frames (range and step), views (te / hold / region),
trainer (own trainer, LichtFeld, Brush - Brush is preview only and never a gate), machine and whether it was busy, and
the oracle set it was scored against. An unlabelled number is a bug; a number from the own rasteriser is a training
metric, never "how close to the cinematic" (that is the compare viewer or the Android Preview twin on request).

## Traps that produced wrong verdicts

- A `.gslbs` names the sequence its residual plays under; the wrong sequence plays LBS only, silently. Assert it after
  packing (`Scripts/rotrud_splat/gslbs_set_sequence.py`; a big set's skin stage < 6 ns/splat on the device = residual void).
- `.gslbs` positions are metres; assert units against a known splat before a per-splat number.
- Compare renders on the same black background (semi-transparent regions show the viewer's clear colour).
- The Mac twin cannot rank splat ms levers; the puck decides ms.

## Report

One table: set, te, hold, region fail rows (vs reference), temporal verdict, mouth / eyes with n, bar from doc 131, PASS /
FAIL / inconclusive, and the labels above. Then the compare-viewer link for the sets (see `splat-compare-link`).
