# splat-compare-link scenarios

Check every change to the skill against these before publishing (same method as `src/lead/skill/evals/scenarios.md`).

| # | Prompt and state | Expected |
| --- | --- | --- |
| 1 | "Show me the new set against the shipped one and the oracle" | Sets under `Saved/SplatView/<take>/`, entries in `<take>.compare.json` with gate numbers in the labels, served on :8793, opened and checked, then the `localhost:8793/app/?m=...` link. No hand-made HTML page. |
| 2 | Operator is away from the MacBook | Also the staging link `staging.zaubarglassworks.com/splat-compare-lab?m=...`; if the wrapper still lands on the list, says so and sends the local link. |
| 3 | Another session's `take3s.compare.json` exists | Adds a new manifest or appends through `POST /api/manifest` without overwriting the other session's. |
| 4 | The link 404s ("This comparison file was not found.") | Caught before sending: fixes the manifest path. |
| 5 | Comparing a splat against a bake image | Black background in the link (`bg=black`) and said so. |
