#!/usr/bin/env python3
"""Who stands still, which machine is empty: an idle worker writes nothing into the box, so the box never shows it.

  idle.py [MIN]     workers of this repository without a step for MIN minutes (default 8), then one line per machine of look.sh

`! FULL`: its last call read LEAD_FULL tokens (150000) more than its first one: a loaded setup alone can start at 100000; `! MANY`: a third of six or more stand still, the crew is too large.
Before the machines: `! LIST` when fewer free pieces lie in .lead/lists/ than half the workers.
A worker's last step is the newest transcript of its worktree, its subagents' included; a worker that is itself a subagent (worktree agent-<id>) has
its transcript with the session that started it. Closed sessions: the
worktree's whole name, or a pattern (hair*), per line in .lead/idle-ignore, # starts a remark. Over 12 hours old counts as closed. Read only.
"""
import calendar, fnmatch, json, os, re, subprocess, sys, time
from pathlib import Path

WINDOW_MIN = 720
FULL = int(os.environ.get("LEAD_FULL", "150000"))


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout


def inbox(lead):
    return Path(os.environ.get("LEAD_BOX") or lead / "inbox")


def goals(lead):
    """The goals of START-HERE.md still open: lines `- [ ] <goal> | <proof>` under the heading that names goals (without one: on the whole page).
    `- [x]` is proven, `- [!]` waits for what the line names, `- [-]` the user stopped."""
    try:
        page = (lead / "START-HERE.md").read_text(encoding="utf8", errors="replace")
    except OSError:
        return []
    page, named, level = re.sub(r"^```.*?^```", "", page, flags=re.M | re.S), [], 0
    for line in page.splitlines():
        head = re.match(r"(#+) ", line)
        if head and not 0 < level < len(head[1]):      # a sub-heading stays inside
            level = len(head[1]) if re.search(r"\bgoals?\b", line, re.I) else 0
            named += [line] if level else []
        elif level:
            named.append(line)
    return re.findall(r"^\s*(?:[-*+]|\d+\.)\s+\[ \] *(\S.*)", "\n".join(named) or page, re.M)


def projects():
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"


def log_folder(tree):
    """Where the transcripts of this worktree lie; for a subagent in a worktree of its own its one transcript, a file."""
    folder, name = projects() / re.sub(r"[^A-Za-z0-9]", "-", tree), os.path.basename(tree)
    return folder if folder.exists() or not re.fullmatch(r"agent-[0-9a-f]+", name) else Path(subagents().get(name, folder))


def subagents():
    """{agent-<id>: transcript}, looked up again after a minute: thousands of files, 0.2 s."""
    if time.time() - subagents.at > 60:
        subagents.at, subagents.all = time.time(), {p.stem: str(p) for p in projects().glob("*/*/subagents/agent-*.jsonl")}
    return subagents.all


subagents.at = 0


def reported(log):
    """A subagent that has ended: the app told the lead itself."""
    try:
        return bool(json.loads(Path(log).with_suffix(".meta.json").read_text()).get("finished"))
    except (OSError, ValueError, TypeError, AttributeError):
        return False


def workers(lead):
    """(worktree, name) of every worker: not the main checkout, not idle-ignore (a whole name or a pattern like hair*; # starts a remark),
    not the caller's own worktree, unless a worker writes from it and the caller's session is another one: a lead that only stands there."""
    out = git("worktree", "list", "--porcelain") or git("-C", str(lead.parent), "worktree", "list", "--porcelain")
    if not out:
        sys.exit(f"no repository here nor at {lead.parent}: the workers cannot be seen")
    own = git("rev-parse", "--show-toplevel").strip()
    if (inbox(lead) / f".name_{os.path.basename(own)}").exists() and not (log_folder(own) / f"{os.environ.get('CLAUDE_CODE_SESSION_ID')}.jsonl").exists():
        own = None
    skip = (lead / "idle-ignore").read_text() if (lead / "idle-ignore").exists() else ""
    skip = [w for l in skip.splitlines() for w in l.split("#")[0].split()]
    trees = [l[9:] for l in out.splitlines() if l.startswith("worktree ")][1:]
    return [(t, os.path.basename(t)) for t in trees if t != own and not any(fnmatch.fnmatchcase(os.path.basename(t), w) for w in skip)]


