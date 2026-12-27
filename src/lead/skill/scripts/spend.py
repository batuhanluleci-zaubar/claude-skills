#!/usr/bin/env python3
"""What the sessions of this repository cost: the bill is context times calls.

  spend.py [HOURS]   (default 5) one line per session of the main checkout and the worktrees, dearest first, a total, then `!` lines. Read only.

Weight: cache read x0.1, new input (uncached and cache writes) x1.25, output x5. Each API message counts once. Subagents count to their
session, `sub` is their share of its weight; `now` is what the session's own last call read; `commits` are those made in the window on the
branches the session was on (from their reflogs: no merges, amends or taken-over commits; not the default branch). `yield` is the weight a commit cost.
! FULL    a session's context is over LEAD_FULL (150000) and it made a call of its own in the last hour
! BAGGAGE sessions under way whose first call ever was over 60000: how much of all that was read is that start
! COMPACT a session (with its subagents) was compacted twice or more in the window
! WAKES   the lead (CLAUDE_CODE_SESSION_ID, else the session woken most) began over 10 turns an hour on a session's or agent's message
          (a subagent's final report is not counted)
! REREAD  a subagent over 100000 was sent on after it had ended (no fault if a follow-up on its own work)
! POLL    10 or more, and 2 an hour, foreground commands that sleep 20 s or longer and then look
A name in .lead/idle-ignore gets no FULL and no POLL. Sessions on other machines and of removed worktrees are not seen; commits
made with a detached head are not counted.
"""
import calendar, json, os, re, statistics, subprocess, sys, time
from pathlib import Path

WAKE = re.compile(r"(?:Another Claude session sent a message:)?\s*<(?:cross-session-message|agent-message)\b")
SLEEP = re.compile(r"\s*(?:cd [^;&\n]+(?:&&|;)\s*)?sleep\s+(\d+)")


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout


def rows(path, since):
    """The transcript's user and assistant rows that can matter; a file not written in the window has none."""
    try:
        if os.stat(path).st_mtime < since:
            return
        with open(path, "rb", buffering=1 << 20) as f:
            for line in f:
                if b'"usage"' not in line and b"-message" not in line and b"coordinator" not in line and b"compact_boundary" not in line:
                    continue
                try:
                    d = json.loads(line)
                    at = calendar.timegm(time.strptime(d["timestamp"][:19], "%Y-%m-%dT%H:%M:%S"))
                except (ValueError, KeyError, TypeError):
                    continue
                if d.get("subtype") == "compact_boundary":
                    yield d, {}, at
                elif d.get("type") in ("user", "assistant") and isinstance(d.get("message"), dict):
                    yield d, d["message"], at
    except OSError:
        return


def read(path, s, sub, since, calls):
    """One transcript into session s. calls: message id -> [session, from a subagent, cache read, new input, output]."""
    ended = resumed = False
    context = 0
    for d, m, at in rows(path, since):
        if d.get("subtype") == "compact_boundary":
            if at >= since:
                s["compacts"].setdefault(d.get("uuid") or at, sub)
            continue
        if at >= since and d.get("gitBranch"):
            s["branches"].add(d["gitBranch"])
        content = m.get("content")
        parts = [p for p in content if isinstance(p, dict)] if isinstance(content, list) else []
        origin = d.get("origin") if isinstance(d.get("origin"), dict) else {}
        if d["type"] == "user":
            text = content if isinstance(content, str) else " ".join(p.get("text", "") for p in parts if p.get("type") == "text")
            if sub:
                if ended and (origin.get("kind") == "coordinator" or text.startswith("The coordinator sent a message")):
                    resumed, ended = resumed or at >= since, False
            elif at >= since and not d.get("isSidechain") and not origin.get("handback") and WAKE.match(text.lstrip()):
                s["wakes"].add(d.get("uuid") or (at, text[:200]))
            continue
        tools = [p for p in parts if p.get("type") == "tool_use"]
        if m.get("stop_reason") in ("end_turn", "stop_sequence") or any(p.get("name") == "SubagentHandback" for p in tools):
            ended = True
        elif tools:
            ended = False
        for p in tools:
            i = p.get("input") or {}
            if at >= since and p.get("name") == "Bash" and not i.get("run_in_background"):
                command = str(i.get("command", ""))
                nap = SLEEP.match(command)
                if nap and int(nap[1]) >= 20 and not re.search(r"\b(until|while)\b", command):
                    s["polls"].add(p.get("id"))
        u = m.get("usage") or {}
        now = [u.get("cache_read_input_tokens") or 0, (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0), u.get("output_tokens") or 0]
        if not any(now):
            continue
        context = now[0] + now[1]
        if not sub and not d.get("isSidechain"):
            s["start"] = s["start"] or context
            s["last"] = max(s["last"], at)
        if at >= since:
            s["first"] = min(s["first"], at)
            c = calls.setdefault(m.get("id") or d.get("uuid"), [s, sub, 0, 0, 0])
            c[2:] = [max(a, b) for a, b in zip(c[2:], now)]
    if not sub:
        s["context"] = context
    elif resumed and context > 100_000:
        s["reread"].append(context)


