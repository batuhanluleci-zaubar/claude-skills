#!/usr/bin/env python3
"""Is it done? A script says so, for exact commits: merges the branches onto a ref in a worktree of its own, runs the check there, and moves no branch.

  gate.py --check "<command>" [--onto <ref>] BRANCH...     default ref: HEAD. Exit 0 GREEN, 1 RED or CONFLICT, 2 usage

One branch before its merge; all waiting branches at once, so that one yes of the user is enough. The line names every commit: a later push is not covered.
The same merged files with the same check are not run twice (--again: they are). Logs and answers: .lead/gates/. The check must work in a fresh checkout.
"""
import argparse, hashlib, os, subprocess, sys, tempfile, time
from pathlib import Path


def git(*a, cwd=None):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, encoding="utf8", errors="replace")


def sha(ref):
    r = git("rev-parse", "--verify", "-q", ref + "^{commit}")
    if r.returncode:
        print(f"gate: no such commit: {ref}", file=sys.stderr)
        sys.exit(2)
    return r.stdout.strip()


def main():
    p = argparse.ArgumentParser(usage="\n" + __doc__)
    p.add_argument("--check", required=True); p.add_argument("--onto", default="HEAD"); p.add_argument("--again", action="store_true"); p.add_argument("branch", nargs="+")
    a = p.parse_args()
    onto, tips = sha(a.onto), [(b, sha(b)) for b in a.branch]
    what = f"{a.onto}@{onto[:9]}" + "".join(f" + {b}@{c[:9]}" for b, c in tips)
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip()
    gates = Path(os.environ.get("LEAD_DIR") or Path(common).parent / ".lead") / "gates"
    gates.mkdir(parents=True, exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix="gate-")); tree = str(root / "tree")
    try:
        r = git("worktree", "add", "-q", "--detach", tree, onto)
        if r.returncode:
            print(r.stderr.strip(), file=sys.stderr); return 2
        for b, c in tips:
            r = git("-c", "user.name=gate", "-c", "user.email=gate@localhost", "-c", "commit.gpgsign=false", "merge", "-q", "--no-verify", "--no-edit", c, cwd=tree)
            if r.returncode:
                files = git("diff", "--name-only", "--diff-filter=U", cwd=tree).stdout.split()
                print(f"CONFLICT at {b}: {', '.join(files) or r.stderr.strip()} ({what})"); return 1
        key = hashlib.sha256((git("rev-parse", "HEAD^{tree}", cwd=tree).stdout + a.check).encode()).hexdigest()[:12]
        log, answer = gates / f"{key}.log", gates / f"{key}.answer"
        if answer.exists() and not a.again:
            said = answer.read_text(encoding="utf8").strip()
            print(f"{said} (same files and check as before): {what}: {log}"); return 0 if said.startswith("GREEN") else 1
        start = time.time()
        with open(log, "wb") as f:
            code = subprocess.run(a.check, shell=True, cwd=tree, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT).returncode
        said = "GREEN" if code == 0 else f"RED exit {code}"
        answer.write_text(said + "\n", encoding="utf8")
        print(f"{said}, {time.time() - start:.0f} s: {what}: {log}")
        if code:
            print("\n".join(log.read_text(encoding="utf8", errors="replace").splitlines()[-15:]))
        return 1 if code else 0
    finally:
        git("worktree", "remove", "--force", tree)      # its own, made above
        try:
            root.rmdir()
        except OSError:
            pass


if __name__ == "__main__":
    sys.exit(main())
