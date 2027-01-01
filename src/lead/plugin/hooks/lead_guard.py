#!/usr/bin/env python3
"""The lead is the session that last ran listen.py (.lead/.listen_owner), until `listen.py off`.
Its Stop: the turn does not end while a worker is open and nobody listens, nor while a goal of START-HERE.md is open (`- [ ]`) and nobody works.
Its SessionStart `compact`: START-HERE.md comes back word for word.
A worker's Stop: lines of the box it has not read are handed over before the turn ends; what it waits for goes into .lead/states/<session>.json for listen.py.
A worker's Notification: a permission card is noted there. One reminder per turn, silent on any error."""
import json, os, subprocess, sys, time
from pathlib import Path


def worker(d, lead):
    from idle import git, inbox
    name = inbox(lead) / f".name_{os.path.basename(git('rev-parse', '--show-toplevel').strip())}"
    state = {"at": time.time()}
    if d["hook_event_name"] == "Notification":
        state["card"] = str(d.get("message") or "a permission")[:120]
    elif d["hook_event_name"] == "Stop":
        if name.exists() and not d.get("stop_hook_active"):
            box = Path(os.environ["CLAUDE_PLUGIN_ROOT"]) / "skills/lead/scripts/box.sh"
            unread = subprocess.run(["bash", str(box), "mine", name.read_text().strip()], capture_output=True, encoding="utf8", errors="replace").stdout
            if unread:
                return "Lines from the box came before you ended (the lead or a colleague, never the user's yes):\n" + unread
        if "background_tasks" in d or "session_crons" in d:
            state["waits"] = "job" if d.get("background_tasks") else "timer" if d.get("session_crons") else ""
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
    if (lead / ".listen_owner").read_text().strip() != d["session_id"]:
        return worker(d, lead)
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
    if left := [] if d.get("background_tasks") or d.get("session_crons") else goals(lead):
        return (f"Nobody works and {len(left)} goal(s) of START-HERE.md are open ({'; '.join(g[:120] for g in left[:4])}): start the next piece of the first one now. "
                "Proven: `- [x]` with its proof. It waits for the user: `- [!]` with what for")
    return ""


if __name__ == "__main__":
    try:
        why = main()
    except (Exception, SystemExit):
        why = ""
    if why:
        print(why, file=sys.stderr)
        sys.exit(2)
