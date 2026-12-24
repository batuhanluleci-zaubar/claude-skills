#!/usr/bin/env python3
"""One Claude Code hook for the lead's rules. It lies in off/ on purpose: nothing registers it, so it runs nowhere.

It reads one event as JSON on stdin and always exits 0: a hook must never break a session. A refusal is the documented JSON decision
(hookSpecificOutput.permissionDecision "deny") on stdout. The lead's folder is $LEAD_DIR, else .lead of the main checkout. In it:
  hooks          the switch. No file, or anything but these two: nothing happens.
                   warn until=YYYY-MM-DD   never blocks, writes to hook.log what it would refuse; after that day: nothing
                   refuse                  refuses
  leads          names and ids of the lead and the heads, one a line (the session id a hook sees AND the address others write to).
                 Without it nobody can be told from the lead, so messages and starts are left alone.
  orders/<name>.md, hook-count/<session>, hook.log, compactions

  PreToolUse        SendMessage, *send_message, *start_session, Agent with isolation "remote"
  Stop              warn only: logs a closing question in a turn that the user did not begin
  PreCompact        one line in compactions
"""
import datetime
import json
import os
import re
import subprocess
import sys
import time

WORDS = "QUESTION, BLOCKED, MONEY, USER or READY"
FIRST = re.compile(r"(QUESTION|BLOCKED|MONEY|USER|READY)(?![\w-])")     # "QUESTION FOR THE LEAD:" begins with one of them
MOST, PER_HOUR = 300, 4
TAIL = 4_000_000        # bytes read from the end of a transcript


def lead_dir(cwd):
    if os.environ.get("LEAD_DIR"):
        d = os.environ["LEAD_DIR"]
    else:
        out = subprocess.run(["git", "-C", cwd or ".", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                             capture_output=True, text=True, timeout=5)
        if out.returncode:
            return None
        d = os.path.join(os.path.dirname(out.stdout.strip()), ".lead")
    return d if os.path.isdir(d) else None


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def append(path, line):
    with open(path, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def mode(text, today):
    """'refuse', 'warn' or None. An expired or unreadable switch is None, never 'refuse'."""
    text = text.strip()
    if text == "refuse":
        return "refuse"
    m = re.fullmatch(r"warn until=(\d{4}-\d\d-\d\d)", text)
    return "warn" if m and today <= datetime.date.fromisoformat(m.group(1)) else None


def message_fault(text):
    if not FIRST.match(text.lstrip()):
        return "it does not begin with " + WORDS
    if len(text) > MOST:
        return "it has %d characters, at most %d" % (len(text), MOST)
    return None


def hour_fault(stamps, now):
    return "%d in the last hour already" % PER_HOUR if sum(now - s < 3600 for s in stamps) >= PER_HOUR else None


def to_subagent(tool_input, to):
    return to == "main" or tool_input.get("recipient_kind") == "agent" or bool(re.fullmatch(r"a(?:[\w-]+-)?[0-9a-f]{12,}", to))


def check_message(tool_input, sender, folder, leads, now):
    to, text = tool_input.get("to") or tool_input.get("session_id"), tool_input.get("message")
    if sender in leads or not isinstance(to, str) or not isinstance(text, str) or not text.strip():
        return None                                                     # no text: only a wish to hear when the other is idle
    to = re.sub(r" \[[^\]]*\]$", "", to.strip())
    if to_subagent(tool_input, to):
        return None
    count = os.path.join(folder, "hook-count", re.sub(r"[^\w-]", "_", sender))
    stamps = [float(s) for s in re.findall(r"^\d+(?:\.\d+)?$", read(count), re.M)]
    why = message_fault(text) or hour_fault(stamps, now)
    if not why:                                                         # only a message that goes out counts
        os.makedirs(os.path.dirname(count), exist_ok=True)
        with open(count, "w", encoding="utf-8") as f:
            f.write("".join("%.0f\n" % s for s in stamps + [now] if now - s < 3600))
        return None
    box = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "box.sh"))
    if to in leads:
        way = 'put <YOU> "<line>"'
    else:
        way = 'to %s <YOU> "<line>"' % (to if re.fullmatch(r"(?!local_)[\w-]+", to) else "<NAME>")
    return ("Not sent: %s. A message begins with %s, at most %d characters, %d an hour. Write one line into the box: bash '%s' %s"
            % (why, WORDS, MOST, PER_HOUR, box, way))


