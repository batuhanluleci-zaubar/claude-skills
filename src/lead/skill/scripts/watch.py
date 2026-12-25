#!/usr/bin/env python3
"""Is the lead alive? A lead whose turn hangs (an approval card nobody clicks, a request that never ends) gets no timer, no message, no note:
on 2026-12-25 one card stood 3 h 27 min and 14 of 30 workers stopped. So somebody else looks. Reads only, apart from .lead/ files.

  watch.py [MIN]        one look: open approval cards of every session, the lead's last step. Exit 1: silent, or stopped at a card
  watch.py wait [MIN]   the DEPUTY's background command: returns when the lead is silent, else after 25 minutes (the app closes an idle
                        session after 30); its end wakes the deputy, a timer inside the lead's own session cannot
  watch.py loop [MIN]   a plain process (screen): one rule for everybody through `box.sh news` when the lead falls silent, one when it is back
  watch.py brief        the deputy's order, to paste
  --lead ID             the lead's session (local_... or its CLI id); else the one of `lead.py lead`

Silent: MIN minutes (default 20) without a step inside an open turn, 15 more between turns (a timed wake may be 30 minutes away),
2 minutes at an open card. A queued message is no step. The cards come from the desktop app's log, an undocumented format: elsewhere
only the minutes count. No process can click a card or end the lead's turn: only the user can.
"""
import glob, json, os, re, subprocess, sys, time
from calendar import timegm
from pathlib import Path

import lead as L

LOGS = Path(os.environ.get("LEAD_APP_LOGS") or Path.home() / "Library/Logs/Claude")
CARD_MIN, BETWEEN, WAIT = 2, 15, 25
POLL = float(os.environ.get("WATCH_POLL", "60"))
ASKED = re.compile(r"^(\S+ \S+) .*Emitted tool permission request (\S+) for (.+) in session (\S+)")
RULE = "Take your own default; next piece: box.sh next. Not for money, deleting, privacy, what is reserved. No tool that opens a card."
BRIEF = """You are also the DEPUTY: you watch the lead and have no authority of your own. Now, and each time it ends, start in the background:
  python3 {me} wait --lead {lead}
It says "alive": start it again, nothing else. It says "SILENT":
1. python3 {dir}/idle.py: to each `! IDLE` worker one message, `READY: the lead is silent. <piece>`: a free line of .lead/lists/
   (box.sh next GROUP NAME takes it in the worker's name), else the next step its own last report names.
2. A worker that waits for the lead's yes: its own default. Never for money, deleting, privacy, a merge, what is reserved: that stays open.
3. One line for the lead: box.sh put DEPUTY "<since when, who got what, what waits for you>". Then `wait` again.
Never write to the lead's session to wake it, never click or answer its card, never stop it."""


def cards():
    """Open cards: [(minutes, tool, session)]. Any later line with the request's id closes it."""
    still = {}
    for name in ("main1.log", "main.log"):
        try:
            text = (LOGS / name).read_text(errors="replace")
        except OSError:
            continue
        for line in text.splitlines():
            if "ermission" not in line:
                continue
            m = ASKED.match(line)
            if m:
                still[m[2]] = (time.mktime(time.strptime(m[1], "%Y-%m-%d %H:%M:%S")), m[3], m[4])
            else:
                for k in re.findall(r"[0-9a-f]{8}-[0-9a-f-]{27}", line):
                    still.pop(k, None)
    return [(int((time.time() - t) / 60), tool, s) for t, tool, s in still.values() if time.time() - t < 12 * 3600]


def last_step(cli):
    """(time, turn still open) of the newest answer, tool result or prompt; None without a transcript."""
    paths = glob.glob(os.path.join(L.PROJ_ROOT, "*", cli + ".jsonl")) if cli else []
    if not paths:
        return None
    with open(paths[0], "rb") as f:
        f.seek(max(0, os.path.getsize(paths[0]) - 4_000_000))
        lines = f.read().split(b"\n")
    for line in reversed(lines):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and e.get("type") in ("assistant", "user") and e.get("timestamp"):
            ended = e["type"] == "assistant" and (e.get("message") or {}).get("stop_reason") == "end_turn"
            return timegm(time.strptime(e["timestamp"][:19], "%Y-%m-%dT%H:%M:%S")), not ended
    return None


def look(sid, cli, limit):
    """(silent, text for the lead, the cards of other sessions)"""
    mine, others = [], []
    for c in cards():
        (mine if c[2] == sid else others).append(c)
    step = last_step(cli)
    for age, tool, _ in mine:
        if age >= CARD_MIN:
            return True, f"stopped {age} min at the card of {tool}: only the user's click ends it", others
    if not step:
        return None, "no transcript found: give --lead", others
    age, still_open = int((time.time() - step[0]) / 60), step[1]
    if age > 720:
        return None, f"its last step is {age // 60} hours old, a closed session: give --lead", others
    where = "inside an open turn" if still_open else "between turns"
    return age >= limit + (0 if still_open else BETWEEN), f"last step {age} min ago, {where}", others


def main():
    args = sys.argv[1:]
    lead = args.pop(args.index("--lead") + 1) if "--lead" in args else None
    args = [a for a in args if a != "--lead"]
    how = args.pop(0) if args and not args[0].isdigit() else "look"
    if how not in ("look", "wait", "loop", "brief"):
        print(__doc__); return 2
    limit = int(args[0]) if args else 20
    sd = Path(L.state_dir([]))
    sid = lead or L.lead_session(L.load(str(sd)) if (sd / "state.json").exists() else {})
    known = L.session_index()
    if sid and not sid.startswith("local_"):
        sid = next((s for s, d in known.items() if d.get("cliSessionId") == sid), sid)
    cli = (known.get(sid) or {}).get("cliSessionId") or sid
    if how == "brief":
        print(BRIEF.format(me=os.path.abspath(__file__), dir=os.path.dirname(os.path.abspath(__file__)), lead=sid or "<the lead's local_... id>"))
        return 0

    def news(text):
        subprocess.run(["bash", str(Path(__file__).with_name("box.sh")), "news", text[:250]], env={**os.environ, "LEAD_DIR": str(sd)})

    until, told = time.time() + WAIT * 60, False
    while True:
        silent, text, others = look(sid, cli, limit)
        if how == "look" or (how == "wait" and (silent is not False or time.time() > until)):
            for age, tool, s in others:
                print(f"! CARD {age}m {tool}: {(known.get(s) or {}).get('title') or s} stands until the user clicks")
            print(("! LEAD SILENT: " if silent else "lead unknown: " if silent is None else "lead alive: ") + text)
            if silent and how == "wait":
                print(RULE)
            return 0 if silent is False else 1
        (sd / "watch.beat").touch()
        if how == "loop" and bool(silent) != told:
            told = bool(silent)
            news(f"LEAD SILENT, {text.split(':')[0]}. {RULE}" if told else "The lead is back: its word counts again.")
        time.sleep(POLL)


if __name__ == "__main__":
    sys.exit(main())
