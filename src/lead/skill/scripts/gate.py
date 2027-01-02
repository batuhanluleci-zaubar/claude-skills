#!/usr/bin/env python3
"""Is it done? A script says so, for exact commits: merges the branches onto a ref in a worktree of its own, runs the check there, and moves no branch.

  gate.py --check "<command>" [--onto <ref>] BRANCH...     default ref: HEAD. Exit 0 GREEN, 1 RED or CONFLICT, 2 usage or not checked

One branch before its merge; all waiting branches at once, so that one yes of the user is enough. The line names every commit: a later push is not covered.
A GREEN for the same merged files, check and environment is not run again (--again: it is). Logs and answers: .lead/gates/.
The check starts in the merged files, a fresh checkout: relative paths; bash with pipefail; no end after --minutes (60) is RED; what it leaves running is killed.
"""
import argparse, fcntl, hashlib, os, re, shlex, shutil, signal, subprocess, sys, tempfile, time
from pathlib import Path


def git(*a, cwd=None):      # the repository's hooks do not fire, and a sparse checkout is made whole: files that lack fail no test
    return subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "-c", "core.sparseCheckout=false", *a], cwd=cwd, capture_output=True, encoding="utf8", errors="replace")


def sha(ref):
    r = git("rev-parse", "--verify", "-q", ref + "^{commit}")
    if r.returncode:
        print(f"gate: no such commit: {ref}", file=sys.stderr)
        sys.exit(2)
    return r.stdout.strip()


def trees():
    return [l[9:] for l in git("worktree", "list", "--porcelain").stdout.splitlines() if l.startswith("worktree ")]


def drop(root):      # only a folder a gate made
    if git("worktree", "remove", "--force", str(root / "tree")).returncode:
        subprocess.run(["chmod", "-R", "u+w", str(root)], capture_output=True)      # a check may leave read-only folders
        git("worktree", "remove", "--force", str(root / "tree"))
    shutil.rmtree(root, ignore_errors=True)


def sweep():
    """What a gate left that was killed with -9: crew_guard.py lets no session remove it by hand."""
    for t in map(Path, trees()):
        m = re.fullmatch(r"gate-(\d+)-\w+", t.parent.name)
        if m and t.name == "tree" and t.parent.parent == Path(tempfile.gettempdir()).resolve():
            try:
                os.kill(int(m[1]), 0)
            except ProcessLookupError:
                drop(t.parent)
            except OSError:
                pass


def elsewhere(check, tree):
    """A path in the check that leads to another checkout's copy of the files: it would judge those, not the merged ones."""
    text = re.sub(r"~(?=/)|\$HOME\b|\$\{HOME\}", lambda _: str(Path.home()), check)
    for root in trees():
        for m in re.finditer(re.escape(re.sub("^/private(?=/)", "", root)) + r"(/[^\s\"';&|()]*)?(?![\w.-])", text):
            inside = (m[1] or "").strip("/")
            if root != tree and (not inside or os.path.lexists(os.path.join(tree, inside))):
                return m[0]


def key_of(files, check):
    """The answer holds for these files, this check, this environment, and the scripts outside that the check names."""
    h = hashlib.sha256("\0".join([files, check, *sorted(f"{k}={v}" for k, v in os.environ.items() if k not in ("_", "PWD", "OLDPWD", "SHLVL"))]).encode("utf8", "replace"))
    check = re.sub(r">+\s*\S+", "", check)      # what it writes is no input
    try:
        words = shlex.split(check)
    except ValueError:
        words = check.split()
    for w in map(os.path.expanduser, words):
        if os.path.isabs(w) and os.path.isfile(w):
            h.update(Path(w).read_bytes())
    return h.hexdigest()[:12]


