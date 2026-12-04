#!/usr/bin/env python3.13
"""capture_review.py — drive the whole studio capture from one command.

Talks straight to the in-editor MCP server over HTTP (see mcp_http.py), so it needs
no MCP tools registered in the agent session and no base64 ever touches a context.

It spawns its own lighting rig + floor, spawns the review meshes, generates the pose
manifest from their union bounds, captures every pose to PNG + web JPEG, then removes
everything it spawned. The level is never saved.

  capture_review.py --out DIR --meshes /Game/A/SM_X,/Game/A/SM_Y --name Cloth
  capture_review.py --out DIR --meshes ... --test      # one frame, scene left standing
  capture_review.py --out DIR --actors <refPath,...>   # in-place: review actors already placed

Why the rig is spawned per run: /Game/Aachen/Maps/L_AssetReview reloads EMPTY. Its AR_KeyLight /
AR_FillLight / AR_SkyLight / AR_Floor went into external actor packages (OFPA) that never
persisted, so every capture came back pure black. Spawning the rig at runtime needs no save
and cannot rot.
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mcp_http as mcp  # noqa: E402

SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACTOR = "editor_toolset.toolsets.actor.ActorTools"
APP = "EditorToolset.EditorAppToolset"
PY = sys.executable
HERE = os.path.dirname(os.path.abspath(__file__))

SID = None
LOG = None


def log(*a):
    msg = " ".join(str(x) for x in a)
    print(msg, flush=True)
    if LOG:
        LOG.write(msg + "\n")
        LOG.flush()


def rv(toolset, tool, args, timeout=300):
    return mcp.value_of(mcp.call_tool(toolset, tool, args, sid=SID, timeout=timeout), tool)


def xf(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    return {"location": {"x": loc[0], "y": loc[1], "z": loc[2]},
            "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
            "scale": {"x": scale[0], "y": scale[1], "z": scale[2]}}


JPEGS = []   # sips runs alongside the next capture instead of blocking it


def capture(shot, out_dir, name=None):
    loc = shot["location"]
    p, y, r = shot["rotation"]
    res = rv(APP, "CaptureViewport", {
        "captureTransform": xf(tuple(loc), (p, y, r)),
        "bShowUI": False,
        "annotations": {"gridSpacing": 0, "gridExtent": 0, "gridHeight": 0,
                        "maxLabelDistance": 0, "classFilter": None, "maxLabels": 0}})
    base = name or f"{shot['id']}_{shot['name']}"
    png = os.path.join(out_dir, base + ".png")
    raw = base64.b64decode(res["image"]["data"])
    with open(png, "wb") as f:
        f.write(raw)
    jpg_dir = out_dir if name else os.path.join(out_dir, "web")
    JPEGS.append(subprocess.Popen(
        ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "58", "-Z", "1200",
         png, "--out", os.path.join(jpg_dir, base + ".jpg")],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    return len(raw)


def finish_jpegs():
    for p in JPEGS:
        p.wait()
    JPEGS.clear()


def main():
    global SID, LOG
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--meshes", default="", help="comma-separated mesh package paths to spawn")
    ap.add_argument("--actors", default="", help="in-place mode: comma-separated actor refPaths")
    ap.add_argument("--name", default="Subject")
    ap.add_argument("--stage", default="/Game/Aachen/Maps/L_AssetReview")
    ap.add_argument("--no-rig", action="store_true", help="use the level's own lighting")
    ap.add_argument("--test", action="store_true", help="one frame only, leave the scene up")
    ap.add_argument("--selection", action="store_true",
                    help="take the subject from the editor's current selection: level actors if any "
                         "are selected, else the assets selected in the content browser")
    a = ap.parse_args()

    os.makedirs(os.path.join(a.out, "web"), exist_ok=True)
    LOG = open(os.path.join(a.out, "run.log"), "a", encoding="utf-8")
    log(f"=== asset-review {'TEST' if a.test else 'run'} @ {time.strftime('%H:%M:%S')} -> {a.out}")
    SID = mcp.session()
    if not SID:
        log("ERROR: no MCP session — is the editor running with the MCP plugin on port 8000?")
        return 2

    if a.selection and not (a.actors or a.meshes):
        sel_actors = rv(APP, "GetSelectedActors", {}) or []
        if sel_actors:
            a.actors = ",".join(x["refPath"] for x in sel_actors)
            log(f"selection: {len(sel_actors)} level actor(s) -> in-place review")
        else:
            sel_assets = rv(APP, "GetSelectedAssets", {}) or []
            if not sel_assets:
                log("ERROR: nothing selected. Select the actor in the level, or the mesh in the "
                    "content browser, then run again.")
                return 2
            a.meshes = ",".join(sel_assets)
            log(f"selection: {len(sel_assets)} content-browser asset(s) -> studio review")

    in_place = bool(a.actors)
    cur = str(rv(SCENE, "get_current_level", {}))
    log("current level:", cur)
    if not in_place and cur != a.stage:
        # load_level refuses a level that is already open with unsaved changes
        rv(SCENE, "load_level", {"level_path": a.stage}, timeout=600)
        log("loaded stage", a.stage)

    spawned = []

    def add_asset(path, name, x, snap=False):
        r = rv(SCENE, "add_to_scene_from_asset",
               {"asset_path": path, "name": name, "xform": x, "snap_to_ground": snap}, timeout=600)
        rp = r["refPath"] if isinstance(r, dict) else r
        spawned.append(rp)
        return rp

    def add_class(cls, name, x):
        r = rv(SCENE, "add_to_scene_from_class",
               {"actor_type": {"refPath": cls}, "name": name, "xform": x}, timeout=600)
        rp = r["refPath"] if isinstance(r, dict) else r
        spawned.append(rp)
        return rp

    try:
        # Only ever delete actors inside the disposable stage level. Running this sweep in a
        # user level would silently destroy their scene.
        if not in_place and str(rv(SCENE, "get_current_level", {})) == a.stage:
            # clear anything an interrupted run left behind
            for act in (rv(SCENE, "find_actors",
                           {"name": "", "tag": "", "collision_channels": []}) or []):
                leaf = act["refPath"].split(".")[-1]
                if leaf.startswith(("StaticMeshActor", "DirectionalLight", "SkyLight",
                                    "SkyAtmosphere", "ExponentialHeightFog")):
                    rv(SCENE, "remove_from_scene", {"actor": act})
                    log("cleared leftover", leaf)

        if not a.no_rig and not in_place:
            # A DirectionalLight's and a SkyLight's POSITION does not affect their lighting
            # (only rotation does) -> park them 500 m under the floor so their editor
            # billboard sprites can never land in a shot.
            add_class("/Script/Engine.DirectionalLight", "AR_Sun", xf((0, 0, -50000), (-42.0, -130.0, 0.0)))
            add_class("/Script/Engine.SkyAtmosphere", "AR_Atmosphere", xf((0, 0, -50000)))
            add_class("/Script/Engine.SkyLight", "AR_Ambient", xf((0, 0, -50000)))
            add_asset("/Engine/BasicShapes/Plane", "AR_Floor", xf((0, 0, 0), (0, 0, 0), (40, 40, 1)))
            log("lighting rig up (sun + atmosphere + skylight parked at z=-50000, 40 m floor)")

        # subjects: spawned meshes, or actors already in the level
        targets = []
        if in_place:
            targets = [p.strip() for p in a.actors.split(",") if p.strip()]
        else:
            for m in [p.strip() for p in a.meshes.split(",") if p.strip()]:
                targets.append(add_asset(m, f"Review_{m.split('/')[-1]}", xf()))

        mn = {"x": 1e9, "y": 1e9, "z": 1e9}
        mx = {"x": -1e9, "y": -1e9, "z": -1e9}
        for rp in targets:
            b = rv(ACTOR, "get_actor_bounds", {"actor": {"refPath": rp}})
            for k in "xyz":
                mn[k] = min(mn[k], b["min"][k])
                mx[k] = max(mx[k], b["max"][k])
            log(f"subject {rp.split('.')[-1]}: z[{b['min']['z']:.1f},{b['max']['z']:.1f}]")
        log("union bounds", {k: round(mn[k], 1) for k in "xyz"}, {k: round(mx[k], 1) for k in "xyz"})

        man_path = os.path.join(a.out, "manifest.json")
        r = subprocess.run([PY, os.path.join(HERE, "gen_poses.py"),
                            f"--min={mn['x']},{mn['y']},{mn['z']}",
                            f"--max={mx['x']},{mx['y']},{mx['z']}",
                            "--name", a.name, "--mesh", a.meshes or a.actors,
                            "--level", a.stage.split("/")[-1], "--out", man_path],
                           capture_output=True, text=True)
        log("gen_poses:", (r.stderr or r.stdout).strip()[:200])
        shots = json.load(open(man_path, encoding="utf-8"))["shots"]

        if a.test:
            kb = capture(shots[0], a.out, name="_lighting_test") // 1024
            finish_jpegs()
            log(f"test frame {kb} KB -> {a.out}/_lighting_test.png (scene left standing)")
            return 0

        ok = 0
        t_start = time.time()
        for s in shots:
            t0 = time.time()
            kb = capture(s, a.out) // 1024
            ok += 1
            log(f"[{ok}/{len(shots)}] {s['id']}_{s['name']}  {kb} KB  {time.time()-t0:.1f}s")
        finish_jpegs()
        log(f"=== done: {ok}/{len(shots)} shots in {time.time()-t_start:.0f}s -> {a.out}")
        return 0 if ok == len(shots) else 1
    finally:
        if not a.test:
            for rp in reversed(spawned):
                try:
                    rv(SCENE, "remove_from_scene", {"actor": {"refPath": rp}})
                except Exception as e:
                    log("cleanup failed", rp.split(".")[-1], e)
            if spawned:
                log("scene cleaned (level never saved)")


if __name__ == "__main__":
    sys.exit(main())