def worktrees(common):
    """(path, branch or None) of the main checkout and each worktree, read from the git directory: `git worktree list` takes
    seconds on hundreds of worktrees."""
    found = []
    for head in [common / "HEAD", *sorted(common.glob("worktrees/*/HEAD"))]:
        try:
            ref = head.read_text().strip()
            tree = common.parent if head.parent == common else Path(os.path.normpath(head.parent / (head.parent / "gitdir").read_text().strip())).parent
        except OSError:
            continue
        found.append((str(tree), ref[16:] if ref.startswith("ref: refs/heads/") else None))
    return found


def commits(common, branches, since):
    """Hashes of the commits made on these branches in the window: the reflog, so what a branch only took over is not counted."""
    made = set()
    for branch in branches:
        try:
            log = (common / "logs" / "refs" / "heads" / branch).read_text(errors="replace")
        except OSError:
            continue
        for line in log.splitlines():
            head, _, action = line.partition("\t")
            if action.startswith(("commit:", "cherry-pick:")) and int(head.split()[-2]) >= since:
                made.add(head.split()[1])
    return made


def main():
    hours = float(sys.argv[1]) if len(sys.argv) > 1 else 5
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    if not common:
        sys.exit("spend: not in a repository")
    common = Path(common)
    trees = worktrees(common)
    lead_dir = Path(os.environ.get("LEAD_DIR") or common.parent / ".lead")
    skip = lead_dir / "idle-ignore"
    skip = skip.read_text().split() if skip.exists() else []
    projects = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    since = time.time() - hours * 3600
    sessions, calls = [], {}
    for n, (tree, branch) in enumerate(trees):
        folder = projects / re.sub(r"[^A-Za-z0-9]", "-", tree)
        if not folder.is_dir():
            continue
        for sid in sorted({p.stem for p in folder.glob("*.jsonl")} | {p.parent.name for p in folder.glob("*/subagents")}):
            s = {"name": "main" if n == 0 else os.path.basename(tree), "id": sid, "first": time.time(), "context": 0,
                 "wakes": set(), "polls": set(), "reread": [], "compacts": {}, "start": 0, "last": 0,
                 "branches": {branch} - {None}}
            read(folder / f"{sid}.jsonl", s, False, since, calls)
            for p in sorted((folder / sid / "subagents").rglob("*.jsonl")):
                read(p, s, True, since, calls)
            sessions.append(s)
    for s in sessions:
        s.update(calls=0, read=0, new=0, out=0, weight=0.0, subweight=0.0, carried=0)
    for s, sub, cached, new, out in calls.values():
        weight = cached * 0.1 + new * 1.25 + out * 5
        s["calls"] += 1
        s["read"] += cached
        s["new"] += new
        s["out"] += out
        s["carried"] += 0 if sub else min(s["start"], cached + new)
        s["weight"] += weight
        s["subweight"] += weight if sub else 0
    live = sorted((s for s in sessions if s["calls"]), key=lambda s: -s["weight"])
    default = git("symbolic-ref", "--short", "refs/remotes/origin/HEAD").strip().partition("/")[2]
    for s in live:
        s["made"] = commits(common, s["branches"] - ({default} if default else {"main", "master"}) - {"HEAD"}, since)
    names = [s["name"] for s in live]
    for s in live:
        s["ignored"] = any(w in s["name"] for w in skip)
        if names.count(s["name"]) > 1:
            s["name"] += "/" + s["id"][:6]

    def line(name, calls_, cached, new, out, sub, context, made):
        print(f"{name[:40]:40} {calls_:>6} {cached:>7} {new:>6} {out:>6} {sub:>4} {context:>6} {made:>7}")

    def numbers(group):
        total = sum(s["weight"] for s in group)
        return [sum(s["calls"] for s in group), *(f"{sum(s[k] for s in group) / 1e6:.{d}f}" for k, d in (("read", 1), ("new", 2), ("out", 2))),
                f"{100 * sum(s['subweight'] for s in group) / total:.0f}%" if total else "-"]

    line(f"last {hours:g} h, dearest first", "calls", "read M", "new M", "out M", "sub", "now k", "commits")
    for s in live:
        line(s["name"], *numbers([s]), s["context"] // 1000 or "-", len(s["made"]))
    made = len(set().union(*(s["made"] for s in live)))
    line(f"total, {len(live)} sessions", *numbers(live), "", made)
    if made:
        print(f"yield: {made} commits, {sum(s['weight'] for s in live) / made / 1e6:.2f}M weight each")

    most = int(os.environ.get("LEAD_FULL", "150000"))
    hour_ago = time.time() - 3600
    full = sorted((s for s in live if s["context"] > most and s["last"] >= hour_ago and not s["ignored"]), key=lambda s: -s["context"])
    if full:
        print(f"! FULL {len(full)}: " + ", ".join(f"{s['name']} {s['context'] // 1000}k" for s in full[:8])
              + (f" and {len(full) - 8} more" if len(full) > 8 else "") + ": its piece done, it ends and a fresh one takes the next")
    heavy = [s for s in live if s["start"] > 60_000]
    if heavy:
        everything = sum(c[2] + c[3] for c in calls.values())
        print(f"! BAGGAGE {len(heavy)} full sessions start at {statistics.median(s['start'] for s in heavy) / 1000:.0f}k each; "
              f"{100 * sum(s['carried'] for s in heavy) / max(1, everything):.0f}% of what was read is that start: "
              "a light worker (lead:worker) starts near 15k")
    packed = sorted((s for s in live if len(s["compacts"]) >= 2), key=lambda s: -len(s["compacts"]))
    if packed:
        under = sum(sum(s["compacts"].values()) for s in packed)
        print("! COMPACT " + ", ".join(f"{s['name']} {len(s['compacts'])}" for s in packed[:8])
              + (f" and {len(packed) - 8} more" if len(packed) > 8 else "")
              + f": {sum(len(s['compacts']) for s in packed)} compactions" + (f" ({under} in subagents)" if under else "")
              + ": piece too long or worker kept too long")
    own = os.environ.get("CLAUDE_CODE_SESSION_ID")
    lead = next((s for s in live if s["id"] == own), None) or max(live, key=lambda s: len(s["wakes"]), default=None)
    if lead:
        rate = len(lead["wakes"]) / max(1.0, (time.time() - lead["first"]) / 3600)
        if rate > 10:
            print(f"! WAKES {lead['name']}: {len(lead['wakes'])} turns begun by messages, {rate:.0f} an hour: workers report into the box, "
                  "a direct message only when the lead must act now")
    for s in live:
        if s["reread"]:
            print(f"! REREAD {s['name']}: {len(s['reread'])} subagent(s) over 100k sent on again, largest {max(s['reread']) // 1000}k: "
                  "unless it is a follow-up on its own work, start a fresh one")
    polls = [s for s in live if len(s["polls"]) >= max(10, 2 * hours) and not s["ignored"]]
    if polls:
        print("! POLL " + ", ".join(f"{s['name']} {len(s['polls'])}" for s in polls)
              + " sleep-and-look calls: one background wait that ends on result, fault or deadline")


if __name__ == "__main__":
    main()
