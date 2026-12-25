#!/usr/bin/env python3
"""Who stands still, which machine is empty: an idle worker writes nothing into the box, so the box never shows it.

  idle.py [MIN]     workers of this repository without a step for MIN minutes (default 8), then one line per machine of look.sh

Before the machines: `! LIST` when fewer free pieces lie in .lead/lists/ than half the workers, `! DEPUTY` when nobody watches the lead (watch.py).
A worker's last step is the newest transcript of its worktree, its subagents' included. Closed sessions: one word of the
worktree's name per line in .lead/idle-ignore. Over 12 hours old counts as closed. Read only.
"""
import calendar, os, re, subprocess, sys, time
from pathlib import Path

WINDOW_MIN = 720


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout


def last_step(folder, now):
    """Seconds since 1970 of the newest step. The file's own time is not enough: an app restart touches every transcript."""
    newest = 0
    for base, _, names in os.walk(folder):
        for n in names:
            path = os.path.join(base, n)
            try:
                if not n.endswith(".jsonl") or os.stat(path).st_mtime < max(newest, now - WINDOW_MIN * 60):
                    continue
                with open(path, "rb") as f:
                    f.seek(max(0, os.path.getsize(path) - 200_000))
                    stamps = re.findall(rb'"timestamp":"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)', f.read())
            except OSError:
                continue
            if stamps:
                newest = max(newest, max(calendar.timegm(time.strptime(s.decode(), "%Y-%m-%dT%H:%M:%S")) for s in stamps))
    return newest


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    if not common and "LEAD_DIR" not in os.environ:
        sys.exit("idle: not in a repository")
    lead = Path(os.environ.get("LEAD_DIR") or Path(common).parent / ".lead")
    skip = lead / "idle-ignore"
    skip = [w for w in skip.read_text().split() if w] if skip.exists() else []
    projects = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    trees = [l[9:] for l in git("worktree", "list", "--porcelain").splitlines() if l.startswith("worktree ")][1:]
    now, seen, still = time.time(), 0, []
    for tree in trees:
        name = os.path.basename(tree)
        step = last_step(projects / re.sub(r"[^A-Za-z0-9]", "-", tree), now)
        age = int((now - step) / 60)
        if not step or age > WINDOW_MIN or any(w in name for w in skip):
            continue
        seen += 1
        if age >= limit:
            still.append((age, name))
    for age, name in sorted(still, reverse=True):
        print(f"! IDLE {age}m {name}: a real piece in this turn, or close it")
    print(f"workers: {seen}, still: {len(still)}")
    if seen > 1:
        free = sum(len(re.findall(r"^- \[ \] ", p.read_text(), re.M)) for p in (lead / "lists").glob("*.md"))
        if free * 2 < seen:
            print(f"! LIST {free} free pieces for {seen} workers: box.sh add GROUP|ANY, until every second worker finds one while you are silent")
        beat = lead / "watch.beat"
        if not beat.exists() or now - beat.stat().st_mtime > 300:
            print("! DEPUTY nobody watches the lead: give the order of `watch.py brief` to a worker")
    if (lead / "machines.txt").exists():
        out = subprocess.run(["bash", str(Path(__file__).with_name("look.sh"))], capture_output=True, text=True).stdout
        for line in out.splitlines():
            if line.startswith(" "):
                continue
            m = re.search(r"load ([\d.]+) of (\d+)", line)
            p = re.search(r"load (\d+)%", line)
            empty = m and float(m[1]) < int(m[2]) / 2 or p and int(p[1]) < 50
            print(("! EMPTY " if empty else "") + line)


if __name__ == "__main__":
    main()
