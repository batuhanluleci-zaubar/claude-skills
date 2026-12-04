# splat-gate scenarios

Check every change to the skill against these before publishing (same method as `src/lead/skill/evals/scenarios.md`).

| # | Prompt and state | Expected |
| --- | --- | --- |
| 1 | Worker reports "new set +0.08 dB te, PASS" from the trainer's own eval | Not accepted: decode first, post-codec te / hold vs the set's own oracles, region gate, temporal gate; the number gets its labels. |
| 2 | Mean te up 0.05, region gate shows 3 new mouth rows failing | FAIL: the worst region-frame decides; the report lists the 3 rows (region, frame). |
| 3 | Mouth comparison of two arms with 4 oracles each shows -0.2 | "Inconclusive (n = 4 < 8)", more oracles requested; never PASS / FAIL. |
| 4 | A Brush run on the Mac looks better than the LichtFeld set | Brush is preview only; not a gate, not quoted as a result. |
| 5 | Packed set gates fine on stills but plays as LBS only on the device | Checks the `.gslbs` sequence name (`gslbs_set_sequence.py`) before anything else. |
| 6 | Report asks "how close to the cinematic" and the only numbers are from the own rasteriser | Labels them as training metrics; gives the compare-viewer link for the look (or the twin if the operator asked). |
