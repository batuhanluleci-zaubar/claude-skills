#!/usr/bin/env python3
"""Stop: the lead's turn does not end while a worker is open and nobody listens. SessionStart `compact`: START-HERE.md comes back word for word.
Both only in the session that last ran listen.py (.lead/.listen_owner); `listen.py off` ends it. One reminder per turn, silent on any error."""
import fcntl, json, os, sys, time
from pathlib import Path

try:
    d = json.load(sys.stdin)
    os.chdir(d["cwd"])
    sys.path.insert(0, str(Path(os.environ["CLAUDE_PLUGIN_ROOT"]) / "skills/lead/scripts"))
    from idle import WINDOW_MIN, git, last_step, workers
    from listen import log_folder
    lead = Path(os.environ.get("LEAD_DIR") or Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()).parent / ".lead")
    if (lead / ".listen_owner").read_text().strip() != d["session_id"]:
        sys.exit(0)
    if d["hook_event_name"] == "SessionStart":
        print("You are the lead. .lead/START-HERE.md, word for word; then read the page of the step you are at again:\n" + (lead / "START-HERE.md").read_text())
        sys.exit(0)
    if d.get("stop_hook_active") or any("listen.py" in t.get("command", "") for t in d.get("background_tasks", [])):
        sys.exit(0)
    now = time.time()
    live = [n for t, n in workers(lead) if now - last_step(log_folder(t), now) < WINDOW_MIN * 60]
    with open(lead / ".listen_lock", "a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            sys.exit(0)
except Exception:
    sys.exit(0)
if live:
    print(f"Nobody listens and {len(live)} worker(s) are open ({', '.join(live[:6])}): start listen.py in the background now; all closed: listen.py off", file=sys.stderr)
    sys.exit(2)