def by_state(read):
    """A transcript is read again only when its size or time changed."""
    seen = {}

    def ask(path):
        try:
            s = os.stat(path)
        except OSError:
            return read(path)
        state = (s.st_ino, s.st_size, s.st_mtime_ns)
        if seen.get(path, (None,))[0] != state:
            seen[path] = state, read(path)
        return seen[path][1]
    return ask


@by_state
def stamp(path):
    """Seconds since 1970 of the newest step in one transcript, 0 without one."""
    try:
        with open(path, "rb") as f:
            f.seek(max(0, os.path.getsize(path) - 200_000))
            found = re.findall(rb'"timestamp":"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)', f.read())
    except OSError:
        return 0
    return max((calendar.timegm(time.strptime(s.decode(), "%Y-%m-%dT%H:%M:%S")) for s in found), default=0)


def session_log(folder):
    """The transcript with the newest step; the file's own time decides only between equals."""
    if os.path.isfile(folder):
        return str(folder)
    logs = [os.path.join(folder, n) for n in (os.listdir(folder) if os.path.isdir(folder) else []) if n.endswith(".jsonl")]
    best = (0, 0, None)
    for changed, path in sorted(((os.path.getmtime(p), p) for p in logs), reverse=True):
        if changed < best[0]:   # no step is younger than its file: the rest is older
            break
        best = max(best, (stamp(path), changed, path))
    return best[2]


def last_step(folder, now):
    """Seconds since 1970 of the newest step. The file's own time is not enough: an app restart touches every transcript."""
    newest = stamp(str(folder)) if os.path.isfile(folder) else 0
    for base, _, names in os.walk(folder):
        for n in names:
            path = os.path.join(base, n)
            try:
                if not n.endswith(".jsonl") or os.stat(path).st_mtime < max(newest, now - WINDOW_MIN * 60):
                    continue
            except OSError:
                continue
            newest = max(newest, stamp(path))
    return newest


def context(folder):
    """(tokens the newest call of the session itself read, how many more than its first call); no subagents."""
    path = session_log(folder)
    return tokens(path) if path else (0, 0)


def read_by(row):
    return sum(int(m[1]) if (m := re.search(rb'"%s": ?(\d+)' % k, row)) else 0 for k in (b"cache_read_input_tokens", b"cache_creation_input_tokens"))


@by_state
def tokens(path):
    with open(path, "rb") as f:
        first = next((n for l in f if (n := read_by(l))), 0)
        f.seek(max(0, os.path.getsize(path) - 400_000))
        last = next((n for l in reversed(f.read().split(b"\n")) if (n := read_by(l))), 0)    # a refused call counts 0 and is passed over
    return last, last - first


def main():
    if not all(w.isdigit() for w in sys.argv[1:2]):
        sys.exit(f"idle: {sys.argv[1]!r} is no number of minutes: idle.py [MIN]")
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    if not common and "LEAD_DIR" not in os.environ:
        sys.exit("idle: not in a repository")
    lead = Path(os.environ.get("LEAD_DIR") or Path(common).parent / ".lead")
    now, seen, still, full = time.time(), 0, [], []
    for tree, name in workers(lead):
        folder = log_folder(tree)
        step = last_step(folder, now)
        age = int((now - step) / 60)
        if not step or age > WINDOW_MIN:
            continue
        seen += 1
        size, grown = context(folder)
        if grown > FULL:
            full.append((size, name))
        if age >= limit and not reported(folder):
            still.append((age, name))
    for age, name in sorted(still, reverse=True):
        print(f"! IDLE {age}m {name}: a real piece, or close it (first its live jobs and `git status`)")
    if full:
        print(f"! FULL {len(full)}: " + ", ".join(f"{n} {s // 1000}k" for s, n in sorted(full, reverse=True)[:8])
              + ": at the end of its piece it writes its page, a fresh session goes on")
    if seen > 5 and len(still) * 3 >= seen:
        print(f"! MANY {len(still)} of {seen} stand still: close the weakest after they saved, their pieces go to the others")
    print(f"workers: {seen}, still: {len(still)}")
    if seen > 1:
        free = sum(len(re.findall(r"^- \[ \] ", p.read_text(), re.M)) for p in (lead / "lists").glob("*.md"))
        if free * 2 < seen:
            print(f"! LIST {free} free pieces for {seen} workers: real ones onto it (box.sh add GROUP|ANY), else let the crew shrink")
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