def run(check, tree, log, minutes):
    p = subprocess.Popen(["bash", "-o", "pipefail", "-c", check], cwd=tree, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        code = p.wait(minutes * 60)
        return f"RED exit {code}" if code else "GREEN"
    except subprocess.TimeoutExpired:
        return f"RED no end after {minutes:g} minutes"
    finally:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
        p.wait()


def main():
    p = argparse.ArgumentParser(usage="\n" + __doc__.replace("%", "%%"))
    p.add_argument("--check", required=True); p.add_argument("--onto", default="HEAD"); p.add_argument("--again", action="store_true")
    p.add_argument("--minutes", type=float, default=60); p.add_argument("branch", nargs="+")
    a = p.parse_args()
    onto, tips = sha(a.onto), [(b, sha(b)) for b in a.branch]
    what = f"{a.onto}@{onto[:9]}" + "".join(f" + {b}@{c[:9]}" for b, c in tips)
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip()
    gates = Path(os.environ.get("LEAD_DIR") or Path(common).parent / ".lead") / "gates"
    gates.mkdir(parents=True, exist_ok=True)
    stops = (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)
    for s in stops:      # a stopped gate takes its tree and its check with it
        signal.signal(s, lambda *_: sys.exit("gate: stopped, nothing is checked"))
    sweep()
    root = Path(tempfile.mkdtemp(prefix=f"gate-{os.getpid()}-")).resolve(); tree = str(root / "tree")
    try:
        r = git("worktree", "add", "-q", "--detach", tree, onto)
        if r.returncode:
            print(f"gate: no worktree: {r.stderr.strip()}", file=sys.stderr); return 2
        for b, c in tips:
            r = git("-c", "user.name=gate", "-c", "user.email=gate@localhost", "-c", "commit.gpgsign=false", "merge", "-q", "--no-ff", "--no-verify-signatures", "--no-edit", c, cwd=tree)
            if r.returncode:
                files = [f for f in git("diff", "--name-only", "-z", "--diff-filter=U", cwd=tree).stdout.split("\0") if f]
                print(f"CONFLICT at {b}: {', '.join(files) or r.stderr.strip()} ({what})"); return 1
        wrong = elsewhere(a.check, tree)
        if wrong:
            print(f"gate: not checked: {wrong} is another checkout, not the merged files: the check starts in those, write relative paths", file=sys.stderr); return 2
        key = key_of(git("rev-parse", "HEAD^{tree}", cwd=tree).stdout, a.check)
        log, answer, start, before = gates / f"{key}.log", gates / f"{key}.answer", time.time(), ""
        with open(log, "ab") as f:
            fcntl.flock(f, fcntl.LOCK_EX)      # a second gate for the same waits and takes the first one's answer
            said = answer.read_text(encoding="utf8").strip() if answer.exists() and not a.again else ""
            if said.startswith("GREEN"):
                before = time.strftime(" (same files and check as before, %m-%d %H:%M)", time.localtime(answer.stat().st_mtime))
            else:
                answer.unlink(missing_ok=True)
                f.truncate(0)
                said = run(a.check, tree, f, a.minutes)
                empty = [l.split()[1] for l in git("submodule", "status", cwd=tree).stdout.splitlines() if l.startswith("-")]
                said += f" but EMPTY submodules, not checked: {', '.join(empty)}" if empty else ""
                if said.startswith("GREEN"):      # a RED may come from the machine: the next call tries again
                    answer.write_text(said + "\n", encoding="utf8")
            green = said.startswith("GREEN")
            tail = log.read_text(encoding="utf8", errors="replace").rstrip().splitlines()[-3 if green else -15:]      # green too: were there cases at all?
            if not before and time.time() - start > float(os.environ.get("GATE_SLOW", 10)):      # seen live: three branches one after the other, 20 s each, the lead waiting at every one
                tail.append("slow check: run the next gate in the background and go on; all branches ready by then go into one call; what builds on them starts now on their merged branches")
            print("\n".join([f"{said}{before or f', {time.time() - start:.0f} s'}: {what}: {log}", *tail]))
        return 0 if green else 1
    finally:
        for s in stops:
            signal.signal(s, signal.SIG_IGN)
        drop(root)


if __name__ == "__main__":
    sys.exit(main())
