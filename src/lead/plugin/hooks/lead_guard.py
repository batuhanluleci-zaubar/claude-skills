#!/usr/bin/env python3
"""Stop: the lead's turn does not end while a worker is open and nobody listens. SessionStart `compact`: START-HERE.md comes back word for word.
Both only in the session that last ran listen.py (.lead/.listen_owner); `listen.py off` ends it. One reminder per turn, silent on any error."""
import json, os, sys, time
from pathlib import Path

try:
    import fcntl   # not on Windows
    d = json.load(sys.stdin)
    if d.get("agent_id"):   # a subagent of the lead carries the lead's session id
        sys.exit(0)
    os.chdir(d["cwd"])
    sys.path.insert(0, str(Path(os.environ["CLAUDE_PLUGIN_ROOT"]) / "skills/lead/scripts"))
    from idle import WINDOW_MIN, git, last_step, log_folder, projects, reported, workers
    os.environ["CLAUDE_CODE_SESSION_ID"] = d["session_id"]
    place = projects().parent / "lead-dir" / d["session_id"]   # written by listen.py when LEAD_DIR was given to its command
    lead = Path(place.read_text() if place.exists() else os.environ.get("LEAD_DIR") or Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()).parent / ".lead")
    if (lead / ".listen_owner").read_text().strip() != d["session_id"]:
        sys.exit(0)
    if d["hook_event_name"] == "SessionStart":
        page = lead / "START-HERE.md"
        text = page.read_text() if page.exists() else "(it is missing: write it now)"
        if len(text) > 9000:   # over 10,000 characters Claude Code hands over a preview of 2,000 only
            text = text[:9000] + f"\n... CUT at 9000 of {len(text)} characters: read the rest in {page}, then shorten it"
        print("You are the lead. .lead/START-HERE.md, word for word; then read the page of the step you are at again:\n" + text)
        sys.exit(0)
    if d.get("stop_hook_active") or any("listen.py" in t.get("command", "") for t in d.get("background_tasks", [])):
        sys.exit(0)
    now = time.time()
    live = [n for t, n in workers(lead) if now - last_step(log_folder(t), now) < WINDOW_MIN * 60 and not reported(log_folder(t))]
    with open(lead / ".listen_lock", "a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            sys.exit(0)
except (Exception, SystemExit):
    sys.exit(0)
if live:
    print(f"Nobody listens and {len(live)} worker(s) are open ({', '.join(live[:6])}): start listen.py in the background now; all closed: listen.py off", file=sys.stderr)
    sys.exit(2)