def check_start(tool_input, sender, folder, leads):
    if sender not in leads:
        return None
    prompt = tool_input.get("prompt") or ""
    if not prompt and (tool_input.get("proposal_id") or tool_input.get("initiation") == "offer"):
        return None                                                     # the brief comes later, or was checked when it was proposed
    loose = os.path.isfile(os.path.join(folder, "orders", "off"))           # `order.py off "<why>"`: a batch without a result to open
    names = re.findall(r"\bOrder:\s*`?([\w-]+)", str(prompt))
    why = []
    if loose:
        pass
    elif not names:
        why.append("the prompt has no line `Order: <name>`")
    elif not any(os.path.isfile(os.path.join(folder, "orders", n + ".md")) for n in names):
        why.append("there is no card orders/%s.md in the lead's folder" % names[0])
    if not tool_input.get("model"):
        why.append("the call names no `model`")
    return "Not started: %s. Write the order's card first, then start again." % " and ".join(why) if why else None


def turn_origin(path, prompt_id):
    """Who began the turn: 'human', 'peer', 'scheduled', ... or None when the transcript does not say. These fields are not documented."""
    with open(os.path.expanduser(path), "rb") as f:
        f.seek(0, os.SEEK_END)
        f.seek(max(0, f.tell() - TAIL))
        lines = f.read().split(b"\n")
    for line in reversed(lines):
        if b'"turnOrigin"' not in line:
            continue
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "user" and e.get("turnOrigin") and (not prompt_id or e.get("promptId") == prompt_id):
            return e["turnOrigin"]
    return None


def check_closing(event):
    last = re.split(r"\n\s*\n", str(event.get("last_assistant_message") or "").strip())[-1]
    if not last.rstrip("*_` ").endswith("?"):
        return None
    origin = turn_origin(event.get("transcript_path") or "", event.get("prompt_id"))
    return "a closing question in a turn begun by: %s" % origin if origin not in (None, "human") else None


def decide(event, now):
    """The text to print, or None."""
    folder = lead_dir(event.get("cwd"))
    switch = mode(read(os.path.join(folder, "hooks")), datetime.date.fromtimestamp(now)) if folder else None
    if not switch:
        return None
    name, sender = event.get("hook_event_name"), str(event.get("session_id") or "")
    stamp = datetime.datetime.fromtimestamp(now).strftime("%Y-%m-%d %H:%M:%S")
    tool, why = str(event.get("tool_name") or ""), None
    if name == "PreCompact":                                            # print nothing: stdout would become part of the summary's orders
        append(os.path.join(folder, "compactions"), "%s %s" % (sender, stamp))
    elif name == "Stop" and switch == "warn":
        why = check_closing(event)
    elif name == "PreToolUse" and isinstance(event.get("tool_input"), dict):
        given = event["tool_input"]
        leads = {s.strip() for s in read(os.path.join(folder, "leads")).splitlines() if s.strip()}
        if not leads:
            return None
        if tool == "SendMessage" or tool.endswith("send_message"):
            why = check_message(given, sender, folder, leads, now)
        elif tool.endswith("start_session") or (tool == "Agent" and given.get("isolation") == "remote"):
            why = check_start(given, sender, folder, leads)
    # UserPromptSubmit in a session of `leads`: nothing yet; a later step runs the tick here.
    if why and switch == "warn":
        append(os.path.join(folder, "hook.log"), "%s | %s | %s | %s" % (stamp, sender, tool or name, why))
    elif why:
        return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                  "permissionDecisionReason": why}})
    return None


if __name__ == "__main__":
    try:
        answer = decide(json.loads(sys.stdin.buffer.read()), time.time())
        if answer:
            print(answer)
    except Exception:       # a broken payload, disk or transcript: the session goes on
        pass
    sys.exit(0)
