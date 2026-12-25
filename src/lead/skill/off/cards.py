#!/usr/bin/env python3
"""A second hook, off like hook.py (same switch, same rules: `hooks` = warn until=... / refuse): PreToolUse, no matcher.
In a turn the user did not begin it refuses the tools that can put up a card or dialog of the app: the turn would hang until a click, and with
it every timer, message and note of that session (2026-12-25: 3 h 27 min at one set_session_model). The list with sources: references/surfaces.md."""
import datetime, json, os, re, sys, time

from hook import append, lead_dir, mode, read, turn_origin

CARDS = re.compile(r"(^|__)(AskUserQuestion|set_session_(model|effort|fast_mode|permission_mode)|set_remote_control|(archive|delete|clear)_session|"
                   r"(change|request)_directory|set_setting|set_session_connector_enabled|set_auto_merge|clean_up_worktrees|move_to_cloud|"
                   r"request_(keep_awake|access|full_control)|delete_artifact)$")


def decide(event, now):
    tool, given = str(event.get("tool_name") or ""), event.get("tool_input") or {}
    if not (CARDS.search(tool) or tool.endswith("start_session") and given.get("initiation") == "offer"):
        return None
    folder = lead_dir(event.get("cwd"))
    switch = mode(read(os.path.join(folder, "hooks")), datetime.date.fromtimestamp(now)) if folder else None
    if not switch or turn_origin(event.get("transcript_path") or "", event.get("prompt_id")) in (None, "human"):
        return None
    why = "Not called: %s can open a card, and nobody is there to click it; this turn would hang. Note it for the user (lead.py decide) and go on." % tool
    if switch == "warn":
        append(os.path.join(folder, "hook.log"), "%s | %s | %s" % (datetime.datetime.fromtimestamp(now), event.get("session_id"), why))
        return None
    return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": why}})


if __name__ == "__main__":
    try:
        answer = decide(json.loads(sys.stdin.buffer.read()), time.time())
        if answer:
            print(answer)
    except Exception:       # like hook.py: a hook never breaks a session
        pass
    sys.exit(0)
