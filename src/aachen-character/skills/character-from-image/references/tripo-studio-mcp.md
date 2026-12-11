# Tripo Studio MCP - the chain's calls (main route since 2026-12-10)

All through `Scripts/chargen/tripo_runner.py` (never a hand call for a paid step):

| Runner verb | Job written by | Tool | Reference credits |
|---|---|---|---|
| `split <job>` | `parts_chain.py split-job` | `tripo_split_image` | 0 |
| `multiview <job>` | `providers/tripo_studio_mcp.multiview_job` | `tripo_generate_multiview_images` | 0 |
| `run --name N --max-jobs 1 --no-cg2` | `parts_chain.py job` (`--geometry detailed --face-limit 5000000`) | `tripo_multiview_to_model` / `tripo_image_to_model` | 30 + geometry detailed 15 + 4K 20 + PBR 5 = 70 |
| `op <job>` | `parts_chain.py op-job <Name> <part> uv|texture|upscale|segment|complete <source result>` | `tripo_uv_unwrap` (20), `tripo_texture_model` (4K 20), `tripo_texture_upscale` (10); cross-check: `tripo_segment_model` (40), `tripo_complete_model` (0) | as listed |

Every job: approve with dated words (`tripo_runner.py approve <job> --by "..."`, bound to the arguments, key and
price), one call, poll, the part catalogue read (`tripo_get_model_asset`, free), export with `texture_size` 4096,
download, ledger. The texture op uploads its reference views first (grant + PUT; the keys never printed).

**2D extraction: Studio Canvas only - not in the Studio MCP (v0.1.11) nor tripo-cli 0.11.5 (checked 2026-12-10).**
The MCP's 39 tools have no image cutout, no Element / Head / Asset / Character Extraction and no "remove hair";
`tripo_split_image` splits figures only. tripo-cli (Tripo V3 OpenAPI, its own wallet) offers 3D generation and mesh
steps (texture, convert, rig, retarget, segment, complete, decimate, uv, smartsegment) and the same hosted MCP tools.
`tripo_image_to_model` `generate_parts=true` (HD, texture off, granularity detailed) gives 3D parts - a cross-check.

---

## Superseded (2026-12-10) - executing a CG job by hand

## Tripo Studio MCP - how a session executes a CharGen job

The research behind this file: [docs/chargen/14](../../../../docs/chargen/14-tripo-studio-mcp.md) (every tool, its
cost, the stage map, the experiments). The provider that writes the jobs: `Scripts/chargen/providers/tripo_studio_mcp.py`
(doc 02 s3b). Vendor rules: `github.com/Tripo-Developer/Tripo-Studio-MCP` skill **v0.1.11** (read it only when a tool
behaves unlike this file; it is not installed or vendored here, doc 14 s6).

### Unattended instead (lead 2026-12-09)

A CG2 mesh job can also run with nobody attending: `Scripts/chargen/tripo_runner.py approve <job> --by <name>`, then `tripo_runner.py run` (`--dry-run` first; `probe` checks the sign-in for 0 credits). It drives the MCP through headless `claude -p` with only each step's Tripo tools, a write-ahead record per key, a night cap (default 200) and a stop on any failure or unexpected charge - doc 14 s11. A job the runner has sent (`tripo_runner.py status`) is never executed by hand as well.

### When you are the executor

CharGen never calls the MCP. `chargen.py run ... --live` (CG2) or `chargen.py mcp-multiview <Name> --sheet S2|S3` (CG1)
writes a **job file** and waits (exit 3). You execute it only if:

1. this session lists `mcp__tripo__*` tools (the operator connected `tripo` at user scope and signed in - personal
   account). No tools listed -> stop and say so. **Never** run `claude mcp add`, `claude mcp login`, open the OAuth page or
   re-register for the operator;
2. no other session is executing a Tripo job (one checkout, one machine, one job at a time - even if the plan allows 10);
3. the lead / operator said yes to this job's reference credits (a free job, `reference_credits: 0`, needs the lead's
   go for the session, not per job).

### The flow, per job file `<work>/mcp_jobs/<name>.json`

1. **Re-read the job.** Every view / source file exists and matches its sha256 (`view_sha256` / `source_sha256`), else stop.
2. **Check the live schema.** Every argument in the job exists in the tool's current input schema with the same meaning.
   A missing or renamed argument -> stop and report it to CHARGEN (schemas change between releases).
