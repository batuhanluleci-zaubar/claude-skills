#!/usr/bin/env python3
"""The lead's listener: run it in the background, always. It ends, and so wakes the lead, at the first of:

  a new box line (box.sh put: a worker's event)    a worker whose turn has ended and who took no step for QUIET minutes
  a worker whose last call read more than LEAD_FULL tokens    a DEADLINE without any of them

  listen.py [QUIET] [DEADLINE]     minutes, default 16 and 20: a worker's own waking command comes within 15.
                                   Start it again FIRST at every wake, then act. A second one ends at once.

The lines it prints count as read. Each silence is told once, until that worker works again. Workers, .lead/ and idle-ignore: as in idle.py.
"""
import fcntl, json, os, re, subprocess, sys, time
from pathlib import Path
from idle import FULL, WINDOW_MIN, context, git, last_step

BOX = Path(__file__).with_name("box.sh")


def box(*a):
    out = subprocess.run(["bash", str(BOX), *a], capture_output=True, text=True).stdout
    return [l for l in out.splitlines() if l and not l.startswith("! ")]


def ended(folder):
    """The session's last word closed its turn: no tool is running, nobody has written to it since."""
    logs = [os.path.join(folder, n) for n in (os.listdir(folder) if os.path.isdir(folder) else []) if n.endswith(".jsonl")]
    if not logs:
        return False
    path = max(logs, key=os.path.getmtime)
    with open(path, "rb") as f:
        f.seek(max(0, os.path.getsize(path) - 400_000))
        rows = f.read().decode("utf8", "replace").splitlines()
    for row in reversed(rows):
        try:
            d = json.loads(row)
        except ValueError:
            continue
        if d.get("type") in ("assistant", "user"):
            return d["type"] == "assistant" and (d.get("message") or {}).get("stop_reason") == "end_turn"
    return False


def silent(lead, quiet, told):
    skip = (lead / "idle-ignore").read_text().split() if (lead / "idle-ignore").exists() else []
    projects = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    out, now = [], time.time()
    for tree in [l[9:] for l in git("worktree", "list", "--porcelain").splitlines() if l.startswith("worktree ")][1:]:
        name, folder = os.path.basename(tree), projects / re.sub(r"[^A-Za-z0-9]", "-", tree)
        if any(w in name for w in skip):
            continue
        step = last_step(folder, now)
        age = (now - step) / 60
        size = context(folder) if step and age <= WINDOW_MIN else 0
        if size <= FULL:
            told.pop(name + " full", None)
        elif not told.get(name + " full"):
            told[name + " full"] = 1
            out.append(f"! FULL {size // 1000}k {name}: it ends this step, pushes, writes its page; a fresh worker goes on")
        if step and quiet <= age <= WINDOW_MIN and told.get(name) != step and ended(folder):
            told[name] = step
            out.append(f"! SILENT {int(age)}m {name}: its turn has ended and nothing woke it: a piece now, or close it")
    return out


def main():
    quiet, deadline = (float(a) if a else d for a, d in zip((sys.argv[1:] + ["", ""])[:2], (16, 20)))
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    if not common and "LEAD_DIR" not in os.environ:
        sys.exit("listen: not in a repository")
    lead = Path(os.environ.get("LEAD_DIR") or Path(common).parent / ".lead")
    memory = lead / ".listen_told.json"
    try:
        told = json.loads(memory.read_text())
    except (OSError, ValueError):
        told = {}
    lead.mkdir(exist_ok=True)
    lock = open(lead / ".listen_lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit("already listening: nothing to start")
    end = time.time() + deadline * 60
    while True:
        out = (box() if box("peek") else []) + silent(lead, quiet, told)
        if out:
            memory.write_text(json.dumps(told))
            print("\n".join(out))
            break
        if time.time() >= end:
            print(f"no event and nobody silent in {deadline:g} minutes")
            break
        time.sleep(float(os.environ.get("LISTEN_POLL", "10")))
    print("NOW: start listen.py again in the background, then act on these lines")


if __name__ == "__main__":
    main()
