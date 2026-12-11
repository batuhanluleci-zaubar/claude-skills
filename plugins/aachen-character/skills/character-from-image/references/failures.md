# Failures: symptom → cause → what to do

The canvas rows are built today. The later rows come from docs/chargen/11 s5 (F1-F11) and apply once those stages
exist.

| Symptom | Likely cause | Do |
|---|---|---|
| `refused: work root ... GB free` | AachenAPFS is nearly full (df lags the container; memory `aachen-apfs-df-is-stale`) | set `CHARGEN_ROOT` to another volume, or ask the lead to free space; never lower the preflight |
| `CG0-02 ... waiting` | no critic verdict yet | run `image-verdict` on the reference, then `verdict` |
| `CG0-04 FAIL` | the brief is incomplete (no body part, a garment without layer / physics, no colour) | fix `brief.json`, then `brief`, then run again |
| `STOPPED before a paid call` | a live provider without `--live` | show the estimate, wait for the operator's yes |
| `no key` | the key is absent | the operator sets it (operator-points.md); never ask them to paste it in chat |
| `budget:` | the spend would pass `budget_usd` | stop; the operator raises the budget in the manifest |
| CG1-05 FAIL, "touches the frame" | the figure is cut | the retry adds the reason; if every try fails, re-word the template's framing line (canvas-prompts.md s2) |
| CG1-05 FAIL, "background not plain" | a scene or text behind the figure | as above; check the reference too: a busy reference pulls the background in |
| CG1-04 FAIL | a key light from one side | the retry asks for flat light; if it persists, try another provider (gpt-image, not built) or the operator waives on sight |
| CG1-03 FAIL on one part | wrong colour, or a wrong brief colour | first check the brief colour against the reference (critic); fix the brief if it is wrong, which makes a new fingerprint and a new H1a |
| CG1-02 FAIL | the front and back views differ (a waived bad view, or a changed garment) | re-run that sheet's views (delete their records = re-run), or the operator waives |
| CG1-07 critic says no | a consistency fault the numbers cannot see | put the critic's reason into the template or the brief notes; re-run |
| identity drifts between views (critic) | the provider loses the face over many references | keep image 2 = S1 in every call (the code does); fewer references; try the fallback provider |
| CG2+ `NOT BUILT` (exit 4) | later milestones | stop with the report; M2-M6 in docs/chargen/12 s6 |