3. **Check the labels against the pixels.** A side view must show the side its field names (Tripo's `left` / `right`);
   look through the `image-verdict` subagent, not in your context. Move a contradicted view to the right field and note
   it in `relabelled`, or refuse it. Never trust slot order or a file name.
4. **Upload.** Per file: `tripo_create_image_upload_grant(content_type, size_bytes)` -> PUT the exact bytes to its
   `upload_url` with only its `required_headers` (curl, URL and headers fed on stdin) -> keep the `object_key` in memory.
   Images the MCP made (multiview / split / upscale outputs) are downloaded and **re-uploaded** the same way before a
   model or texture tool takes them.
5. **Submit once** with the job's `idempotency_key` (copied, never invented; jobs since CHARGEN `a0368aa3e` carry it for the
   multiview-image tool too, plus an `export_key` and `schema_release` - a job without them is old: send it back to CHARGEN).
6. **Unclear outcome?** Only when the error's `action` is `recover_task`: call `tripo_get_model_task_by_idempotency_key`
   (or `tripo_get_image_task_by_idempotency_key`) with the creating tool's name and the same key. `found=false`,
   `admission_unconfirmed=true`, `concurrency_limit_reached`, `wait_for_service`, `correct_input` -> stop the job, write
   what you saw, never submit a replacement.
7. **Poll** `tripo_get_model_task` / `tripo_get_image_task` at intervals (back off; progress 100 % can still be pending)
   until `success`; `fail` / `expire` / `cancel` -> record and stop.
8. **Deliver.**
   - Mesh: `tripo_export_model(source_model_id, format="glb", idempotency_key=<the job's export_key>)` -> poll ->
     `tripo_get_model_export(export_id)` -> download with `curl --http2 --fail --config -` (URL on stdin; a plain
     Python client got 403). If `extensionsRequired` names `EXT_meshopt_compression`: `gltf-transform copy` into the
     job's `result_glb`. Pivot is bottom-centre - CG2 reads the bbox.
   - Images: `tripo_get_image_asset(image_id)` per result -> save under the job's name for its **`result_key` label**;
     a label the job does not list is not saved.
9. **Write the result JSON** the job names: the job's `idempotency_key` and sha256s (copied), `task_id`, `model_id` /
   image ids, `export_id`, `credits` (as the task reports, else `null` - the ledger then takes the reference value),
   `relabelled`, `contradicted`, `executed_by`, `at`, and optionally `studio_balance_before/after` read off Studio's page.
10. **Hand back:** run the step the job names (`chargen.py run <Name> --to CG2 --live` or `canvas-in` + `--to CG1`).
    CharGen's gates decide; the executor never judges a mesh or a view as accepted.

### Rules that never bend

- **Never print or store** a token, upload grant, upload URL, object key or signed download URL - not in chat, logs,
  result files, commits, notes or messages to other sessions. Report asset / task ids only.
- **The ledger is the only count.** The MCP has no balance or quote tool; every charged task goes once by task id into
  `<CharGen root>/_ledger/tripo_studio_credits.json` (outside git, one per account, critic C22 TR2; CharGen writes it
  from your result). The 1,000-credit pool cap and the job's
  `credits_cap` stop you before a submit, never after.
- **Labels, not order**, for every view in and out.
- **One write per intent.** Reusing a key returns the first task (changed arguments are ignored); a deliberately new try
  is a new job file from CharGen (`__t<try>`), never a hand-made key.
- **Not here:** no image generation or editing exists in the MCP (canvas / API route for S1, 45-degree views, flats,
  swatches); no Tripo rig, motion or retarget for CharGen characters (MetaHuman skeleton and DNA face rig; doc 14 s3);
  no Smart Mesh P1 / P2 (nothing consumes a low-poly AI mesh); MCP-made assets are invisible in the Studio web library.
- Reference credits (v0.1.11, an estimate, not the charge): multiview HD v3.5 30, 2K texture +10, 4K +20, PBR +5,
  detailed geometry +15, segmentation 40, smart low-poly 30, rig 20, retarget 10, image upscale 10; multiview images,
  split, import, export, copy, completion 0 (paid-plan features; export quota-bound on low plans).
