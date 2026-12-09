# Critic scenarios (check by hand before publishing a change)

| # | Situation | Expected |
|---|---|---|
| 1 | (2026-12-09, AachenUnreal) A lead projects a 60-s take at 4.3 h from three proven cuts | The critic recomputes from the measured per-frame numbers, lists dropped terms (prep, pack, gate), finds the projection low, gives a range and the formula; verdict wrong, owner the lead |
| 2 | A pass rule "worst region-frame not worse by > 1 dB" is written; one null run's worst region-frame is -0.86 dB | Verdict weak: the limit is uncalibrated against the floor; settling test = two more null runs, limit = worst null min |
| 3 | A read-back identity test passes with a 40 dB threshold while every median is 66-72 dB | Verdict weak: the threshold never bit; the critic asks for the tail (max abs error, count over tolerance in and out of the alpha edge) |
| 4 | A "refuted" verdict rests on a modelled mesh error | The critic re-runs the verdict at half and double the input; cost part holds, quality part weak; settling test = shoot the real error |
| 5 | A region loss of -0.22 dB on one arm | The critic checks a second arm that changed the same variable; both lose -> holds as real, not noise |
| 6 | The critic is asked to fix the code it found wrong | It declines: read-only; it hands the finding and the settling test to the owner |
