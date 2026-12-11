---
name: splat-compare-link
description: "Give the operator a working link to compare AachenUnreal splat sets side by side: put the sets under Saved/SplatView with a .compare.json manifest, serve them on :8793 (launch entry splat-view), and hand out the localhost deep link plus the GLASSWORKS staging link. Use whenever a splat result should be shown, compared or shared, instead of hand-made pages or loose screenshots. · v2026-12-11 11:09"
---

# Splat compare link

The viewer and its manifest are documented in `docs/splat/111-splat-compare-viewer.md`: section 2 (controls and URL
parameters), 3 (manifest format), 4 (serving), 7 (region strip), 8.1 (the GLASSWORKS wrapper). The operator prefers this
viewer for comparing methods (2026-12-01); the Android Preview twin only when asked or for device ms.

## Steps

1. **Data.** Each set's per-frame export goes under `Saved/SplatView/<take>/<set>/` (not in git). Keep the oracle set in
   the same take folder so "best vs oracle" works.
2. **Manifest.** Write or extend `<take>/<take>.compare.json` (doc 111 section 3): one entry per set with a short name
   and a full label that carries the gate numbers (te / hold / region rows, see `splat-gate`). With `serve.py` running,
   `POST /api/manifest` writes a new manifest only; never overwrite one another session made.
3. **Serve.** `bash Scripts/rotrud_splat/web/splat_compare/install.sh` once, then the `splat-view` entry of
   `.claude/launch.json` (port 8793, root `Saved/SplatView`, `serve.py` gives the folder list and `/api/ls`).
4. **Open it yourself before sending.** Load the link, check every set draws and the frame strip plays; a 404 shows
   "This comparison file was not found."
5. **Links.** Local: `http://localhost:8793/app/?m=/<take>/<take>.compare.json` plus view parameters (`l=side|grid|wipe|flip|diff`,
   `hide=`, `ab=`, `cam=`, `f=`, `bg=`; copy the exact form with the viewer's `C` button). Staging (operator, any
   machine): `https://staging.zaubarglassworks.com/splat-compare-lab?m=/<take>/<take>.compare.json&...` - works only
   once the wrapper passes the query through (doc 111 section 8.1); if it lands on the list, send the local link and
   say so.

## Report

The link(s), what each set is (one line, with its gate numbers), the frame range, and which view the link opens. Use
`bg=black` (or the viewer's black background) when comparing against a bake or device image.
