#!/usr/bin/env python3
"""Which new memory notes has nobody turned into something that works? Off: nothing calls it. notes.py MEMORY_DIR [since=YYYY-MM-DD]
A note says in its frontmatter `mark: check <test or scenario>`, `card`, `standing` or `person`. Exit 1 while one of the period has none.
A lesson that is only written down is read once and forgotten; `check` names what now fails without it."""
import datetime
import glob
import os
import re
import sys


def unmarked(folder, since):
    out = []
    for p in sorted(glob.glob(os.path.join(folder, "*.md"))):
        if os.path.basename(p) == "MEMORY.md" or datetime.date.fromtimestamp(os.path.getmtime(p)) < since:
            continue
        with open(p, encoding="utf-8", errors="replace") as f:
            head = (re.match(r"---\n(.*?)\n---", f.read(), re.S) or [None, ""])[1]
        m = re.search(r"^\s*mark:[ \t]*(\w+)[ \t]*(.*)$", head, re.M)
        if not m or m.group(1) not in ("check", "card", "standing", "person"):
            out.append(os.path.basename(p) + ": no mark")
        elif m.group(1) == "check" and not m.group(2).strip():
            out.append(os.path.basename(p) + ": check names no test")
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    day = next((a[6:] for a in sys.argv[2:] if a.startswith("since=")), datetime.date.today().isoformat())
    gone = unmarked(os.path.expanduser(sys.argv[1]), datetime.date.fromisoformat(day))
    print("\n".join(gone) or "every note has its mark"); sys.exit(1 if gone else 0)
