---
name: splat-experiment
description: "Run or brief an AachenUnreal splat experiment the cheap way: the smallest case first, labelled numbers, the trained-result gate, and the REFUTED / KEPT ledger to check before proposing an idea. Use before running or briefing ANY experiment that claims a speed-up or a quality result for capture or 4D training of a splat take. · v2026-12-05 17:23"
---

# Splat experiment: smallest case, labelled number, ledger first

Gate itself: the `splat-gate` skill. Docs: docs/splat 136 CAPX, 137 TRAINX, 141 CAPY, 142 E2E, 143 GEO, 144 IOX, 145 ORFREE,
146 RASTX, 147 STREAM, 148 CAPMIN, 149 INIT. Check the ledger below before proposing an idea; add a row after every experiment.

## Rules

- Smallest experiment first: 1-2 frames, 8-16 cameras, minutes; one question, one number. Never a 20-frame or 60-s run to
  answer a yes/no. Tests use <= 1 s of take.
- Every number carries: machine, alone or busy, trainer, n (frames / views), [M] measured or [E] estimated. An unlabelled
  number is a bug.
- The gate is the TRAINED result, not image PSNR: te / hold vs own oracles within 0.10 dB, regions (head / hand / waist) within
  0.15, the worst region-frame decides, quoted with the scored-frame count. 0 scored frames = FAIL (a stale `region_gate.json`
  once reported a false PASS). Run it with `splat-gate`.
- Report each result as it lands, then stop the arm. Do not keep a run going because it is "nearly done" when the lead re-prioritises.

## Ledger (2026-12-05, MacBook unless said)

| Verdict | Idea and measured result |
| --- | --- |
| KEPT | Stateless capture (no persistent view state): K8 vs SS64 truth 40.33 / 38.01 dB; old TSR rig picture 29.99 |
| KEPT | One render gives colour + alpha (PropagateAlpha, her-only; IoU 0.996-0.998): 3 renders -> 1 |
| KEPT | K4 = K8 in the trained result (n=2 frames: te +0.013 / +0.023) |
| KEPT | Dense init from depth beats hull init by 1.4-3.9 dB at equal steps (PC, n=4) but misses the bar at 3000 steps (-2.14 te) |
| KEPT | fastds dataset build 165.5 -> 11.9 s/frame, bit-identical |
| KEPT | Lumen off + DFAO 0 (43.6 dB) and hair SPP 8 -> 4 (55.5 dB), on the mini |
| REFUTED | N captures in one render builder: 27.0 vs 27.5 ms, no gain; game-thread submit 0.3 ms |
| REFUTED | One view family / atlas: 19.7 vs 21.9 ms per view (~10 %), tiles 1-7 only 35-43 dB, leaks ~370 MB per call |
| REFUTED | One render at 2x/3x resolution downsampled as AA: hair coverage changes, +4/+9/+14 % level |
| REFUTED | Per-view jitters K1 (te -0.27..-0.34) and K2 (head/waist -0.21..-0.26); mixed K (M1 waist -0.165 borderline, M2 head -0.19) |
| REFUTED | Rotating cameras 40/frame (te -0.279), 54/frame (te -0.146), 82/frame (misses waist by 0.021); 94/frame + waist ring fixes waist but hand -0.171 |
| REFUTED | Fixed sparse views K=40 (te -1.18) / K=24 (te -2.56) |
| REFUTED | Carrying a frame by geometry: 5/10/15 hops te -4.79/-6.54/-6.12; exact skin triangles worth 0.02 dB |
| REFUTED | 5-hop seed + full warm recipe: te -1.06 (colour-only -2.67, geometry-only -2.03); every frame needs a 1-hop seed |
| REFUTED | Masked loss on changed pixels: 14 % of pixels but 86 % of visible Gaussians |

## Cost facts ([M], MacBook alone)

- Bare stateless render ~21 ms (Lumen off, 1080^2), GPU-bound. Capture job 58.9 ms per render end to end (~25 ms unexplained).
- Separate f16 jitters: 218 ms per render (disk-bound). Capture floor ~ cameras x K x 21 ms.

## Report

The question, the arm, the labelled number, the gate verdict with scored-frame count, and the ledger row to add.
