#!/usr/bin/env python3
"""
gen_poses.py — turn an actor's world-space bounding box into a capture plan.

Given the AABB of a garment/model standing in the level, emit a manifest of
camera poses: a full 8-view orbit plus component close-ups (head/cap, collar &
shoulders, front, sleeves & cuffs, surface macro, hem). Framing is derived from
the bounds, so the same plan works for any model — a tall gown, a short jacket,
a helmet — not just the robe it was tuned on.

Assumptions
-----------
* The editor viewport / CaptureViewport FOV is 90° horizontal (UE default).
  Pass --fov to rescale distances if your viewport differs.
* "Front" is the thinner horizontal axis by default (garments are usually thin
  front-to-back, wide across the shoulders). Override with --front +Y/-Y/+X/-X.

Usage
-----
  gen_poses.py --min X,Y,Z --max X,Y,Z --name Cloth \
      [--mesh SKM_RotrudCrimsonGown_RENDER] [--level L_RotrudXR2_Creator] [--engine "UE 5.8"] \
      [--front auto] [--fov 90] [--aspect 1.715] --out manifest.json

The manifest feeds capture (rotation/location per shot), then decode_captures.py
(image names = "<id>_<name>"), then build_gallery.py.
"""
import argparse, json, math, sys

# --- tunable framing fractions (of model height H) -------------------------
ORBIT_MARGIN   = 1.30   # padding on the full-body orbit radius
# vertical target heights, as fraction of H measured from the bottom (z0)
Z_HEAD    = 0.91        # cap / head band centre
Z_COLLAR  = 0.80        # collar & shoulder cape
Z_CHEST   = 0.62        # upper front
Z_MID     = 0.52        # sleeve mid-height
Z_LOWER   = 0.28        # lower front
Z_HEM     = 0.06        # hem band
# close-up camera distances, as fraction of H
D_HEAD, D_COLLAR, D_SHOULDER, D_CHEST, D_LOWER = 0.38, 0.30, 0.35, 0.38, 0.38
D_SLEEVE, D_CUFF, D_SEAM, D_SURFACE, D_HEM     = 0.43, 0.27, 0.32, 0.22, 0.38
# lateral offsets along the shoulder axis, as fraction of shoulder width W
S_SHOULDER, S_SLEEVE, S_CUFF, S_SEAM = 0.26, 0.30, 0.40, 0.14

AXIS = {"+X": (1, 0, 0), "-X": (-1, 0, 0), "+Y": (0, 1, 0), "-Y": (0, -1, 0)}


