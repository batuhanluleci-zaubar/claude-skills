#!/usr/bin/env python3
"""PreToolUse, Bash: while a crew runs (.lead/.listen_owner), no session of this repository drops another's work or sends all branches out.
Refused in this repository: `git worktree remove --force`, `git remote add|set-url`, `git push --all|--mirror|<address>`.
A net for slips, no lock: scripts, variables and other languages pass. Any error lets the command through."""
import json, os, re, shlex, subprocess, sys
from pathlib import Path


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout


def refuse(why):
    print(f"lead: a crew is running here. {why}", file=sys.stderr)
    sys.exit(2)


def main():
    d = json.load(sys.stdin)
    here = d["cwd"]
    os.chdir(here)
    lead = Path(os.environ.get("LEAD_DIR") or Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()).parent / ".lead")
    if not (lead / ".listen_owner").exists():
        return
    trees = [os.path.realpath(l[9:]) for l in git("worktree", "list", "--porcelain").splitlines() if l.startswith("worktree ")]
    words = shlex.shlex(d["tool_input"]["command"].replace("\n", " ; "), posix=True, punctuation_chars=";&|()")
    words.whitespace_split = True
    parts = [[]]
    for w in words:
        if re.fullmatch(r"[;&|()]+", w):
            parts.append([])
        else:
            parts[-1].append(w)
    for a in parts:
        while a and (re.fullmatch(r"\w+=.*", a[0]) or a[0] in ("sudo", "command", "env", "then", "do", "else", "{")):
            a = a[1:]
        if a[:1] == ["cd"] and len(a) > 1:
            here = os.path.join(here, os.path.expanduser(a[1]))
        if not a or os.path.basename(a[0]) != "git":
            continue
        a, repo = a[1:], here
        while a and a[0].startswith("-"):
            if a[0] == "-C" and len(a) > 1:
                repo = os.path.join(here, os.path.expanduser(a[1]))
            a = a[2:] if a[0] in ("-C", "-c") else a[1:]
        if not any((os.path.realpath(repo) + "/").startswith(t + "/") for t in trees):
            continue
        if a[:2] == ["worktree", "remove"] and {"-f", "-ff", "--force"} & set(a):
            refuse("Without --force git keeps uncommitted work. First `git status --porcelain --ignored` in it: ignored results go too.")
        if a[:1] == ["remote"] and a[1:2] and a[1] in ("add", "set-url"):
            refuse("Where this repository is sent to is the user's.")
        if a[:1] == ["push"] and ({"--all", "--mirror"} & set(a) or any(re.search(r"://|^[\w.-]+@[\w.-]+:", w) for w in a[1:])):
            refuse("Push only your own branch, to origin.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
