#!/usr/bin/env python3
"""
decode_captures.py — turn CaptureViewport result files into named PNGs + web JPEGs.

CaptureViewport returns a ~1-4 MB base64 PNG which the agent harness spills to a
tool-result .txt file (one per call). This script pairs those files, IN CAPTURE
ORDER, with the manifest's shots and writes "<id>_<name>.png" plus a compressed
"web/<id>_<name>.jpg" (via macOS `sips`).

Usage
-----
  decode_captures.py --manifest manifest.json --out DIR \
      --paths paths.txt              # one tool-result .txt path per line, in order
      [--jpeg 58,1200]               # jpeg quality, max dimension

The Nth path must correspond to the Nth shot in the manifest — capture in
manifest order and record the returned file paths in that same order.
"""
import argparse, base64, os, re, subprocess, sys, json

B64 = re.compile(r'"data"\s*:\s*"([A-Za-z0-9+/=]+)"')


def extract_png(txt_path):
    raw = open(txt_path, "r", encoding="utf-8", errors="replace").read()
    m = B64.search(raw)
    if not m:
        raise ValueError(f"no base64 image in {txt_path}")
    return base64.b64decode(m.group(1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--paths", required=True, help="text file: one result .txt path per line, capture order")
    ap.add_argument("--jpeg", default="58,1200", help="quality,maxdim for web jpgs")
    a = ap.parse_args()

    man = json.load(open(a.manifest, encoding="utf-8"))
    shots = man["shots"]
    paths = [ln.strip() for ln in open(a.paths, encoding="utf-8") if ln.strip()]
    if len(paths) != len(shots):
        sys.exit(f"ERROR: {len(paths)} result files but {len(shots)} shots in manifest — "
                 "capture count must match manifest order.")

    quality, maxdim = a.jpeg.split(",")
    png_dir = a.out
    web_dir = os.path.join(a.out, "web")
    os.makedirs(web_dir, exist_ok=True)
    have_sips = subprocess.run(["which", "sips"], capture_output=True).returncode == 0

    ok = 0
    for shot, txt in zip(shots, paths):
        base = f"{shot['id']}_{shot['name']}"
        png = os.path.join(png_dir, base + ".png")
        try:
            data = extract_png(txt)
        except Exception as e:
            print(f"FAIL {base}: {e}", file=sys.stderr); continue
        with open(png, "wb") as f:
            f.write(data)
        if have_sips:
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", quality,
                            "-Z", maxdim, png, "--out", os.path.join(web_dir, base + ".jpg")],
                           capture_output=True)
        ok += 1
        print(f"ok {base} ({len(data)} bytes)")

    print(f"--- decoded {ok}/{len(shots)} → {png_dir}"
          + ("" if have_sips else "  (sips not found: web JPEGs skipped)"), file=sys.stderr)


if __name__ == "__main__":
    main()
