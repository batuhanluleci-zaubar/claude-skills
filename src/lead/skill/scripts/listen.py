#!/usr/bin/env python3
"""The lead's listener: run it in the background, always. It ends, and so wakes the lead, at the first of:

  a box line with BLOCKED, FREE, FAULT or "needs: yes ..." (box.sh put)    any other box line, 5 minutes after it (LISTEN_BATCH): they come together
  a worker whose turn has ended and who took no step for QUIET minutes, unless its last put said until=HH:MM and that is still to come
  a worker without a step for 45 minutes (LISTEN_HUNG) although its turn is open: a card, a dead command, an outage (`! HUNG`)
  the DEADLINE. Every wake also names, once, each session over LEAD_FULL tokens (`! FULL`) and two live worktrees that changed the same file (`! OVERLAP`).
  listen.py off      all workers are closed: the plugin's Stop hook (lead_guard.py) no longer asks this session for a listener.

  listen.py [QUIET] [DEADLINE] [HEAD ...]     with groups: only the heads' lines wake it. Minutes, default 16 and 20: a worker's own waking command comes within 15.
                                   Start it again FIRST at every wake, then act. A second one ends at once.

The lines it prints count as read. Each silence is told once, until that worker works again. Workers, .lead/ and idle-ignore: as in idle.py.
"""
import fcntl, json, os, re, subprocess, sys, time
from pathlib import Path
from idle import FULL, WINDOW_MIN, context, git, last_step, session_log, workers

HUNG = float(os.environ.get("LISTEN_HUNG", "45"))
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
        elif step and not waits(lead, name, now) and HUNG <= age <= WINDOW_MIN and told.get(tree) != step and not ended(folder):
            told[tree] = step
            out.append(f"! HUNG {int(age)}m {name}: no step, its turn is open: a card, a dead command or an outage; read its last step, never stop it on the minutes alone")
    return out


def overlaps(lead, told):
    """Files two live workers both changed since their branches parted, uncommitted ones too; each pair and list of files is told once.
    What came in by a merge or a fast-forward of the default branch is not the worker's change."""
    now, out, live, bases, diffs, loose = time.time(), [], [], {}, {}, {}
    main = (git("worktree", "list", "--porcelain") or git("-C", str(lead.parent), "worktree", "list", "--porcelain")).split("\n")[0][9:]
    default = [c for r in ("HEAD", "origin/HEAD") if (c := git("-C", main, "rev-parse", "--verify", "-q", r).strip())]

    def files(tree, *a):   # committed work is read commit to commit, the rest by `status` without a lock: never the index.lock of a worker's checkout
        out = subprocess.run(["git", "--no-optional-locks", "-C", tree, *a], capture_output=True, encoding="utf8", errors="replace").stdout
        return {f.strip("\n") for f in out.split("\0")} - {""}

    def changed(tree, base):
        if tree not in loose:
            loose[tree] = {f[3:] for f in files(tree, "status", "--porcelain", "-z", "-uall", "--no-renames")}
        if (tree, base) not in diffs:
            own = files(tree, "log", "-z", "--first-parent", "--no-merges", "--format=", "--name-only", base + "..HEAD", "--not", *default)
            diffs[tree, base] = own and own & files(tree, "diff", "-z", "--name-only", "--no-renames", base, "HEAD")
        return diffs[tree, base] | loose[tree]

    for tree, name in workers(lead):
        if now - last_step(log_folder(tree), now) < WINDOW_MIN * 60:
            live.append((tree, name, git("-C", tree, "rev-parse", "HEAD").strip()))
    for i, (ta, a, ha) in enumerate(live):
        for tb, b, hb in live[i + 1:]:
            if (ha, hb) not in bases:
                bases[ha, hb] = ha if ha == hb else git("-C", ta, "merge-base", ha, hb).strip()
            base = bases[ha, hb]
            both = base and sorted(changed(ta, base) & changed(tb, base))
            if both and told.get(f"both {ta} {tb}") != both:
                told[f"both {ta} {tb}"] = both
                out.append(f"! OVERLAP {a} + {b}: {', '.join(both[:5])}{' ...' if len(both) > 5 else ''}: one owner pushes first, the other merges it")
    return out


def main():
    quiet, deadline = (float(a) if a else d for a, d in zip(([] if sys.argv[1:] == ["off"] else sys.argv[1:]) + ["", ""], (16, 20)))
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
    owner, me = lead / ".listen_owner", os.environ.get("CLAUDE_CODE_SESSION_ID")
    tree = os.path.basename(git("rev-parse", "--show-toplevel").strip())
    if me and owner.exists() and owner.read_text().strip() != me and (Path(os.environ.get("LEAD_BOX") or lead / "inbox") / f".name_{tree}").exists():
        sys.exit(f"listen: {tree} is a worker's worktree and another session leads: only the lead listens (it is gone: delete {owner})")
    if sys.argv[1:] == ["off"]:
        owner.unlink(missing_ok=True)
        return
    lock = open(lead / ".listen_lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit("already listening: nothing to start")
    if me:
        owner.write_text(me)
    heads = ["LEAD", *sys.argv[3:]] if sys.argv[3:] else []
    end = time.time() + deadline * 60
    batch, first = float(os.environ.get("LISTEN_BATCH", "5")) * 60, None
    while True:
        if me and not owner.exists():
            return print("listener off: all workers are closed")
        new, quiet_ones, now = box("peek", *heads), silent(lead, quiet, told), time.time()
        first = (first or now) if new else None
        if quiet_ones or now >= end or new and (any(map(URGENT.search, new)) or now - first >= batch):
            seen = full(lead, told) + overlaps(lead, told)      # before the box: reading it marks its lines as read
            out = (box(*heads) if new else []) + quiet_ones
            print("\n".join((out or [f"no event and nobody silent in {deadline:g} minutes: which goal in START-HERE.md has not moved?"]) + seen))
            memory.write_text(json.dumps(told))
            break
        time.sleep(float(os.environ.get("LISTEN_POLL", "10")))
    print("NOW: start listen.py again in the background, then act on these lines")


if __name__ == "__main__":
    main()
