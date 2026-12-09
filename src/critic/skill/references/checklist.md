# The measurement checklist

Ask every question of every claim. Each answer is a line in the round: the evidence, then the verdict it pushes toward.

## 1. Measured or modelled
- Which numbers were run on the target (`[M machine, tool, n]`) and which were derived (`[E]`)?
- A "verdict" resting on a modelled input (an assumed error, a scaled time) is at most **weak** until that input is
  shot. Re-run the verdict at half and double the modelled input: what survives both ways is what holds.

## 2. Noise floor
- What does a repeat of the *same* configuration move? Without a null run the floor is unknown: say so.
- One null run is n=1. Its min (worst region, worst frame) is the floor for a worst-case rule; its SD per region is
  the floor for a mean rule. A difference of < 2 SD is noise; > 5 SD is real.
- Timings have a floor too: two identical runs can differ by 10-20 % in wall time on a shared machine.

## 3. n and coverage
- How many samples per reported number (frames, referees, views, seeds)? A region with n < 8 is not judged.
- Do the samples cover what the claim is used for: the full length, the hard regions, fast motion, every camera
  distance? A 24-frame slice proves the mechanism, not the take.
- Look for **where** a loss sits: by frame range (early frames forgotten), by region, by distance. A uniform loss and
  a concentrated one have different causes and fixes.

## 4. The right gate
- Is the measured quantity the shipped one (after compression / packing, on the device, end to end)?
- Two routes to the "same" metric (pre vs post, editor vs device) that disagree in absolute value are a finding:
  compare within a route, never across.
- A threshold that never bites (all values far above it) proves nothing about the cases it was written for. Report
  the tail (max abs error, count over a tolerance, the worst frame), not only the median or the mean.

## 5. The right baseline
- Same data, same initialisation, same seed policy, same version, same machine state - exactly one variable moved?
- A baseline from another day or another branch is a second variable.

## 6. Worst case, not mean
- The decision is taken where the result is seen: the worst region-frame, the p95 frame time, the face. A mean gain
  with a worst-case loss is a loss.

## 7. Pre-registered rule
- Was the pass rule written before the run (commit time vs result time)? A rule set after the numbers is a finding.
- Is the rule calibrated against the noise floor? A worst-case limit tighter than the null run's own worst case fails
  a correct result; looser than any plausible loss passes everything.
- Circular floors (thresholds derived from the arm being judged) cannot judge that arm.

## 8. Many arms
- With k arms, the best beats the baseline by luck about as often as k times a single test would. The winner needs a
  fresh rerun or a held-out check before it is adopted.

## 9. Timing claims
- Wall or CPU; which machine; busy or quiet (who else held it); warm or cold caches; which stages are inside the
  clock (prep, packing, gates often are left out of "training time").
- A pipeline is bounded by its slowest overlapped stage: if training now takes longer than capture, overlapping
  them saves at most the capture.

## 10. Projections
- Recompute each projected total from the measured per-unit numbers (per frame, per step) and the real unit count.
- List every term the projection dropped; a chain of `[E]` factors multiplies its errors - give the range, not a point.
- Write the formula next to the number so the next result updates it.
