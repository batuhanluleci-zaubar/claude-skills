#!/usr/bin/env python3
"""The lead's listener: run it in the background, always. It ends, and so wakes the lead, at the first of:

  a box line with BLOCKED, FREE, FAULT or "needs: yes ..." (box.sh put)    any other box line, 5 minutes after it (LISTEN_BATCH): they come together
  a worker whose turn has ended and who took no step for QUIET minutes, unless its last put said until=HH:MM and that is still to come
  the DEADLINE. Every wake also names each session over LEAD_FULL tokens, once (`! FULL`).

  listen.py [QUIET] [DEADLINE] [HEAD ...]     with groups: only the heads' lines wake it. Minutes, default 16 and 20: a worker's own waking command comes within 15.
                                   Start it again FIRST at every wake, then act. A second one ends at once.

The lines it prints count as read. Each silence is told once, until that worker works again. Workers, .lead/ and idle-ignore: as in idle.py.
"""
import fcntl, json, os, re, subprocess, sys, time
from pathlib import Path
from idle import FULL, WINDOW_MIN, context, git, last_step, session_log, workers

BOX = Path(__file__).with_name("box.sh")
URGENT = re.compile(r"\b(BLOCKED|FREE|FAULT)\b|needs: *yes")


def box(*a):
    out = subprocess.run(["bash", str(BOX), *a], capture_output=True, encoding="utf8", errors="replace").stdout
    return [l for l in out.splitlines() if l and not l.startswith("! ")]


def ended(folder):
    """The session's last word closed its turn: no tool is running, nobody has written to it since."""
    path = session_log(folder)
    if not path:
        return False
    with open(path, "rb") as f:
        f.seek(max(0, os.path.getsize(path) - 400_000))
        rows = f.read().decode("utf8", "replace").splitlines()
    for row in reversed(rows):
        try:
            d = json.loads(row)
        except ValueError:
            continue
        if d.get("type") in ("assistant", "user"):
            return d["type"] == "assistant" and (d.get("message") or {}).get("stop_reason") not in (None, "tool_use", "pause_turn")   # an API error ends it with stop_sequence
    return False


def projects():
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"


def log_folder(tree):
    return projects() / re.sub(r"[^A-Za-z0-9]", "-", tree)


def waits(lead, name, now):
    """Its last put said until=HH:MM, and that is still to come."""
    inbox = Path(os.environ.get("LEAD_BOX") or lead / "inbox")
    try:
        return float((inbox / f".until_{name}").read_text()) > now
    except (OSError, ValueError):
        return False


def full(lead, told):
    out, now = [], time.time()
    for tree, name in workers(lead):
        folder = log_folder(tree)
        step = last_step(folder, now)
        if not step or now - step > WINDOW_MIN * 60:
            continue
        log, size = session_log(folder), context(folder)
        if size > FULL and told.get("full " + tree) != log:
            told["full " + tree] = log
            inbox = Path(os.environ.get("LEAD_BOX") or lead / "inbox") / f".name_{name}"
            line = f"! FULL {name} {size // 1000}k: "
            if inbox.exists():
                who = inbox.read_text().strip()
                box("to", who, "LEAD", "FULL: at this piece's end write your page, put FREE and stop; a fresh session goes on")
                out.append(line + f"{who} reads it at its next put; a fresh session takes its next piece")
            else:
                out.append(line + "it has no box name: tell it with one message to stop at its piece's end")
    return out


def silent(lead, quiet, told):
    out, now = [], time.time()
    for tree, name in workers(lead):
        folder = log_folder(tree)
        step = last_step(folder, now)
        age = (now - step) / 60
        if step and not waits(lead, name, now) and quiet <= age <= WINDOW_MIN and told.get(tree) != step and ended(folder):
            told[tree] = step
            out.append(f"! SILENT {int(age)}m {name}: its turn has ended and nothing woke it: a real piece now, or close it")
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
    heads = ["LEAD", *sys.argv[3:]] if sys.argv[3:] else []
    end = time.time() + deadline * 60
    batch, first = float(os.environ.get("LISTEN_BATCH", "5")) * 60, None
    while True:
        new, quiet_ones, now = box("peek", *heads), silent(lead, quiet, told), time.time()
        first = (first or now) if new else None
        if quiet_ones or now >= end or new and (any(map(URGENT.search, new)) or now - first >= batch):
            out = (box(*heads) if new else []) + quiet_ones
            print("\n".join((out or [f"no event and nobody silent in {deadline:g} minutes"]) + full(lead, told)))
            memory.write_text(json.dumps(told))
            break
        time.sleep(float(os.environ.get("LISTEN_POLL", "10")))
    print("NOW: start listen.py again in the background, then act on these lines")


if __name__ == "__main__":
    main()
