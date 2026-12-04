#!/bin/zsh
# Asset Review — one-click / drag-and-drop launcher.
#
#   • Double-click it            -> reviews whatever is SELECTED in the Unreal editor
#                                   (a level actor if one is selected, otherwise the mesh
#                                    selected in the Content Browser)
#   • Drag .uasset file(s) onto it in Finder -> reviews those meshes
#   • Drag a FOLDER onto it      -> reviews every .uasset in it as one assembled subject
#
# Produces /Volumes/AachenAPFS/AssetReviews/<Name>_Review_<date>/ with 28 studio shots,
# a self-contained gallery HTML, and opens the gallery when it is done.
#
# Requirements: the AachenUnreal editor running (its MCP server answers on port 8000).

set -u
PY=/opt/homebrew/bin/python3.13
HERE="${0:A:h}"
SCRIPTS="$HERE/scripts"
PROJECT=/Volumes/AachenAPFS/AachenUnreal
REVIEWS=/Volumes/AachenAPFS/AssetReviews          # never ~/Desktop, never T7

banner() { print -P "%F{cyan}▸ $*%f"; }
fail()   { print -P "%F{red}✗ $*%f"; print ""; print "Press return to close."; read -r _; exit 1; }

banner "Asset Review"

[[ -d /Volumes/AachenAPFS ]] || fail "AachenAPFS is not mounted — mount it and run again."
[[ -x $PY ]] || fail "python3.13 not found at $PY"

# --- is the editor up? -------------------------------------------------------
if ! curl -s -o /dev/null -m 5 http://127.0.0.1:8000/mcp; then
  fail "No answer from the Unreal MCP server on port 8000.\n  Open the AachenUnreal editor and try again."
fi

# --- work out the subject ----------------------------------------------------
# A dropped path like <project>/Content/Aachen/Shared/Outfits/Outfit_RotrudCrimsonGown/Meshes/SKM_RotrudCrimsonGown_RENDER.uasset
# becomes the package path /Game/Aachen/Shared/Outfits/Outfit_RotrudCrimsonGown/Meshes/SKM_RotrudCrimsonGown_RENDER.
to_package() {
  local p="${1:A}"
  p="${p#$PROJECT/Content/}"
  p="${p%.uasset}"
  print -- "/Game/$p"
}

meshes=()
for arg in "$@"; do
  if [[ -d "$arg" ]]; then
    for f in "$arg"/*.uasset(N); do meshes+=("$(to_package "$f")"); done
  elif [[ -f "$arg" ]]; then
    meshes+=("$(to_package "$arg")")
  fi
done

if (( ${#meshes} )); then
  name="${meshes[1]:t}"
  subject_args=(--meshes "${(j:,:)meshes}")
  banner "Subject: ${#meshes} mesh(es) — ${(j:, :)meshes}"
else
  name="Selection"
  subject_args=(--selection)
  banner "Subject: the editor's current selection"
fi

OUT="$REVIEWS/${name}_Review_$(date +%Y-%m-%d_%H%M)"
mkdir -p "$OUT" || fail "cannot create $OUT"
banner "Output: $OUT"

# --- 1. one test frame, so a broken setup costs 2 s instead of the whole run -----
banner "Test frame…"
$PY "$SCRIPTS/capture_review.py" --out "$OUT" --name "$name" "${subject_args[@]}" --test \
  || fail "test frame failed — see $OUT/run.log"
[[ -f "$OUT/_lighting_test.png" ]] || fail "no test frame was written — see $OUT/run.log"
# AR_NONINTERACTIVE=1 skips the confirmation and the window pop-ups (scripted runs)
if [[ "${AR_NONINTERACTIVE:-0}" != "1" ]]; then
  open "$OUT/_lighting_test.png"
  print ""
  print -P "%F{yellow}Look at the frame that just opened.%f"
  print -n "Continue with all 28 shots? [Y/n] "
  read -r answer
  [[ "$answer" == (n|N|no|NO) ]] && { print "Stopped. Nothing else was written."; exit 0; }
fi

# --- 2. the full capture -----------------------------------------------------
banner "Capturing 28 shots (~40 s)…"
$PY "$SCRIPTS/capture_review.py" --out "$OUT" --name "$name" "${subject_args[@]}" \
  || fail "capture failed — see $OUT/run.log"

shots=$(ls "$OUT"/[0-9]*.png 2>/dev/null | wc -l | tr -d ' ')
[[ "$shots" -ge 1 ]] || fail "no shots were written — see $OUT/run.log"
banner "$shots shots captured"

# --- 3. the gallery ----------------------------------------------------------
banner "Building the gallery…"
html="$OUT/${name}-review.html"
$PY "$SCRIPTS/build_gallery.py" --manifest "$OUT/manifest.json" --imgdir "$OUT/web" \
    --out "$html" --title "$name — 3D Asset Review" \
    ${$(test -f "$OUT/findings.json" && print -- --findings "$OUT/findings.json"):-} \
  || fail "gallery build failed"

rm -f "$OUT/_lighting_test.png" "$OUT/_lighting_test.jpg"
print ""
print -P "%F{green}✓ Done — $shots shots%f"
print "  Gallery: $html"
print "  Folder : $OUT"
print ""
print "To publish it as a shareable link, ask Claude: \"publish $html as an artifact\"."
if [[ "${AR_NONINTERACTIVE:-0}" != "1" ]]; then
  open "$html"
  print "Press return to close."
  read -r _
fi