def look_rot(cam, tgt):
    """UE (pitch,yaw,roll) so a camera at `cam` looks at `tgt`."""
    dx, dy, dz = tgt[0] - cam[0], tgt[1] - cam[1], tgt[2] - cam[2]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return [round(pitch, 2), round(yaw, 2), 0.0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min", required=True, help="x,y,z of bounds min")
    ap.add_argument("--max", required=True, help="x,y,z of bounds max")
    ap.add_argument("--name", required=True)
    ap.add_argument("--mesh", default="")
    ap.add_argument("--level", default="")
    ap.add_argument("--engine", default="UE 5.8")
    ap.add_argument("--front", default="auto", choices=["auto", "+X", "-X", "+Y", "-Y"])
    ap.add_argument("--fov", type=float, default=90.0, help="horizontal FOV in degrees")
    ap.add_argument("--aspect", type=float, default=2008 / 1171)
    ap.add_argument("--out", default="-")
    a = ap.parse_args()

    mn = [float(v) for v in a.min.split(",")]
    mx = [float(v) for v in a.max.split(",")]
    C = [(mn[i] + mx[i]) / 2 for i in range(3)]
    sx, sy, sz = (mx[i] - mn[i] for i in range(3))
    z0, z1, H = mn[2], mx[2], sz

    # front axis = thinner horizontal unless overridden
    front = a.front
    if front == "auto":
        front = "+Y" if sy <= sx else "+X"
    fu = AXIS[front]
    horiz_front = "Y" if front in ("+Y", "-Y") else "X"
    # shoulder axis is the other world horizontal; su = its +unit
    su = (1, 0, 0) if horiz_front == "Y" else (0, 1, 0)
    W = sx if horiz_front == "Y" else sy        # shoulder width
    D = sy if horiz_front == "Y" else sx        # depth (front-to-back)

    # framing radius for the full-body orbit at the given FOV
    hhalf = math.radians(a.fov / 2)
    vhalf = math.atan(math.tan(hhalf) / a.aspect)
    d_w = (W / 2) / math.tan(hhalf)
    d_h = (H / 2) / math.tan(vhalf)
    R = max(d_w, d_h) * ORBIT_MARGIN + D / 2

    def p(*, s=0.0, f=0.0, z, from_center=True):
        """point at shoulder-offset s (along su), front-offset f (along fu), height z."""
        base = C if from_center else C
        return [base[0] + su[0]*s + fu[0]*f,
                base[1] + su[1]*s + fu[1]*f,
                z]

    shots = []

    def add(section, name, label, cam, tgt):
        shots.append({
            "id": f"{len(shots)+1:02d}", "name": name, "section": section,
            "label": label,
            "location": [round(v, 2) for v in cam],
            "rotation": look_rot(cam, tgt),
        })

    # ---- Overview: 8-view orbit ------------------------------------------
    def norm2(x, y):
        m = math.hypot(x, y) or 1.0
        return x/m, y/m
    dirs = [
        ("front",       "Front",            fu[0], fu[1]),
        ("front_right", "Front ¾ (right)", *norm2(fu[0]+su[0], fu[1]+su[1])),
        ("right",       "Right side",       su[0], su[1]),
        ("back_right",  "Back ¾ (right)",  *norm2(-fu[0]+su[0], -fu[1]+su[1])),
        ("back",        "Back",             -fu[0], -fu[1]),
        ("back_left",   "Back ¾ (left)",   *norm2(-fu[0]-su[0], -fu[1]-su[1])),
        ("left",        "Left side",        -su[0], -su[1]),
        ("front_left",  "Front ¾ (left)",  *norm2(fu[0]-su[0], fu[1]-su[1])),
    ]
    tgtO = [C[0], C[1], C[2]]
    for name, label, dx, dy in dirs:
        cam = [C[0] + dx*R, C[1] + dy*R, C[2]]
        add("Overview", name, label, cam, tgtO)

    zc = lambda fr: z0 + fr*H  # height at fraction fr

    # ---- Head / Cap ------------------------------------------------------
    hz = zc(Z_HEAD)
    add("Head / Cap", "cap_front", "Front",
        p(f=+D_HEAD*H, z=hz), p(z=hz))
    add("Head / Cap", "cap_side", "Side",
        p(s=-(W/2 + D_HEAD*H), z=hz), p(z=hz))
    add("Head / Cap", "cap_back", "Back",
        p(f=-D_HEAD*H, z=hz), p(z=hz))
    add("Head / Cap", "cap_top", "Top‑down",
        p(f=+0.27*H, z=z1 + 0.34*H), p(z=z1 - 0.05*H))

    # ---- Collar & Shoulders ---------------------------------------------
    cz = zc(Z_COLLAR)
    add("Collar & Shoulders", "collar_front", "Front (collar & cape)",
        p(f=+D_COLLAR*H, z=cz), p(z=cz))
    add("Collar & Shoulders", "shoulder_left", "Left shoulder",
        p(s=-S_SHOULDER*W, f=+D_SHOULDER*H, z=cz), p(s=-S_SHOULDER*W, z=cz))
    add("Collar & Shoulders", "shoulder_right", "Right shoulder",
        p(s=+S_SHOULDER*W, f=+D_SHOULDER*H, z=cz), p(s=+S_SHOULDER*W, z=cz))
    add("Collar & Shoulders", "collar_back", "Back",
        p(f=-D_COLLAR*H, z=cz), p(z=cz))

    # ---- Front -----------------------------------------------------------
    add("Front", "chest", "Chest / upper front",
        p(f=+D_CHEST*H, z=zc(Z_CHEST)), p(z=zc(Z_CHEST)))
    add("Front", "lower", "Lower front",
        p(f=+D_LOWER*H, z=zc(Z_LOWER)), p(z=zc(Z_LOWER)))

    # ---- Sleeves & Cuffs -------------------------------------------------
    mz = zc(Z_MID)
    add("Sleeves & Cuffs", "sleeve_left", "Left sleeve",
        p(s=-S_SLEEVE*W, f=+D_SLEEVE*H, z=mz), p(s=-S_SLEEVE*W, z=mz))
    add("Sleeves & Cuffs", "cuff_left", "Left cuff",
        p(s=-S_CUFF*W, f=+D_CUFF*H, z=mz+8), p(s=-S_CUFF*W, z=mz-2))
    add("Sleeves & Cuffs", "sleeve_right", "Right sleeve",
        p(s=+S_SLEEVE*W, f=+D_SLEEVE*H, z=mz), p(s=+S_SLEEVE*W, z=mz))
    add("Sleeves & Cuffs", "cuff_right", "Right cuff",
        p(s=+S_CUFF*W, f=+D_CUFF*H, z=mz+8), p(s=+S_CUFF*W, z=mz-2))
    add("Sleeves & Cuffs", "seam_left", "Arm / shoulder seam",
        p(s=-S_SEAM*W, f=+D_SEAM*H, z=zc(0.71)), p(s=-S_SEAM*W, z=zc(0.71)))

    # ---- Surface ---------------------------------------------------------
    add("Surface", "surface_macro", "Material macro",
        p(f=+D_SURFACE*H, z=zc(0.49)), p(z=zc(0.49)))

    # ---- Hem -------------------------------------------------------------
    hemz = zc(Z_HEM)
    add("Hem", "hem_front", "Front (floor line)",
        p(f=+D_HEM*H, z=hemz+18), p(z=hemz-2))
    add("Hem", "hem_back", "Back",
        p(f=-D_HEM*H, z=hemz+18), p(z=hemz-2))
    add("Hem", "hem_side", "Side profile",
        p(s=-(W/2 + 0.35*W), z=hemz+18), p(z=hemz-2))
    add("Hem", "hem_underside", "Underside / open bottom",
        p(f=+D_HEM*H, z=z0-3), p(z=hemz))

    sections = []
    for s in shots:
        if s["section"] not in sections:
            sections.append(s["section"])

    manifest = {
        "asset": {"name": a.name, "mesh": a.mesh, "level": a.level, "engine": a.engine},
        "bounds": {"min": mn, "max": mx},
        "center": [round(v, 2) for v in C],
        "front_axis": front,
        "fov": a.fov,
        "orbit_radius": round(R, 1),
        "sections": sections,
        "shots": shots,
    }
    out = json.dumps(manifest, indent=2, ensure_ascii=False)
    if a.out == "-":
        print(out)
    else:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(out)
        print(f"wrote {a.out}: {len(shots)} shots, radius {R:.0f}, front {front}", file=sys.stderr)


if __name__ == "__main__":
    main()
