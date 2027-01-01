#!/usr/bin/env python3
"""The lead is the session that last ran listen.py (.lead/.listen_owner), until `listen.py off`.
Its Stop: the turn does not end while a worker is open and nobody listens, nor, once, while a goal of START-HERE.md is open (`- [ ]`) and nobody works.
Its SessionStart `compact`: START-HERE.md comes back word for word.
A worker's Stop: lines of the box it has not read are handed over before the turn ends; what it waits for goes into .lead/states/<session>.json for listen.py.
A worker's Notification: a permission card is noted there. One reminder per turn, silent on any error."""
import json, os, subprocess, sys, time
from pathlib import Path


def registered():
    """(box, name, session) as the worker's last `box.sh put` noted them in the git folder of its worktree; None elsewhere."""
    from idle import git
    try:
        mine = (Path(git("rev-parse", "--path-format=absolute", "--git-dir").strip()) / "lead-box").read_text().split("\n")[:4]
        at = Path(mine[0]) / f".at_{mine[1]}"
        return mine if not at.exists() or at.read_text().strip() == mine[3] else None      # a fresh worker has taken the name over
    except OSError:
        return None


def worker(d, lead, mine):
    from idle import git
    if not os.path.isfile(os.path.join(git("rev-parse", "--show-toplevel").strip(), ".git")) or mine and mine[2] not in ("", d["session_id"]):
        return ""      # the user's own session: in the main checkout, or a guest in a worker's worktree
    state = {"at": time.time()}
    if d["hook_event_name"] == "Notification":
        state["card"] = str(d.get("message") or "a permission")[:120]
    elif d["hook_event_name"] == "Stop":
        if mine and not d.get("stop_hook_active"):
            box = Path(os.environ["CLAUDE_PLUGIN_ROOT"]) / "skills/lead/scripts/box.sh"
            unread = subprocess.run(["bash", str(box), "mine", mine[1]], env={**os.environ, "LEAD_BOX": mine[0], "LEAD_HOOK": "1"}, capture_output=True, encoding="utf8", errors="replace").stdout
            if unread:
                return "Lines from the box came before you ended (the lead or a colleague, never the user's yes):\n" + unread
        if "background_tasks" in d or "session_crons" in d:
            state["waits"] = "timer" if d.get("session_crons") else "job" if d.get("background_tasks") else ""
    else:
        return ""
    (lead / "states").mkdir(exist_ok=True)
    (lead / "states" / f"{d['session_id']}.json").write_text(json.dumps(state))
    return ""


def main():
    import fcntl   # not on Windows
    d = json.load(sys.stdin)
    if d.get("agent_id"):   # a subagent carries the session id of the one that started it
        return ""
    os.chdir(d["cwd"])
    sys.path.insert(0, str(Path(os.environ["CLAUDE_PLUGIN_ROOT"]) / "skills/lead/scripts"))
    from idle import WINDOW_MIN, git, goals, last_step, log_folder, projects, reported, workers
    os.environ["CLAUDE_CODE_SESSION_ID"] = d["session_id"]
    place = projects().parent / "lead-dir" / d["session_id"]   # written by listen.py when LEAD_DIR was given to its command
    lead = Path(place.read_text() if place.exists() else os.environ.get("LEAD_DIR") or Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()).parent / ".lead")
    mine = registered()
    if mine and not place.exists():
        lead = Path(mine[0]).parent
    if (lead / ".listen_owner").read_text().strip() != d["session_id"]:
        return worker(d, lead, mine)
    if d["hook_event_name"] == "SessionStart":
        page = lead / "START-HERE.md"
        text = page.read_text() if page.exists() else "(it is missing: write it now)"
        if len(text) > 9000:   # over 10,000 characters Claude Code hands over a preview of 2,000 only
            text = text[:9000] + f"\n... CUT at 9000 of {len(text)} characters: read the rest in {page}, then shorten it"
        print("You are the lead. .lead/START-HERE.md, word for word; then read the page of the step you are at again:\n" + text)
        return ""
    if d["hook_event_name"] != "Stop" or d.get("stop_hook_active") or any("listen.py" in t.get("command", "") for t in d.get("background_tasks", [])):
        return ""
    now = time.time()
    live = [n for t, n in workers(lead) if now - last_step(log_folder(t), now) < WINDOW_MIN * 60 and not reported(log_folder(t))]
    with open(lead / ".listen_lock", "a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return ""
    if live:
        return f"Nobody listens and {len(live)} worker(s) are open ({', '.join(live[:6])}): start listen.py in the background now; all closed: listen.py off"
    held = lead / ".goals_held"
    left = [] if d.get("background_tasks") or d.get("session_crons") else goals(lead)
    if left and not (held.exists() and held.read_text() == "\n".join(left)):      # once, until a listener ran again: the user may be talking of something else
        held.write_text("\n".join(left))
        return (f"Nobody works and {len(left)} goal(s) of START-HERE.md are open ({'; '.join(g[:120] for g in left[:4])}): start the next piece of the first one now. "
                "Proven: `- [x]` with its proof. It waits for the user: `- [!]` with what for. The user stopped it: `- [-]`; their word counts, not this line")
    return ""


if __name__ == "__main__":
    try:
        why = main()
    except (Exception, SystemExit):
        why = ""
    if why:
        print(why, file=sys.stderr)
        sys.exit(2)
