#!/usr/bin/env python3
"""The lead's state and its one-call checkpoint. Stdlib only.

State: <main checkout>/.lead/state.json (git-excluded), written only by this script; events.log is append-only and
never read back by the lead. Commands (all print compact text):

  init [--repo PATH] [--lead NAME] [--budget-usd N] [--risk GLOBS]   create .lead/ (resume if it exists); records
                      the calling session as the lead (CLAUDE_CODE_SESSION_ID), `lead.py lead local_...` changes it
  add ID k=v ...      a task row. keys: task branch base wt (path or host:path) session model effort class machine
                      status eta (HH:MM or ISO; an HH:MM before now is tomorrow) paths (a,b) watch (log:PATH;proc:PATTERN;cmd:COMMAND, or none) wave next
                      tracker (the task's id in the tracker, e.g. an Asana gid: references/tracker.md) rounds outcome
                      critic direction pipeline speed quality (the standing critics; up to 5 workers only critic). A running row needs watch= (or watch=none) and,
                      unless it is a critic, then="<next piece> | free: <next piece that needs no machine>" (or then="none: <why>")
  set ID k=v ...      update a row (status: planned running reported changes gated merged dropped parked; any other
                      value is refused - free text goes in next=). gated / merged need `review` of the branch tip and
                      gate=; force=REASON bypasses, logged. The yes opens the switching on: on="OWNER@HH:MM" (who makes the result the
                      default, by when), at merged also on=live, or on="none: <why>". lane="low: <docs | tests | off by SWITCH |
                      isolated: why>" goes in on a green gate= and is read afterwards; refused when a risk path changed
  review ID [k=v ...] print the diff stat against the base (or the last review) and record the tip as reviewed
  pick ID|CLASS [rounds]  model and effort for a class (read docs code multi design), one class up per failed round;
                      a row's own rounds= counts when no rounds are given
  queue ID [why]      a start that was refused (notification turn): flushed at the next turn that may start
  started ID session=local_...   take ID off the queue, status running
  tracked ID [closed] a comment was written on ID's tracker task now (the tick's TRACKER flag counts from it); closed: the
                      task was completed there (or commented as dropped), which a merged / dropped row needs once
  tracker ID|none     the tracker project this run keeps: from then on every open row needs its own task there (tracker=<id>,
                      or tracker=none for a row that is no work of its own) and every closed row a closed task
  lock NAME owner=ID [until=HH:MM] | unlock NAME
  note|decide|backlog|ruled TEXT   learning / user decision waiting / backlog arm / parked finding with ruling
  ask TEXT            a worker is stopped until the USER answers (session, what it waits on, the exact words and where
                      to type them): the tick flags USER FIRST on every wake until `done ask N`, and the lead's reply
                      opens with it
  done KIND N         remove entry N (1-based) from decide|backlog|ask
  whole N/M ["<case>"] how many cases pass the whole way, from the user's input to what they open, without a hand; the tick shows it
  loop GOAL until=HH:MM [measure=TEXT] | loop off   a run until the goal: the lead sets its end itself; the tick
                      shows it and flags LOOP END past the time. CRITIC / DIRECTION / PIPELINE / SPEED / QUALITY: in a loop
                      and whenever two or more workers run, until a running row with that key =1 and a session id stands
                      (critics.md)
  disk [floor=GB] [HOST:PATH ...] | disk   the volumes of every machine that must keep `floor` GB free (default 50):
                      `disk local:/ mini:/ pc:C:` sets the list, `disk` alone measures it now; the tick flags DISK
                      below the floor
  machines [idle=PCT] HOST[:win] ... | machines off | machines   every machine the run may use (`local`, SSH hosts,
                      `pc:win` for Windows). The tick flags MACHINE when one is less than PCT % busy (default 35)
  usage PCT           the weekly plan usage just read (get_usage). The tick flags HANDOFF from 90 % on while <dir>/HANDOFF.md
                      or RESUME_PROMPT.md is missing or older than an hour, and USAGE when the last read is over 3 h old
  budget [usd=N] | budget ack   today's token spend per row from the transcripts (scripts/usage.py), the daily
                      budget in API-list USD, or silence BUDGET until spend grows another 50 points of percent
  lead [local_...]    the lead's own session (default: the calling session)
  skills [REPO]       the project's skill map (.claude/lead-profile.md, "Skills for this project") against the disk: project
                      skills and installed ones the map does not name, names in its rows that are gone; exit 1 when something is to
                      settle. Needs no state; `init` and `resume` print its count as one SKILLS line
  tick [--all] [SPEC ...]   one line per active worker, flags first; exit 1 when something is flagged; flag changes
                      go to events.log (`flag+` / `flag-`) for measuring each flag's precision
                      SPEC = branch[@base][=worktree] checks branches without a state file (old checkpoint.sh style)
  show | resume | handoff [--out FILE] | wake
"""
import fnmatch
import glob
import json
import os
import re
import shlex
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from picks import pick as pick_model  # noqa: E402
import usage  # noqa: E402
import order  # noqa: E402

ACTIVE = {"running", "reported", "changes"}
SILENT_MIN = int(os.environ.get("SILENT_MIN", "45"))
DIRTY_MIN = int(os.environ.get("DIRTY_MIN", "60"))
BIG_LINES = int(os.environ.get("BIG_LINES", "100"))
TRACKER_MIN = int(os.environ.get("TRACKER_MIN", "1440"))   # a running task's tracker comment may be this old (references/tracker.md)
CRITIC_MIN = int(os.environ.get("CRITIC_MIN", "120"))     # a standing critic's round at least this often (critics.md)
DIRECTION_MIN = int(os.environ.get("DIRECTION_MIN", "60"))  # the direction critic's round at least this often
SMALL_CREW = int(os.environ.get("LEAD_SMALL_CREW", "5"))  # up to here ONE critic session asks all five questions (critics.md)
IMPROVE_MIN = int(os.environ.get("IMPROVE_MIN", "240"))   # an improvement critic is woken at least this often
# the standing critics: row key, tick flag, quiet threshold, the brief's name in critics.md
CRITICS = (("critic", "CRITIC", CRITIC_MIN, "Critic"), ("direction", "DIRECTION", DIRECTION_MIN, "Direction critic"),
           ("pipeline", "PIPELINE", IMPROVE_MIN, "Pipeline critic"), ("speed", "SPEED", IMPROVE_MIN, "Speed critic"),
           ("quality", "QUALITY", IMPROVE_MIN, "Quality critic"))
DISK_FLOOR_GB = 50                                        # free space every machine keeps (operator, 2026-12-12; machines.md)
# Thresholds above are policy [R], not calibrated: the tick logs every flag's rise and fall (`flag+` / `flag-` in
# events.log) so each one's precision can be measured and the number re-set with its date and n.
STATUSES = ("planned", "running", "reported", "changes", "gated", "merged", "dropped", "parked")
RESUME_MAX = 1500
# BIG weights unread lines: a risk path x2, docs x0, other files x1. Risk globs: the state's `risk` (init --risk),
# LEAD_RISK_GLOBS, else these (shaders, kernels).
RISK_DEFAULT = "*.usf,*.ush,*.hlsl,*.glsl,*.metal,*.cu,*.cuh,*.comp,*.wgsl,*.spv,*shader*"
DOC_GLOBS = ("*.md", "*.txt", "*.rst", "docs/*", "*/docs/*")
SESS_ROOT = os.environ.get("LEAD_SESSIONS_DIR",
                           os.path.expanduser("~/Library/Application Support/Claude/claude-code-sessions"))
PROJ_ROOT = os.environ.get("LEAD_PROJECTS_DIR", os.path.expanduser("~/.claude/projects"))
QUESTION_RE = re.compile(r"(\?\s*$|\b(shall i|should i|want me to|do you want|which (one|option|variant)|"
                         r"let me know|your call|go ahead\?|okay to|ok to proceed|ister misin|onay\w*|bekliyorum|karar senin)\b)", re.I)
FINISHED_RE = re.compile(r"\b(i am done|i'm done|done for (today|tonight)|nothing (left|else) (to do|of mine)|work is done|işim bitti|iş bitti|bitirdim|tamamlandı|yapacak bir şey kalmadı)\b", re.I)
STATUS_RE = re.compile(r"^\s*\**(DONE_WITH_CONCERNS|DONE|NEEDS_CONTEXT|BLOCKED|QUESTION|(?:MONEY|USER|READY)(?=:))\b.*", re.M)


def sh(cmd, cwd=None, timeout=40):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                           shell=isinstance(cmd, str))
        return r.returncode, r.stdout.strip()
    except (subprocess.TimeoutExpired, OSError) as e:
        return 1, f"ERR {e.__class__.__name__}"


def now():
    return time.time()


def hhmm(t=None):
    return time.strftime("%H:%M", time.localtime(t or now()))


# ---------- state ----------

def main_checkout(start="."):
    rc, common = sh(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=start)
    if rc:
        return None
    return os.path.dirname(common.rstrip("/")) if common.endswith(".git") else None


def state_dir(args):
    if "--dir" in args:
        i = args.index("--dir"); d = args[i + 1]; del args[i:i + 2]; return d
    if os.environ.get("LEAD_DIR"):
        return os.environ["LEAD_DIR"]
    d = os.getcwd()
    while d != "/":
        if os.path.exists(os.path.join(d, ".lead", "state.json")):
            return os.path.join(d, ".lead")
        d = os.path.dirname(d)
    m = main_checkout()
    return os.path.join(m or os.getcwd(), ".lead")


def load(sd):
    p = os.path.join(sd, "state.json")
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return json.load(f)


def save(sd, st):
    st["updated"] = time.strftime("%Y-%m-%d %H:%M")
    tmp = os.path.join(sd, "state.json.tmp")
    with open(tmp, "w") as f:
        json.dump(st, f, indent=1)
    os.replace(tmp, os.path.join(sd, "state.json"))


def event(sd, text):
    with open(os.path.join(sd, "events.log"), "a") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M')} {text}\n")


def kv(pairs):
    out = {}
    for p in pairs:
        if "=" not in p:
            raise SystemExit(f"expected key=value, got {p!r}")
        k, v = p.split("=", 1)
        if k == "paths":
            v = [x for x in v.split(",") if x]
        elif k == "watch":
            v = [x for x in v.split(";") if x]
        out[k] = v
    return out


def future_hhmm(v):
    """An HH:MM end earlier than now is tomorrow's ("until 01:30" said at 14:00): stored as ISO."""
    m = re.match(r"^(\d{1,2}):(\d{2})$", v or "")
    if not m:
        return v
    t = time.localtime(); end = time.mktime((t.tm_year, t.tm_mon, t.tm_mday, int(m[1]), int(m[2]), 0, 0, 0, -1))
    if end <= time.time():
        end += 86400
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(end))


def parse_eta(v):
    if not v:
        return None
    try:
        if re.fullmatch(r"\d{1,2}:\d{2}", v):
            h, m = map(int, v.split(":"))
            lt = time.localtime()
            t = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, h, m, 0, 0, 0, -1))
            return t
        return time.mktime(time.strptime(v[:16], "%Y-%m-%dT%H:%M"))
    except ValueError:
        return None


# ---------- sessions (desktop app index; best effort, absent elsewhere) ----------

_SESS = None


def session_index():
    global _SESS
    if _SESS is None:
        _SESS = {}
        for p in glob.glob(os.path.join(SESS_ROOT, "*", "*", "local_*.json")):
            try:
                with open(p) as f:
                    d = json.load(f)
                _SESS[d.get("sessionId")] = d
            except (OSError, ValueError):
                pass
    return _SESS


def last_text(d):
    """Last assistant text of a session's transcript (tail read)."""
    cli, cwd = d.get("lastAssistantCliSessionId") or d.get("cliSessionId"), d.get("cwd", "")
    if not cli:
        return None
    cands = [os.path.join(PROJ_ROOT, re.sub(r"[^A-Za-z0-9]", "-", cwd), cli + ".jsonl")]
    if not os.path.exists(cands[0]):
        cands = glob.glob(os.path.join(PROJ_ROOT, "*", cli + ".jsonl"))
    if not cands or not os.path.exists(cands[0]):
        return None
    with open(cands[0], "rb") as f:
        f.seek(0, 2); size = f.tell(); f.seek(max(0, size - 600_000))
        lines = f.read().decode("utf-8", "replace").splitlines()
    for line in reversed(lines):
        if '"assistant"' not in line:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if rec.get("type") != "assistant":
            continue
        texts = [c.get("text", "") for c in rec.get("message", {}).get("content", []) if c.get("type") == "text"]
        if texts and texts[-1].strip():
            return texts[-1].strip()
    return None


def session_info(sid):
    d = session_index().get(sid)
    if not d:
        return None
    t = now() * 1000
    working = bool(d.get("turnOpenAt"))
    info = {"state": "archived" if d.get("isArchived") else ("working" if working else "idle"),
            "quiet": int((t - (d.get("lastActivityAt") or t)) / 60000),
            "model": d.get("model"), "effort": d.get("effort"), "lead": (d.get("spawnedFrom") or {}).get("sessionId")}
    if not working:
        info["text"] = last_text(d)
    return info


# ---------- per-host probe: one shell call per host ----------

# a process under a worktree counts as the row's job unless it is the session itself, a shell or a tool
CWD_SKIP = "claude|disclaimer|node|-?zsh|-?bash|-?sh|-?fish|login|lsof|ps|awk|grep|git|ssh|tmux|screen|sed|sort|cat|less|tail"


def probe_script(items):
    """items: list of (key, kind, arg). Prints KEY<TAB>value lines."""
    parts = ['n=$(sysctl -n hw.ncpu 2>/dev/null || nproc 2>/dev/null); '
             'l=$(uptime | sed "s/.*load averages*: //" | tr -s ", " " " | cut -d" " -f1); '
             'g=$(command -v nvidia-smi >/dev/null && nvidia-smi --query-gpu=utilization.gpu,memory.used '
             '--format=csv,noheader,nounits 2>/dev/null | head -1 | tr -d " "); '
             'echo "MACHINE\tcores $n load $l${g:+ gpu% ,MiB $g}"']
    if any(kind == "live" for _, kind, _ in items):
        # every process's working directory (lsof on macOS, /proc on Linux) and the live screen sessions, once per host
        parts.append('lsof -w -d cwd -Fpcn 2>/dev/null | awk \'/^p/{p=substr($0,2)} /^c/{c=substr($0,2)} '
                     '/^n/{print "CWD\\t" p "\\t" c "\\t" substr($0,2)}\'; '
                     'if ! command -v lsof >/dev/null && [ -d /proc ]; then for d in /proc/[0-9]*; do t=$(readlink "$d/cwd" 2>/dev/null) '
                     '&& printf "CWD\\t%s\\t%s\\t%s\\n" "${d#/proc/}" "$(cat "$d/comm" 2>/dev/null)" "$t"; done; fi; '
                     'ps ax -o pid=,ppid=,comm= | awk \'{c = $3; for (i = 4; i <= NF; i++) c = c " " $i; print "PROC\\t" $1 "\\t" $2 "\\t" c}\'; '
                     'echo "SCREENS\t$(screen -ls 2>/dev/null | awk \'$1 ~ /^[0-9]+\\./{sub(/^[0-9]+\\./, "", $1); printf "%s ", $1}\')"')
    for key, kind, arg in items:
        q = shlex.quote(arg)
        if kind == "wt":
            # dirty count (untracked too); age from the OLDEST tracked modified file, so a fresh file cannot hide old work
            parts.append(f'if [ -d {q} ]; then s=$(git -C {q} status --porcelain 2>/dev/null); c=$(printf "%s" "$s" | grep -c .); '
                         f'm=$(cd {q} && printf "%s\\n" "$s" | grep -v "^??" | sed "s/^...//; s/.* -> //" | while read -r f; do [ -e "$f" ] && '
                         f'(stat -f %m "$f" 2>/dev/null || stat -c %Y "$f"); done | sort -n | head -1); '
                         f'd=$(df -k {q} | tail -1 | awk "{{print int(\\$4/1048576)}}"); '
                         f'echo "{key}\twt $c ${{m:-0}} $d"; else echo "{key}\twt missing"; fi')
        elif kind == "live":
            # command lines naming the worktree (counted here) and its real path (for the working directories, in Python)
            parts.append(f'a=$(ps ax -o args= | grep -F -- {q} | grep -v -e MACHINE -e "^grep " | grep -c .); '
                         f'r=$(cd {q} 2>/dev/null && pwd -P); echo "{key}\tlive $a $r"')
        elif kind == "log":
            parts.append(f'if [ -f {q} ]; then m=$(stat -f %m {q} 2>/dev/null || stat -c %Y {q}); '
                         f't=$(tail -c 4000 {q} | tr "\\r" "\\n" | grep -v "^[[:space:]]*$" | tail -1 | cut -c1-110); '
                         f'echo "{key}\tlog $m $t"; else echo "{key}\tlog missing"; fi')
        elif kind == "proc":
            # full command lines (never `ps comm`); drop this probe's own shells (they carry MACHINE) and the grep
            parts.append(f'echo "{key}\tproc $(ps ax -o args= | grep -F -- {q} | grep -v -e MACHINE -e "^grep " | grep -c .)"')
    return "; ".join(parts) + "; echo NOW\t$(date +%s)"


def run_probe(host, items, cmd_items):
    out = {}
    script = probe_script(items)
    if host == "local":
        rc, text = sh(["bash", "-c", script], timeout=60)
    else:
        rc, text = sh(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=6", host, "bash -c " + shlex.quote(script)],
                      timeout=60)
    if "NOW\t" not in text:
        out["MACHINE"] = "unreachable or not POSIX" if host != "local" else "probe failed"
    out["_proc"], out["_cwd"] = {}, []
    for line in text.splitlines():
        if line.startswith("PROC\t"):
            _, pid, ppid, comm = (line.split("\t") + ["", "", ""])[:4]
            out["_proc"][pid] = (ppid, os.path.basename(comm.strip()))
            continue
        if line.startswith("CWD\t"):
            out["_cwd"].append((line.split("\t") + ["", "", ""])[1:4])
            continue
        if "\t" in line:
            k, v = line.split("\t", 1)
            out.setdefault(k, v) if k != "MACHINE" else out.__setitem__(k, v)
    for key, cmd in cmd_items:
        if host == "local":
            _, t = sh(cmd, timeout=30)
        else:
            _, t = sh(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=6", host, cmd], timeout=30)
        out[key] = "cmd " + (t.splitlines()[-1][:110] if t else "(no output)")
    return out


def disk_floor(st):
    return float(os.environ.get("DISK_FLOOR_GB") or ((st or {}).get("disk") or {}).get("floor") or DISK_FLOOR_GB)


def disk_free(st, repo):
    """[(volume, free GB or None)] of the state's volumes (default: this machine's / and the repo's volume). One call
    per host, in parallel; a path that is a drive letter (C:) is asked with PowerShell. None = not reachable / no such path."""
    vols = ((st or {}).get("disk") or {}).get("volumes") or ["local:/", "local:" + os.path.abspath(repo)]
    by = {}
    for v in vols:
        h, _, path = v.partition(":")
        by.setdefault(h, []).append(path)

    def ask(h):
        paths, got = by[h], {}
        drives = [x for x in paths if re.fullmatch(r"[A-Za-z]:", x)]
        if drives:
            names = ",".join(x[0] for x in drives)
            cmd = ("powershell -NoProfile -Command \"Get-PSDrive " + names
                   + " | ForEach-Object { $_.Name + ': ' + [int64]($_.Free/1KB) }\"")
        else:
            cmd = "; ".join(f"echo \"$(df -Pk {shlex.quote(x)} 2>/dev/null | awk 'END{{print $4}}') {x}\"" for x in paths)
        if h == "local":
            _, t = sh(["bash", "-c", cmd], timeout=15)
        else:
            _, t = sh(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=6", h, cmd], timeout=20)
        for line in t.splitlines():
            if drives:
                m = re.match(r"([A-Za-z]): (\d+)\s*$", line)
                if m:
                    got[m.group(1).upper() + ":"] = int(m.group(2))
            else:
                n, _, x = line.partition(" ")
                if n.isdigit():
                    got[x] = int(n)
        return {x: got.get(x.upper() if drives else x) for x in paths}

    with ThreadPoolExecutor(max_workers=8) as ex:
        res = dict(zip(by, ex.map(ask, by)))
    out = []
    for v in vols:
        h, _, path = v.partition(":")
        k = res[h].get(path)
        out.append((v, None if k is None else k / 1048576))
    return out


def machines_busy(st):
    """[(machine, busy % or None, cores)] of the machines the run may use (`lead.py machines`), asked in parallel: the
    one-minute load over the cores, on Windows the processor load. None = not reachable."""
    def ask(m):
        h, _, kind = m.partition(":")
        if kind == "win":
            cmd = ("powershell -NoProfile -Command \"$p = Get-CimInstance Win32_Processor; "
                   "[string][int]($p | Measure-Object LoadPercentage -Average).Average + ' ' + "
                   "($p | Measure-Object NumberOfLogicalProcessors -Sum).Sum\"")
        else:
            cmd = ('n=$(sysctl -n hw.ncpu 2>/dev/null || nproc); uptime | sed "s/.*load averages*: //" | tr -s ", " " " '
                   '| awk -v n="$n" \'{printf "%d %d\\n", 100 * $1 / n, n}\'')
        if h == "local":
            _, t = sh(["bash", "-c", cmd], timeout=15)
        else:
            _, t = sh(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=6", h, cmd], timeout=25)
        got = re.findall(r"^(\d+) (\d+)\s*$", t, re.M)
        return (h, int(got[-1][0]), int(got[-1][1])) if got else (h, None, 0)

    names = ((st or {}).get("machines") or {}).get("names") or []
    with ThreadPoolExecutor(max_workers=8) as ex:
        return list(ex.map(ask, names))


def jobs_under(probe, paths):
    """Names of processes whose working directory is under one of `paths`, minus the session's own processes
    (tools, shells, and helpers that descend from `claude` with no shell in between: MCP servers)."""
    procs, found = probe.get("_proc", {}), []
    skip = re.compile(rf"^({CWD_SKIP})$")
    for pid, comm, path in probe.get("_cwd", []):
        if not any(path == q or path.startswith(q.rstrip("/") + "/") for q in paths if q):
            continue
        comm = os.path.basename(comm)
        if skip.match(comm):
            continue
        p, depth, keep = procs.get(pid, ("", ""))[0], 0, True
        while p and p not in ("0", "1") and depth < 40:
            pc = procs.get(p, ("", ""))[1]
            if re.match(r"^-?(zsh|bash|sh|fish|screen|tmux)$", pc):
                break
            if pc in ("claude", "disclaimer"):
                keep = False; break
            p, depth = procs.get(p, ("", ""))[0], depth + 1
        if keep and comm not in found:
            found.append(comm)
    return found


# ---------- git ----------

def git_facts(repo, branch, base, paths):
    ref = None
    for r in (f"origin/{branch}", branch):
        if sh(["git", "rev-parse", "-q", "--verify", r + "^{commit}"], cwd=repo)[0] == 0:
            ref = r; break
    if not ref:
        return {"missing": True}
    f = {"ref": ref}
    _, ct = sh(["git", "log", "-1", "--format=%ct", ref], cwd=repo)
    f["age"] = int((now() - int(ct or now())) / 60)
    if base:
        _, n = sh(["git", "rev-list", "--count", f"{base}..{ref}"], cwd=repo)
        f["commits"] = int(n or 0)
        _, ns = sh(["git", "diff", "--numstat", f"{base}...{ref}"], cwd=repo)
        rows = []
        for line in ns.splitlines():
            a, d, p = (line.split("\t") + ["", "", ""])[:3]
            a = int(a) if a.isdigit() else 0; d = int(d) if d.isdigit() else 0
            rows.append((a + d, a, d, p))
        f["add"] = sum(r[1] for r in rows); f["del"] = sum(r[2] for r in rows)
        f["files"] = [r[3] for r in rows]
        rows.sort(reverse=True)
        f["top"] = f"{rows[0][3]}({rows[0][0]})" if rows else ""
        if paths:
            out = [p for p in f["files"] if not any(p == q.rstrip("/") or p.startswith(q.rstrip("/") + "/") for q in paths)]
            f["outside"] = out
        _, subj = sh(["git", "log", "-1", "--format=%s", ref], cwd=repo)
        f["subject"] = subj[:60]
    return f


def tip_of(repo, branch):
    """Full sha of the branch tip (origin first), or None."""
    for r in (f"origin/{branch}", branch):
        rc, out = sh(["git", "rev-parse", "-q", "--verify", r + "^{commit}"], cwd=repo)
        if rc == 0 and out:
            return out
    return None


def full_sha(repo, rev):
    rc, out = sh(["git", "rev-parse", "-q", "--verify", f"{rev}^{{commit}}"], cwd=repo)
    return out if rc == 0 and out else None


def risk_globs(st):
    g = (st or {}).get("risk") or os.environ.get("LEAD_RISK_GLOBS") or RISK_DEFAULT
    return [x.strip() for x in g.split(",") if x.strip()]


def weight(path, risk):
    base = os.path.basename(path)
    if any(fnmatch.fnmatch(path, g) or fnmatch.fnmatch(base, g) for g in risk):
        return 2
    if any(fnmatch.fnmatch(path, g) for g in DOC_GLOBS):
        return 0
    return 1


def unread(repo, since, ref, risk):
    """(weighted lines, doc lines, top risk-or-code file) changed in since...ref."""
    _, ns = sh(["git", "diff", "--numstat", f"{since}...{ref}"], cwd=repo)
    tot = docs = 0; top = ("", 0)
    for line in ns.splitlines():
        a, d, p = (line.split("\t") + ["", "", ""])[:3]
        n = (int(a) if a.isdigit() else 0) + (int(d) if d.isdigit() else 0)
        w = weight(p, risk)
        tot += w * n
        if w == 0:
            docs += n
        elif w * n > top[1]:
            top = (p, w * n)
    return tot, docs, top


def lead_session(st):
    """The lead's desktop session id: the state's, else the calling session's (CLAUDE_CODE_SESSION_ID is its CLI id)."""
    if (st or {}).get("lead_session"):
        return st["lead_session"]
    cli = os.environ.get("CLAUDE_CODE_SESSION_ID")
    if cli:
        for sid, d in session_index().items():
            if cli in (d.get("cliSessionId"), d.get("lastAssistantCliSessionId")):
                return sid
    return None


def day_start():
    lt = time.localtime()
    return time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1))


def spend_today(sd, st):
    """({session: totals}, unpriced) for today's sessions of the rows and the lead."""
    idx = session_index()
    t0 = day_start() * 1000
    sids = [str(v.get("session", "")) for v in st["rows"].values()] + [lead_session(st) or ""]
    sids = [x for x in sids if x.startswith("local_") and (idx.get(x, {}).get("lastActivityAt") or 0) >= t0]
    return usage.spend(sd, sids, idx, PROJ_ROOT)


# ---------- tick ----------

def compact(text, n=110):
    t = " ".join(text.split())
    return t if len(t) <= n else "…" + t[-(n - 1):]


def tick(sd, st, argv):
    show_all = "--all" in argv
    specs = [a for a in argv if not a.startswith("--")]
    repo = (st or {}).get("repo") or main_checkout() or "."
    rows = {}
    if specs:
        for i, s in enumerate(specs):
            wt = base = ""; br = s
            if "=" in br:
                br, wt = br.split("=", 1)
            if "@" in br:
                br, base = br.split("@", 1)
            rows[br] = {"branch": br, "base": base, "wt": wt, "status": "running"}
    else:
        if not st:
            print("no state: run `lead.py init` (or pass branch@base=worktree specs)"); return 2
        rows = {k: v for k, v in st["rows"].items() if v.get("status") in ACTIVE}
    sh(["git", "fetch", "-q", "--prune", "origin"], cwd=repo, timeout=60)
    prev = {}
    snap = os.path.join(sd, "tick.json") if st else None
    if snap and os.path.exists(snap):
        with open(snap) as f:
            prev = json.load(f)
    risk = risk_globs(st)
    # probes grouped per host
    hosts = {"local": ([], [])}
    for rid, r in rows.items():
        wt = r.get("wt", "")
        host = "local"
        if wt and ":" in wt and not os.path.isdir(wt):
            host, wt = wt.split(":", 1)
        r["_host"] = host
        items, cmds = hosts.setdefault(host, ([], []))
        if wt:
            items.append((f"{rid}.wt", "wt", wt))
            items.append((f"{rid}.live", "live", wt))
        for w in r.get("watch", []):
            kind, _, arg = w.partition(":")
            if kind in ("log", "proc"):
                items.append((f"{rid}.{kind}", kind, os.path.expanduser(arg) if host == "local" else arg))
            elif kind == "cmd":
                cmds.append((f"{rid}.cmd", arg))
    probes = {h: run_probe(h, i, c) for h, (i, c) in hosts.items() if i or c or h == "local"}
    lines, quiet, flagged, cur = [], [], 0, {}
    raised = []          # (row, KIND, text) for the flag log
    file_owner = {}
    for rid, r in rows.items():
        g = git_facts(repo, r.get("branch", rid), r.get("base"), r.get("paths")) if r.get("branch") else {"missing": True}
        p = probes.get(r["_host"], {})
        flags, parts = [], []
        sess = session_info(r["session"]) if r.get("session") else None
        live = None          # True: a job of this row is alive (declared or found under its worktree)
        if "missing" in g:
            parts.append("branch not pushed")
        else:
            c = f"{g.get('commits', '?')}c" if "commits" in g else ""
            parts.append(f"{c} last {g['age']}m" + (f" +{g['add']}/-{g['del']} top {g['top']}" if "add" in g else ""))
            for fpath in g.get("files", []):
                file_owner.setdefault(fpath, []).append(rid)
            cur[rid] = {"lines": g.get("add", 0) + g.get("del", 0), "age": g["age"]}
            since = r.get("reviewed") or r.get("base")
            if since:
                w, docs, top = unread(repo, since, g["ref"], risk)
                cur[rid]["unread"] = w
                was = prev.get(rid, {}).get("unread", -1 if rid not in prev else prev[rid].get("lines", 0))
                label = "since review" if r.get("reviewed") else "since base"
                if w > BIG_LINES and w > was:
                    flags.append(f"BIG {w} unread weighted lines {label} (top {top[0]} {top[1]}): read the hunks, "
                                 f"then `lead.py review {rid}`")
                if docs:
                    parts.append(f"docs {docs} unread")
            if g.get("outside"):
                flags.append(f"DRIFT {len(g['outside'])} files outside brief: {g['outside'][0]}")
            if r.get("reviewed") and r.get("status") in ("reported", "changes", "gated"):
                tip = full_sha(repo, g["ref"])
                rev = full_sha(repo, r["reviewed"])
                if tip and tip != rev:
                    _, n = sh(["git", "rev-list", "--count", f"{r['reviewed']}..{tip}"], cwd=repo)
                    flags.append(f"UNREVIEWED +{n or '?'} commits after the review ({tip[:9]}): `lead.py review {rid}` "
                                 "before any gate or merge")
        wtv = p.get(f"{rid}.wt")
        if wtv and wtv.startswith("wt "):
            bits = wtv.split()
            if bits[1] == "missing":
                parts.append("worktree missing")
            else:
                n, m = int(bits[1]), int(bits[2] or 0)
                if n:
                    age = int((now() - m) / 60) if m else 0
                    parts.append(f"dirty {n} ({age}m)")
                    if age > DIRTY_MIN:
                        flags.append(f"DIRTY {age}m: 'commit and push'")
        lg = p.get(f"{rid}.log")
        if lg and lg.startswith("log ") and "missing" not in lg[:12]:
            _, mt, *t = lg.split(" ", 2) + [""]
            la = int((now() - int(mt)) / 60) if mt.isdigit() else -1
            parts.append(f"log {la}m \"{compact(' '.join(t), 70)}\"")
        elif lg:
            parts.append("log missing")
        pr = p.get(f"{rid}.proc")
        declared = None
        if pr:
            declared = int(pr.split()[1]) > 0
            parts.append("job alive" if declared else "job NOT running")
        # jobs the row did not declare: command lines naming its worktree, processes inside it, screens named after it
        auto = []
        lv = p.get(f"{rid}.live", "")
        if lv.startswith("live "):
            bits = lv.split(" ", 2) + ["", ""]
            if bits[1].isdigit() and int(bits[1]) > 0:
                auto.append(f"{bits[1]} cmd")
            wt_ = r.get("wt", "").split(":", 1)[1] if r["_host"] != "local" else r.get("wt", "")
            auto += jobs_under(p, [wt_, bits[2].strip()])[:3]
        names = {rid.lower()} | ({r["branch"].rsplit("/", 1)[-1].lower()} if r.get("branch") else set())
        names = {x for x in names if len(x) >= 2}
        for scr in p.get("SCREENS", "").split():
            if any((len(x) >= 3 and x in scr.lower()) or re.search(rf"(^|[._-]){re.escape(x)}([._-]|$)", scr.lower())
                   for x in names):
                auto.append(f"screen {scr}")
        if auto and not declared:
            parts.append("job alive (found: " + ", ".join(auto[:3]) + ")")
        live = True if (declared or auto) else (False if declared is False else None)
        if p.get(f"{rid}.cmd"):
            parts.append(compact(p[f"{rid}.cmd"], 80))
        if sess:
            parts.append(f"sess {sess['state']} {sess['quiet']}m")
            sm, se = sess.get("model"), sess.get("effort")
            if r.get("model") and sm and r["model"] not in (sm, sm.replace("claude-", "").split("-")[0]):
                flags.append(f"MODEL ledger {r['model']} vs session {sm}")
            elif r.get("effort") and se and r["effort"] != se:
                flags.append(f"MODEL effort ledger {r['effort']} vs session {se}")
            text = sess.get("text") or ""
            if sess["state"] == "idle" and text:
                st_line = STATUS_RE.search(text)
                tail = text[-300:]
                if st_line and st_line.group(1) not in ("QUESTION", "MONEY", "USER"):
                    flags.append(f"REPORT {compact(st_line.group(0), 90)}")
                elif st_line or QUESTION_RE.search(tail):
                    flags.append(f"QUESTION \"{compact(tail, 120)}\": answer now")
                elif r.get("status") in ("running", "planned") and live is not True and FINISHED_RE.search(tail):
                    flags.append(f"FINISHED \"{compact(tail, 80)}\": close the row (merged / dropped) in this turn; "
                                 "its session stays open for the user")
                elif r.get("status") == "running" and live is not True:
                    flags.append(f"IDLE \"{compact(tail, 80)}\": status now")
            elif sess["state"] == "idle" and r.get("status") == "running" and live is not True:
                flags.append("IDLE (no last message): status now")
            if (sess["state"] == "idle" and r.get("status") == "running" and live is True and not r.get("second")
                    and not flags):
                own_ = str(r.get("then", "")).partition("free:")[2].strip()
                flags.append("WAITING its job runs without it: give it a second task now " + (f"- its own: {own_[:80]} " if own_ else "") +
                             f"(`lead.py set {rid} second=<task>`; second=none when its job needs it soon)")
        if "missing" not in g and g.get("age", 0) > SILENT_MIN and r.get("status") == "running":
            if live is True or (sess and sess["state"] == "working"):
                parts.append("(no commit, but alive)")
            else:
                flags.append(f"SILENT {g['age']}m: 'one-line status now'")
        if declared is False and r.get("status") == "running":
            flags.append("JOB DEAD: ask or re-plan")
        eta = parse_eta(r.get("eta"))
        if eta and now() > eta and r.get("status") == "running":
            flags.append(f"ETA {r.get('eta')} passed: status + new ETA")
        last_c = r.get("tracked_at") or r.get("since")
        if r.get("tracker") not in (None, "", "none") and r.get("status") == "running" and last_c and now() - float(last_c) > TRACKER_MIN * 60:
            flags.append(f"TRACKER {int((now() - float(last_c)) // 60)}m without a comment on {r['tracker']}: comment now, then `lead.py tracked {rid}`")
        if st.get("tracker_project") and not r.get("tracker") and r.get("status") in ("running", "reported", "changes", "gated"):
            flags.append(f"TRACKER no task: create it in {st['tracker_project']} now, then `lead.py set {rid} tracker=<id>`")
        name = rid + (f" {r['task'][:24]}" if r.get("task") else "")
        mdl = (r.get("model", "").replace("claude-", "").split("-")[0] + "/" + r.get("effort", "")[:3]) if r.get("model") else ""
        head = f"{name} [{r.get('status', '?')}{' ' + mdl if mdl else ''}{' @' + r['_host'] if r['_host'] != 'local' else ''}]"
        changed = prev.get(rid, {}).get("age") != cur.get(rid, {}).get("age")
        for fl in flags:
            raised.append((rid, fl.split()[0], fl))
        if flags:
            flagged += 1
            lines.append(f"! {head} " + " | ".join(parts) + "\n    -> " + "; ".join(flags))
        elif show_all or changed or not prev.get(rid):
            lines.append(f"  {head} " + " | ".join(parts))
        else:
            quiet.append(rid)
    for fpath, owners in file_owner.items():
        if len(owners) > 1:
            lines.append(f"! OVERLAP {','.join(owners)} on {fpath}: the later stops at a commit, waits for the earlier merge")
            raised.append(("-", "OVERLAP", fpath))
            flagged += 1
            break
    if quiet:
        lines.append("  unchanged, no flags: " + " ".join(quiet))
    for h, pv in probes.items():
        lines.append(f"  machine {h}: {pv.get('MACHINE', '?')}")
    if st:
        def glob_flag(kind, text):
            nonlocal flagged
            lines.append("! " + text); raised.append(("-", kind, text)); flagged += 1
        bad = [k for k, v in st["rows"].items() if v.get("status") not in STATUSES]
        if bad:
            glob_flag("STATUS", f"STATUS unknown on {', '.join(bad[:6])}: `lead.py set <id> status=<{'|'.join(STATUSES)}>` "
                      "(free text goes in next=); the tick cannot see these rows")
        floor, room = disk_floor(st), []
        for v, free in (disk_free(st, repo) if floor else []):
            if free is not None and free < floor:
                glob_flag("DISK", f"DISK {v} {free:.0f} GB free < {floor:.0f}: free {floor - free:.0f} GB in this turn "
                          "(machines.md, Disk floor)")
            else:
                room.append(f"{v} " + ("?" if free is None else f"{free:.0f}"))
        if room:
            lines.append("  disk free GB: " + ", ".join(room))
        use = st.get("usage") or {}
        if use and now() - use["at"] > 3 * 3600:
            glob_flag("USAGE", f"USAGE last read {int((now() - use['at']) / 3600)} h ago ({use['pct']:.0f} %): read it, then `lead.py usage PCT`")
        if use and use["pct"] >= 90:
            old = [f for f in ("HANDOFF.md", "RESUME_PROMPT.md") if not os.path.exists(os.path.join(sd, f))
                   or now() - os.path.getmtime(os.path.join(sd, f)) > 3600]
            if old:
                glob_flag("HANDOFF", f"HANDOFF plan at {use['pct']:.0f} %: write {' and '.join(old)} in {sd} now "
                          "(state.md, Another account goes on)")
        limit, calm = float((st.get("machines") or {}).get("idle", 35)), []
        for m, busy, cores in machines_busy(st):
            if busy is not None and busy < limit:
                glob_flag("MACHINE", f"MACHINE {m} {busy} % busy of {cores} cores: give it work in this turn "
                          "(checkpoint.md, Nothing stands still)")
            else:
                calm.append(f"{m} " + ("not reachable" if busy is None else f"{busy} %"))
        if calm:
            lines.append("  machines busy: " + ", ".join(calm))
        if st.get("pending"):
            glob_flag("PENDING", "PENDING STARTS " + ", ".join(f"{x['id']}({x.get('why', '')})" for x in st["pending"])
                      + ": start them now if this turn may start sessions (a user turn), else leave queued")
        undone = [f"{k}({v['tracker']})" for k, v in st["rows"].items() if st.get("tracker_project")
                  and v.get("status") in ("merged", "dropped") and v.get("tracker") not in (None, "", "none")
                  and not v.get("tracker_closed")]
        if undone:
            glob_flag("TRACKER", f"TRACKER still open for closed rows {' '.join(undone[:8])}: merged -> result comment and completed, "
                      "dropped -> say why; then `lead.py tracked <row> closed`")
        lead_sid = lead_session(st)
        unarchived, closed = [], {}
        for k, v in st["rows"].items():
            sid = str(v.get("session", ""))
            if v.get("status") not in ("merged", "dropped") or v.get("archived") or not sid.startswith("local_"):
                continue
            if not session_index():
                unarchived.append(k); continue
            si = session_info(sid)
            if si is None:
                closed.setdefault("gone", []).append(k)            # no such session: nothing to archive
            elif si.get("state") == "archived":
                closed.setdefault("archived", []).append(k)
            elif lead_sid and si.get("lead") and si["lead"] != lead_sid:
                closed.setdefault("unreachable", []).append(k)     # another lead's worker: archive_session cannot reach it
            else:
                unarchived.append(k)
        if closed:
            for why, ids in closed.items():
                for k in ids:
                    st["rows"][k]["archived"] = 1 if why != "unreachable" else "unreachable"
                event(sd, f"archived ({why}): " + " ".join(ids))
            save(sd, st)
            mine = closed.get("archived", []) + closed.get("gone", [])
            if mine:
                glob_flag("CLEANUP", "CLEANUP " + ", ".join(mine[:8]) + ": session archived by the user (or gone) - "
                          "remove its worktree if one is left (nothing uncommitted or unpushed first)")
            if closed.get("unreachable"):
                lines.append(f"  closed {len(closed['unreachable'])} rows started by another lead (their sessions are not "
                             f"this lead's to archive; the sidebar can): {' '.join(closed['unreachable'][:8])}")
        # a finished worker's live session stays open for the user (no flag): the lead never archives it
        for name, lk in (st.get("locks") or {}).items():
            u = parse_eta(lk.get("until"))
            text = f"lock {name}: {lk.get('owner')} since {lk.get('since')} until {lk.get('until', '?')}"
            if u and now() > u:
                glob_flag("OVERDUE", text + " OVERDUE: hand on or extend")
            else:
                lines.append("  " + text)
        budget_lines(sd, st, lines, glob_flag)
        running = sum(1 for v in st["rows"].values() if v.get("status") == "running")
        cap = st.get("cap")
        if cap and running < int(cap) and st.get("backlog"):
            glob_flag("CAPACITY", f"CAPACITY {running}/{cap} running, backlog {len(st['backlog'])}: start '{st['backlog'][0][:60]}'")
        lp = st.get("loop")
        if lp:
            u = parse_eta(lp.get("until"))
            if u and now() > u:
                glob_flag("LOOP", f"LOOP END {lp.get('until')} reached ({lp.get('goal', '')[:60]}): report the goal's measure, "
                          "then `lead.py loop off` or set a new end")
            else:
                lines.append(f"  loop until {lp.get('until', '?')}: {lp.get('goal', '')[:70]}"
                             + (f" | measure: {lp['measure'][:50]}" if lp.get("measure") else ""))
        # the standing critic SESSIONS (CRITICS) beside every run with two or more workers, and beside every loop
        # (critics.md): each has its own row key and its own flag. Each counts only as a running row
        # with a session id the app knows; a planned row, a row without a session or a subagent round does not.
        is_on = lambda v, key: str(v.get(key, "")) in ("1", "true")
        workers = sum(1 for v in st["rows"].values() if v.get("status") == "running"
                      and not any(is_on(v, c[0]) for c in CRITICS))
        if lp or workers >= 2:
            for key, flag, quiet_min, brief in (CRITICS if workers > SMALL_CREW else CRITICS[:1]):
                live, why = [], []
                for k, v in st["rows"].items():
                    if not is_on(v, key) or v.get("status") in ("merged", "dropped"):
                        continue
                    sid = str(v.get("session", ""))
                    si = session_info(sid) if sid and session_index() else None
                    if v.get("status") != "running":
                        why.append(f"{k} {v.get('status')}")
                    elif not sid:
                        why.append(f"{k} has no session")
                    elif session_index() and (si is None or si.get("state") == "archived"):
                        why.append(f"{k} session {sid} not found or archived")
                    else:
                        live.append(k)
                        if si and si.get("quiet", 0) > quiet_min:
                            glob_flag(flag, f"{flag} {k} quiet {si['quiet']}m: send it the newest results for a round")
                if not live:
                    glob_flag(flag, f"{flag} none ({'a loop' if lp else f'{workers} workers'}"
                              + (f"; {', '.join(why[:3])}" if why else "") + f"): start the {brief.lower()} SESSION now "
                              f"(critics.md \"{brief}\", class design), then `lead.py add <id> session=local_... "
                              f"status=running {key}=1 watch=none`; a subagent round or a planned row does not count")
        for text_ in order.flags(sd, st["rows"], workers):         # every order has its card, every part an owner (order.py)
            glob_flag("ORDER", text_)
        off_ = [(k, *v["on"].split("@", 1)) for k, v in st["rows"].items() if v.get("status") in ("gated", "merged") and "@" in str(v.get("on", ""))]
        late_ = [x for x in off_ if now() > (parse_eta(x[2]) or 0)]
        if late_:
            glob_flag("NOT ON", "NOT ON " + ", ".join(f"{k} ({w}, due {t[11:16]})" for k, w, t in late_[:8])
                      + ": the yes is given and the result is not the default: its owner makes that commit now, alone; then `lead.py set <id> on=live`")
        if len(off_) > len(late_):
            lines.append("  yes, not on: " + ", ".join(f"{k} ({w} {t[11:16]})" for k, w, t in off_ if (k, w, t) not in late_))
        unread_ = [k for k, v in st["rows"].items() if v.get("status") == "merged" and v.get("lane") and not v.get("reviewed")]
        if unread_:
            lines.append("  in by the low-risk lane, still to read: " + " ".join(unread_[:8]))
        if st.get("whole"):
            w_ = st["whole"]
            lines.append(f"  whole way without a hand: {w_['n']} of {w_['m']}, counted {int((now() - w_['at']) / 60)}m ago" + (f" ({w_['case']})" if w_.get("case") else ""))
        lists = {os.path.basename(p)[:-3]: open(p, encoding="utf-8").read().count("- [ ] ") for p in glob.glob(os.path.join(sd, "lists", "*.md"))}
        if lists:
            lines.append("  free pieces: " + ", ".join(f"{g} {n}" for g, n in sorted(lists.items())))
        if st.get("decide"):
            lines.append(f"  waiting on the user: {len(st['decide'])}")
        for i, a in enumerate(st.get("ask") or [], 1):
            t_ = a.get("text", "") if isinstance(a, dict) else str(a)
            age = int((now() - float(a.get("at", now()))) // 60) if isinstance(a, dict) else 0
            glob_flag("USER", f"USER FIRST {i} ({age}m): \"{compact(t_, 140)}\" - the first paragraph of your reply, "
                      "alone, with the session link and the exact words to type there; `lead.py done ask "
                      f"{i}` once answered")
        # flag log: one line when a flag rises and one when it clears, so each flag's precision can be measured later
        now_flags = {f"{r_} {k_}": t_[:100] for r_, k_, t_ in raised}
        before = prev.get("_flags", {})
        for key in now_flags.keys() - before.keys():
            event(sd, f"flag+ {key} {now_flags[key]}")
        for key in before.keys() - now_flags.keys():
            event(sd, f"flag- {key}")
        cur["_flags"] = now_flags
        with open(snap, "w") as f:
            json.dump(cur, f)
    print(f"tick {hhmm()} {len(rows)} active, {flagged} flagged")
    if rows:
        lines.append("  USAGE: plan's weekly limit (get_usage) read in the last few hours? pace = (100 - used) / days left, % per day")
    print("\n".join(lines))
    if not flagged:
        print("nothing to act on: end the turn")
    return 1 if flagged else 0


# ---------- the project's skill map (references/profile-template.md, "Skills for this project") ----------

SKILL_RE = re.compile(r"`/([A-Za-z0-9][\w.-]*(?::(?:[\w.-]+|\*))?)(?: [^`]*)?`")   # `/name`, `/plugin:name`, `/plugin:*`; no path


def read_json(path):
    try:
        with open(path) as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def skill_dirs(root):
    return sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(root, "*", "SKILL.md")))


def skill_map(repo):
    """(names in the rows, on the "- Built in" line, on the "- Not used here" line), or None without the section."""
    try:
        with open(os.path.join(repo, ".claude", "lead-profile.md"), encoding="utf-8") as f:
            m = re.search(r"^## Skills for this project[^\n]*\n(.*?)(?=^## |\Z)", f.read(), re.M | re.S)
    except OSError:
        return None
    if not m:
        return None
    rows, built, unused = set(), set(), set()
    into = rows
    for line in m[1].splitlines():
        if not line.startswith("  "):                    # an indented line goes on with the list line above it
            into = (built if re.match(r"[-*] \**Built in\b", line, re.I) else
                    unused if re.match(r"[-*] \**Not used here\b", line, re.I) else rows)
        into.update(SKILL_RE.findall(line))
    return rows - built, built, unused - rows - built


def skills_on_disk(repo):
    """({project skill: folder}, {installed skill: True when it is live here}). Installed: the user's own, those of enabled
    plugins as plugin:name, and claude.ai's synced copies, of which only the newest account's count as live. Plugins synced
    from claude.ai are left out: their folders do not say whether they are switched on."""
    conf = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    project = {n: f"{d}/{n}" for d in (".claude/skills", "skills") for n in skill_dirs(os.path.join(repo, d))}
    have = {n: True for n in skill_dirs(os.path.join(conf, "skills")) if n not in project}
    enabled = {}
    for p in (os.path.join(conf, "settings.json"), os.path.join(repo, ".claude", "settings.json"),
              os.path.join(repo, ".claude", "settings.local.json")):
        enabled.update(read_json(p).get("enabledPlugins") or {})
    home = main_checkout(repo) or repo
    for key, entries in (read_json(os.path.join(conf, "plugins", "installed_plugins.json")).get("plugins") or {}).items():
        for e in entries if enabled.get(key, True) is not False else []:
            if e.get("projectPath") in (None, repo, home):
                have.update((f"{key.split('@')[0]}:{n}", True) for n in skill_dirs(os.path.join(e.get("installPath") or "", "skills")))
    synced = glob.glob(os.path.join(conf, "skills", "synced", "*", "manifest.json"))
    age = {p: read_json(p).get("lastUpdated") or 0 for p in synced}
    for p in sorted(synced, key=age.get):                # the newest account last: its entries win
        have.update((f"anthropic-skills:{n}", p == max(synced, key=age.get)) for n in skill_dirs(os.path.dirname(p)))
    return project, have


def skill_named(full, names):
    """Does one of `names` mean the skill `full` (`skill` or `plugin:skill`)? A bare name fits any plugin's skill."""
    return full in names or full.split(":")[-1] in names or (":" in full and full.split(":")[0] + ":*" in names)


def skill_check(repo):
    """The map against the disk, as the lists that `skills` prints. `gone` is to be settled: a name in the rows that a skill
    here should have. `absent` is only told, because it may be right on another machine: a plugin that is not installed here,
    and whatever the map does not use anyway."""
    project, have = skills_on_disk(repo)
    got = skill_map(repo)
    rows, built, unused = got or (set(), set(), set())
    named = rows | unused
    every = list(project) + list(have)
    lost = {n for n in named if not any(skill_named(full, {n}) for full in every)}
    plugins = {n.split(":")[0] for n in have if ":" in n}
    gone = {n for n in lost & rows if ":" not in n or n.split(":")[0] in plugins}
    return {"map": got is not None, "named": named, "built": built, "project": project,
            "installed": [n for n, live in have.items() if live],
            "new_project": sorted(n for n in project if not skill_named(n, named)),
            "new_installed": sorted(n for n, live in have.items() if live and not skill_named(n, named)),
            "gone": sorted(gone), "absent": sorted(lost - gone)}


def skills_to_settle(c):
    return len(c["new_project"]) + len(c["new_installed"]) + len(c["gone"])


def skills_text(repo):
    c = skill_check(repo)
    where = os.path.join(repo, ".claude", "lead-profile.md")
    out = [f"skill map {where}: {len(c['named'])} named, {len(c['project'])} project skills, {len(c['installed'])} installed"
           if c["map"] else f"no skill map: {where} has no section \"Skills for this project\" (references/profile-template.md)"]
    if c["new_project"]:
        out.append("project skills not in the map: " + ", ".join(f"{n} ({c['project'][n]})" for n in c["new_project"]))
    groups = {}
    for n in c["new_installed"]:
        groups.setdefault(n.split(":")[0] if ":" in n else "", []).append(n)
    if groups:
        out.append("installed skills not in the map: " + ", ".join(
            f"{g}:* ({len(v)})" if g and len(v) == sum(x.startswith(g + ":") for x in c["installed"]) > 1 else ", ".join(v)
            for g, v in sorted(groups.items())))
    if c["gone"]:
        out.append("in a row but gone (renamed or removed): " + ", ".join(c["gone"]))
    if c["absent"]:
        out.append("not on this machine, not counted (take out only what is gone on every machine): " + ", ".join(c["absent"]))
    if c["built"]:
        out.append("built in, no file to check: " + ", ".join(sorted(c["built"])))
    n = skills_to_settle(c)
    out.append(f"{n} to settle: give each a row or the \"Not used here\" line, take gone names out, commit the profile"
               if n or not c["map"] else "the map is current")
    return "\n".join(out), 1 if n or not c["map"] else 0


def skills_line(repo):
    """One line for `resume`, or nothing when the map is current."""
    c = skill_check(repo)
    n = skills_to_settle(c)
    return f"SKILLS {'map: ' + str(n) + ' to settle' if c['map'] else 'no map'}: run `lead.py skills`\n" if n or not c["map"] else ""


def profile_repo(st):
    """The checkout whose profile counts: the one the caller stands in when it has a profile, else the state's repo."""
    rc, top = sh(["git", "rev-parse", "--show-toplevel"])
    if not rc and os.path.exists(os.path.join(top, ".claude", "lead-profile.md")):
        return top
    return (st or {}).get("repo") or (top if not rc else os.getcwd())


def resume_print(sd, st):
    line = skills_line(profile_repo(st))
    return line + resume_text(sd, st, RESUME_MAX - len(line.encode()))


def money(x):
    return f"${x:,.2f}" if x < 10 else f"${x:,.0f}"


def budget_lines(sd, st, lines, glob_flag):
    """Token budget (API-list USD per day, from the transcripts); the old start points only when no USD budget is set."""
    ack = st.get("budget_ack")
    unit = "usd" if st.get("budget_usd") else "points"
    if isinstance(ack, dict):     # a token budget's ack holds for its day; a points ack until the points move on
        ack_pct = ack.get("pct") if ack.get("unit") == unit and (unit == "points" or ack.get("day") == time.strftime("%Y-%m-%d")) else None
    else:
        ack_pct = ack if isinstance(ack, (int, float)) and unit == "points" else None
    if st.get("budget_usd"):
        b = float(st["budget_usd"])
        sp, unpriced = spend_today(sd, st)
        usd = sum(x["usd"] for x in sp.values())
        pct = int(round(100 * usd / b)) if b else 0
        rid_of = {str(v.get("session")): k for k, v in st["rows"].items()}
        top = sorted(((x["usd"], rid_of.get(s_, "lead" if s_ == lead_session(st) else s_[:14])) for s_, x in sp.items()),
                     reverse=True)[:3]
        detail = f"{money(usd)} of {money(b)} today (" + ", ".join(f"{n} {money(u)}" for u, n in top) + ")" + (
            f" [unpriced as opus: {', '.join(unpriced)}]" if unpriced else "")
        if pct >= 80 and (ack_pct is None or pct >= int(ack_pct) + 50):
            glob_flag("BUDGET", f"BUDGET {pct}% {detail}: cut optional tracks" + (
                "; start nothing new unless the user asks (then `lead.py budget ack`), autonomous: `lead.py decide`"
                if pct >= 100 else ""))
        else:
            lines.append(f"  budget {pct}% {detail}" + (f", acknowledged at {ack_pct}%" if ack_pct is not None else ""))
        return
    b, s = st.get("budget"), st.get("spent", 0)
    if b:
        pct = int(100 * float(s) / float(b))
        label = f"({s}/{b} start points: counts starts, not tokens; `lead.py budget usd=N` measures tokens)"
        if pct >= 80 and (ack_pct is None or pct >= int(ack_pct) + 50):
            glob_flag("BUDGET", f"BUDGET {pct}% {label}: cut optional tracks" + (
                "; start nothing new unless the user asks (then `lead.py budget ack`), autonomous: `lead.py decide`"
                if pct >= 100 else ""))
        elif pct >= 80:
            lines.append(f"  budget {pct}% {label}, acknowledged at {ack_pct}%")


# ---------- views ----------

def row_line(rid, r):
    keys = ["task", "status", "branch", "base", "session", "class", "model", "effort", "rounds", "machine", "eta", "next", "then", "on", "lane",
            "tracker", "reviewed", "gate", "merge", "outcome", "archived", "critic", "direction", "pipeline", "speed", "quality"]
    return f"{rid}: " + " ".join(f"{k}={r[k] if k != 'reviewed' else str(r[k])[:9]}" for k in keys if r.get(k))


def resume_text(sd, st, limit=RESUME_MAX):
    """The state in at most `limit` bytes: open rows in full, newest entries of each list, counts for the rest."""
    def build(n_list, n_txt, n_row):
        out = [f"LEAD STATE {st.get('updated')} lead={st.get('lead', '?')} {budget_short(st)}"]
        open_ = [k for k, v in st["rows"].items() if v.get("status") in ("planned", "running", "reported", "changes", "gated")]
        other = [k for k, v in st["rows"].items() if v.get("status") not in STATUSES]
        for rid in open_ + other:
            r = st["rows"][rid]
            m = (r.get("model", "").replace("claude-", "").split("-")[0] + "/" + str(r.get("effort", ""))[:3]) if r.get("model") else ""
            bits = [rid, str(r.get("status", "?"))[:24], f"{r.get('branch', '')}@{r.get('base', '')[:8]}", r.get("session", "")[:14], m,
                    f"eta {r['eta']}" if r.get("eta") else "", f"next: {r['next']}" if r.get("next") else ""]
            out.append(" ".join(x for x in bits if x)[:n_row])
        for status in ("parked", "merged", "dropped"):
            ids = [k for k, v in st["rows"].items() if v.get("status") == status]
            if ids:
                out.append(f"{status} {len(ids)}: " + " ".join(ids[-n_list * 2:]) + (" ..." if len(ids) > n_list * 2 else ""))
        for a in st.get("ask") or []:
            out.append("USER FIRST: " + (a.get("text", "") if isinstance(a, dict) else str(a))[:160])
        for key, label in (("pending", "pending starts"), ("decide", "decisions"), ("backlog", "backlog"),
                           ("ruled", "rulings"), ("notes", "notes")):
            vals = [x["id"] if isinstance(x, dict) else x for x in st.get(key) or []]
            if vals:
                k_ = n_list if key != "pending" else len(vals)
                out.append(f"{label} {len(vals)}, newest: " + " | ".join(v[:n_txt] for v in vals[-k_:]))
        if st.get("locks"):
            out.append("locks: " + " ".join(f"{k}={v.get('owner')}" for k, v in st["locks"].items()))
        out.append("wake prompt: `lead.py wake`; every row: `lead.py show`")
        return "\n".join(out)
    text = ""
    for n_list, n_txt, n_row in ((3, 90, 140), (2, 80, 120), (1, 70, 110), (1, 50, 100), (1, 40, 90), (0, 0, 80)):
        text = build(n_list, n_txt, n_row)
        if len(text.encode()) <= limit:
            break
    return text


def budget_short(st):
    if st.get("budget_usd"):
        return f"budget ${st['budget_usd']}/day (tokens, `lead.py budget`)"
    return f"start points {st.get('spent', 0)}/{st.get('budget', '?')}"


def wake_prompt(sd):
    me = os.path.abspath(__file__)
    skill = os.path.join(os.path.dirname(os.path.dirname(me)), "SKILL.md")
    box = os.path.join(os.path.dirname(me), "box.sh")
    idle = os.path.join(os.path.dirname(me), "idle.py")
    return (f"lead wake: run `python3 {idle}; LEAD_DIR={shlex.quote(os.path.abspath(sd))} {shlex.quote(box)}; python3 {me} tick --dir {os.path.abspath(sd)}` first; "
            f"give every `! IDLE` worker a real piece and every `! EMPTY` machine a job, answer the box's new lines in one go and act only on the tick's flagged lines. "
            f"The lead rules are in context; only if they are not (after a compaction) read {skill} once; "
            f"if that path is gone (plugin updated), run /lead:lead once and take the new prompt from `lead.py wake`. "
            f"Then schedule the next wake with this same prompt.")


# ---------- checks on add / set ----------

def check_row(sd, st, rid, row, vals):
    """None when the change may go in, else the refusal. Logs forced gates and pick overrides."""
    status = vals.get("status")
    if status is not None and status not in STATUSES:
        return f"unknown status {status!r}: one of {' '.join(STATUSES)}; free text goes in next="
    new = {**row, **vals}
    if status == "running" and row.get("status") != "running" and not new.get("watch"):
        return ("a running row needs watch= (log:PATH;proc:FULL-CMDLINE-PATTERN;cmd:COMMAND) or watch=none: "
                "without it the tick cannot tell a live job from a stopped worker")
    if status == "running" and row.get("status") != "running" and not any(str(new.get(c[0], "")) in ("1", "true") for c in CRITICS):
        a, _, b = str(new.get("then", "")).partition("|")
        if not (re.match(r"none:\s*\S", a) or (a.strip() and re.match(r"\s*free:\s*\S", b))):
            return ("a running row needs its next two pieces, then=\"<piece> | free: <piece that needs no machine>\", or "
                    "then=\"none: <why>\": a worker whose next piece is not written waits for the lead")
    if "on" in vals:
        who, _, by = vals["on"].partition("@")
        if who.strip() and parse_eta(future_hhmm(by)):
            vals["on"] = f"{who.strip()}@{future_hhmm(by)}"
        elif not (re.match(r"none:\s*\S", vals["on"]) or (vals["on"] == "live" and status in (None, "merged") and new.get("status") == "merged")):
            return "on= is OWNER@HH:MM, \"none: <why>\", or live (a merged row whose result is the default now)"
    if status in ("gated", "merged") and new.get("branch") and status != row.get("status"):
        if vals.get("force"):
            event(sd, f"force {rid} status={status} without the review gate: {vals['force']}")
        else:
            repo = st.get("repo") or "."
            sh(["git", "fetch", "-q", "origin", new["branch"]], cwd=repo, timeout=60)
            tip = tip_of(repo, new["branch"])
            rev = full_sha(repo, new["reviewed"]) if new.get("reviewed") else None
            low = str(new.get("lane", ""))
            if low and rev != tip:
                if not re.match(r"low:\s*\S", low):
                    return "lane= is \"low: <docs | tests | off by SWITCH | isolated: why>\""
                base = full_sha(repo, new["base"]) if new.get("base") else None
                if not tip or not base:
                    return "the low-risk lane needs base= and a branch that is there"
                rc, names = sh(["git", "diff", "--name-only", f"{base}...{tip}"], cwd=repo)
                risky = [f for f in names.splitlines() if weight(f, risk_globs(st)) == 2]
                kind = low[4:].split()[0].rstrip(":,")
                risky += [f for f in names.splitlines() if f not in risky and (kind == "docs" and weight(f, []) or kind == "tests" and "test" not in f.lower())]
                if rc or not names or risky:
                    return f"not the low-risk lane ({', '.join(risky[:3]) or 'no diff to read'}): `lead.py review {rid}` first"
                rev = tip
                event(sd, f"lane {rid} {tip[:9]} in before its reading: {low}")
            if not rev:
                return f"{status} needs a review first: `lead.py review {rid}` (records the tip you read), or force=REASON"
            if tip and tip != rev:
                return (f"the branch tip {tip[:9]} is not the reviewed {rev[:9]}: `lead.py review {rid}` again, "
                        "or force=REASON")
            if not tip and new.get("merge") and sh(["git", "merge-base", "--is-ancestor", rev, new["merge"]], cwd=repo)[0]:
                return f"merge {new['merge']} does not contain the reviewed {rev[:9]}; or force=REASON"
            if not new.get("gate"):
                return f"{status} needs gate=\"<check and its result>\" (command + exit code, CI run, gated row), or force=REASON"
            if not new.get("on"):
                return (f"{status} needs on=\"OWNER@HH:MM\" (who makes it the default, by when)"
                        + (", on=live" if status == "merged" else "") + " or on=\"none: <why>\": a cure that lies ready but off helps nobody")
    cls = new.get("class")
    if cls and ("model" in vals or "effort" in vals):
        want_m, want_e = pick_model(cls, int(new.get("rounds", 0) or 0))
        got_m, got_e = new.get("model"), new.get("effort")
        alias = lambda x: str(x or "").replace("claude-", "").split("-")[0]
        if (got_m and alias(got_m) != alias(want_m)) or (got_e and got_e != want_e):
            event(sd, f"pick-override {rid} class={cls} rounds={new.get('rounds', 0)} pick={want_m}/{want_e} "
                      f"used={got_m}/{got_e} why={vals.get('why', '-')}")
    return None


# ---------- main ----------

def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return 0
    args = list(argv)
    sd = state_dir(args)
    cmd, rest = args[0], args[1:]
    st = load(sd)
    if cmd == "init":
        if st:
            print(f"resuming {sd}\n" + resume_print(sd, st)); return 0
        repo = rest[rest.index("--repo") + 1] if "--repo" in rest else (main_checkout() or os.getcwd())
        sd = os.path.join(repo, ".lead") if "--dir" not in argv else sd
        os.makedirs(sd, exist_ok=True)
        st = {"repo": os.path.abspath(repo), "rows": {}, "pending": [], "locks": {}, "decide": [], "backlog": [],
              "ruled": [], "notes": [], "spent": 0}
        for flag, key in (("--lead", "lead"), ("--budget", "budget"), ("--budget-usd", "budget_usd"), ("--cap", "cap"),
                          ("--risk", "risk"), ("--lead-session", "lead_session")):
            if flag in rest:
                st[key] = rest[rest.index(flag) + 1]
        if not st.get("lead_session") and lead_session(st):
            st["lead_session"] = lead_session(st)
        excl = os.path.join(repo, ".git", "info", "exclude")
        if os.path.isdir(os.path.dirname(excl)):
            txt = open(excl).read() if os.path.exists(excl) else ""
            if ".lead/" not in txt:
                with open(excl, "a") as f:
                    f.write("\n.lead/\n")
        save(sd, st); event(sd, "init")
        print(f"state {sd}/state.json (git-excluded)\n{skills_line(profile_repo(st))}wake prompt: {wake_prompt(sd)}"); return 0
    if cmd == "tick":
        return tick(sd, st, rest)
    if cmd == "pick":
        cls = rest[0] if rest else "code"
        rounds = int(rest[1]) if len(rest) > 1 else 0
        if st and cls in st["rows"]:
            rounds = int(rest[1]) if len(rest) > 1 else int(st["rows"][cls].get("rounds", 0) or 0)
            cls = st["rows"][cls].get("class", "code")
        m, e = pick_model(cls, rounds)
        print(f"{m} {e}"); return 0
    if cmd == "wake":
        print(wake_prompt(sd)); return 0
    if cmd == "skills":
        if rest and not os.path.isdir(rest[0]):
            print(f"no folder {rest[0]}"); return 2
        text, rc = skills_text(os.path.abspath(rest[0]) if rest else profile_repo(st))
        print(text); return rc
    if not st:
        print(f"no state in {sd}: run `lead.py init` first"); return 2
    if cmd in ("add", "set"):
        rid, vals = rest[0], kv(rest[1:])
        row = st["rows"].setdefault(rid, {"status": "planned"}) if cmd == "add" else st["rows"].get(rid)
        if row is None:
            print(f"no row {rid}"); return 2
        if cmd == "add" and "model" not in vals and "class" in vals:
            vals["model"], vals["effort"] = pick_model(vals["class"], int(vals.get("rounds", 0) or 0))
        if vals.get("eta"):
            vals["eta"] = future_hhmm(vals["eta"])   # "eta=02:30" said at 14:19 is tomorrow's, like loop / lock until=
        why = check_row(sd, st, rid, row, vals)
        if why:
            if cmd == "add" and row == {"status": "planned"}:
                st["rows"].pop(rid, None)
            print(f"refused: {why}"); return 2
        if vals.get("status") == "running" and row.get("status") != "running":
            row["since"] = now()
            st["spent"] = st.get("spent", 0) + {"S": 1, "M": 2, "L": 4}.get(row.get("size", vals.get("size", "M")), 2)
        row.update(vals); save(sd, st); event(sd, f"{cmd} {rid} {vals}")
        print(row_line(rid, row)); return 0
    if cmd == "queue":
        rid = rest[0]
        st["pending"] = [x for x in st["pending"] if x["id"] != rid] + [{"id": rid, "why": " ".join(rest[1:]) or "refused", "at": hhmm()}]
        save(sd, st); event(sd, f"queue {rid}")
        print(f"queued {rid}; pending: {' '.join(x['id'] for x in st['pending'])}"); return 0
    if cmd == "started":
        rid, vals = rest[0], kv(rest[1:])
        st["pending"] = [x for x in st["pending"] if x["id"] != rid]
        row = st["rows"].setdefault(rid, {})
        why = check_row(sd, st, rid, row, {**vals, "status": "running"})
        if why:
            print(f"refused: {why}"); return 2
        if row.get("status") != "running":
            row["since"] = now()
            st["spent"] = st.get("spent", 0) + {"S": 1, "M": 2, "L": 4}.get(row.get("size", "M"), 2)
        row.update(vals); row["status"] = "running"; save(sd, st); event(sd, f"started {rid} {vals}")
        print(row_line(rid, row)); return 0
    if cmd == "tracked":
        row = st["rows"].get(rest[0]) if rest else None
        if row is None:
            print(f"no row {rest[0] if rest else ''}"); return 2
        row["tracked_at"] = now()
        if rest[1:2] == ["closed"]:
            if row.get("status") not in ("merged", "dropped"):
                print(f"refused: {rest[0]} is {row.get('status')}; a tracker task is closed after its row (merged / dropped)"); return 2
            row["tracker_closed"] = True
        save(sd, st); event(sd, f"tracked {rest[0]} {' '.join(rest[1:])}")
        print(f"tracked {rest[0]} at {hhmm()}" + (f" ({row['tracker']})" if row.get("tracker") else " (no tracker= on the row)")); return 0
    if cmd == "lock":
        name, vals = rest[0], kv(rest[1:])
        if vals.get("until"):
            vals["until"] = future_hhmm(vals["until"])
        vals["since"] = hhmm(); st["locks"][name] = vals; save(sd, st); event(sd, f"lock {name} {vals}")
        print(f"lock {name}: {vals}"); return 0
    if cmd == "unlock":
        st["locks"].pop(rest[0], None); save(sd, st); event(sd, f"unlock {rest[0]}"); print(f"unlocked {rest[0]}"); return 0
    if cmd == "ask":
        if not rest:
            print("ask TEXT: who waits, on what, the exact words for the user and where to type them"); return 2
        st.setdefault("ask", []).append({"text": " ".join(rest), "at": now()}); save(sd, st)
        event(sd, f"ask {' '.join(rest)}"); print(f"ask: {len(st['ask'])} waiting on the user"); return 0
    if cmd in ("note", "decide", "backlog", "ruled"):
        key = "notes" if cmd == "note" else cmd
        st.setdefault(key, []).append(" ".join(rest)); save(sd, st); event(sd, f"{cmd} {' '.join(rest)}")
        print(f"{cmd}: {len(st[key])} entries"); return 0
    if cmd == "loop":
        if rest and rest[0] == "off":
            st.pop("loop", None); save(sd, st); event(sd, "loop off"); print("loop off"); return 0
        iskv = lambda a: re.match(r"^(until|measure)=", a)   # a goal may itself carry '=' ("<= 4 h")
        vals = kv([a for a in rest if iskv(a)])
        goal = " ".join(a for a in rest if not iskv(a))
        if not goal or not vals.get("until"):
            print("loop GOAL until=HH:MM [measure=TEXT]: the lead sets the end itself"); return 2
        vals["until"] = future_hhmm(vals["until"])
        st["loop"] = {"goal": goal, "since": hhmm(), **vals}; save(sd, st); event(sd, f"loop {st['loop']}")
        print(f"loop until {vals['until']}: {goal}"); return 0
    if cmd == "whole":
        m = re.fullmatch(r"(\d+)/(\d+)", rest[0]) if rest else None
        if not m or int(m[1]) > int(m[2]) or m[2] == "0":
            print("whole N/M [\"<case>\"]: cases that pass the whole way without a hand, of those counted"); return 2
        st["whole"] = {"n": int(m[1]), "m": int(m[2]), "case": " ".join(rest[1:]), "at": now()}; save(sd, st); event(sd, f"whole {' '.join(rest)}")
        print(f"whole way without a hand: {m[1]} of {m[2]}"); return 0
    if cmd == "disk":
        d = st.get("disk") or {}
        vols = [x for x in rest if not x.startswith("floor=")]
        bad = [x for x in vols if not re.match(r"[^:]+:.+", x)]
        if bad:
            print(f"refused: {bad[0]}: a volume is HOST:PATH (local:/, mini:/, pc:C:)"); return 2
        for x in rest:
            if x.startswith("floor="):
                d["floor"] = float(x[6:])
        if vols:
            d["volumes"] = vols
        if rest:
            st["disk"] = d; save(sd, st); event(sd, f"disk {d}")
        floor, low = disk_floor(st), 0
        for v, free in disk_free(st, st.get("repo") or "."):
            low += free is not None and free < floor
            print(f"{v}: " + ("not reachable" if free is None else f"{free:.1f} GB free"
                              + (f" - {floor - free:.1f} GB under the floor" if free < floor else "")))
        print(f"floor {floor:.0f} GB"); return 1 if low else 0
    if cmd == "tracker":
        if len(rest) != 1:
            print(f"tracker project: {st.get('tracker_project', 'none')}"); return 0 if not rest else 2
        if rest[0] == "none":
            st.pop("tracker_project", None)
        else:
            if not st.get("tracker_project"):      # rows closed before the tracker was kept are not chased
                for v in st["rows"].values():
                    if v.get("status") in ("merged", "dropped"):
                        v["tracker_closed"] = True
            st["tracker_project"] = rest[0]
        save(sd, st); event(sd, f"tracker {rest[0]}"); print(f"tracker project: {st.get('tracker_project', 'none')}"); return 0
    if cmd == "usage":
        if not rest or not re.fullmatch(r"\d+(\.\d+)?%?", rest[0]):
            print("usage PCT: the weekly plan usage just read"); return 2
        st["usage"] = {"pct": float(rest[0].rstrip("%")), "at": now()}; save(sd, st); event(sd, f"usage {rest[0]}")
        print(f"weekly plan usage {st['usage']['pct']:.0f} %"); return 0
    if cmd == "machines":
        names = [x for x in rest if not x.startswith("idle=")]
        bad = [x for x in names if not re.fullmatch(r"[\w.@-]+(:win)?", x)]
        pct = [x[5:] for x in rest if x.startswith("idle=")]
        if bad or any(not re.fullmatch(r"\d+(\.\d+)?", x) for x in pct):
            print("refused: machines [idle=PCT] HOST[:win] ... | off"); return 2
        if names == ["off"]:
            st.pop("machines", None); save(sd, st); event(sd, "machines off"); print("machines off"); return 0
        if rest:
            d = st.get("machines") or {}
            if names:
                d["names"] = names
            if pct:
                d["idle"] = float(pct[0])
            st["machines"] = d; save(sd, st); event(sd, f"machines {d}")
        for m, busy, cores in machines_busy(st):
            print(f"{m}: " + ("not reachable" if busy is None else f"{busy} % busy of {cores} cores"))
        return 0
    if cmd == "budget":
        if rest and rest[0] == "ack":
            if st.get("budget_usd"):
                sp, _ = spend_today(sd, st)
                pct = int(round(100 * sum(x["usd"] for x in sp.values()) / float(st["budget_usd"])))
            else:
                b, s_ = st.get("budget"), st.get("spent", 0)
                pct = int(100 * float(s_) / float(b)) if b else 0
            st["budget_ack"] = {"pct": pct, "day": time.strftime("%Y-%m-%d"), "unit": "usd" if st.get("budget_usd") else "points"}
            save(sd, st); event(sd, f"budget ack {pct}%")
            print(f"budget acknowledged at {pct}%: BUDGET flags again from {pct + 50}%"); return 0
        vals = kv(rest)
        if "usd" in vals:
            st["budget_usd"] = float(vals["usd"]); save(sd, st); event(sd, f"budget usd={vals['usd']}/day")
        if "points" in vals:
            st["budget"] = vals["points"]; save(sd, st); event(sd, f"budget points={vals['points']}")
        sp, unpriced = spend_today(sd, st)
        rid_of = {str(v.get("session")): k for k, v in st["rows"].items()}
        lead_sid = lead_session(st)
        tot = {"usd": 0.0, "out": 0, "in": 0, "cr": 0, "cw": 0}
        print(f"spend {time.strftime('%Y-%m-%d')} (API-list USD, transcripts; {budget_short(st)})")
        for sid, x in sorted(sp.items(), key=lambda kv_: -kv_[1]["usd"]):
            name = rid_of.get(sid, "lead" if sid == lead_sid else sid[:14])
            print(f"  {name:12} ${x['usd']:9,.2f}  out {x['out']:>11,}  in+cache {x['in'] + x['cr'] + x['cw']:>14,}  msgs {x['n']}")
            for k in tot:
                tot[k] += x[k]
        print(f"  {'total':12} ${tot['usd']:9,.2f}  out {tot['out']:>11,}  in+cache {tot['in'] + tot['cr'] + tot['cw']:>14,}"
              + (f"  [unpriced, priced as opus: {', '.join(unpriced)}]" if unpriced else ""))
        return 0
    if cmd == "lead":
        sid = rest[0] if rest else lead_session({})
        if not sid:
            print("no session id given and CLAUDE_CODE_SESSION_ID matches no desktop session"); return 2
        st["lead_session"] = sid; save(sd, st); event(sd, f"lead session {sid}"); print(f"lead session {sid}"); return 0
    if cmd == "review":
        rid = rest[0] if rest else ""
        row = st["rows"].get(rid)
        if row is None or not row.get("branch"):
            print(f"no row {rid} with a branch"); return 2
        repo = st.get("repo") or "."
        sh(["git", "fetch", "-q", "origin", row["branch"]], cwd=repo, timeout=60)
        tip = tip_of(repo, row["branch"])
        if not tip:
            print(f"branch {row['branch']} not found"); return 2
        since = row.get("reviewed") or row.get("base")
        print(f"review {rid} {row['branch']} {tip[:9]}" + (f" since {'review' if row.get('reviewed') else 'base'} {since[:9]}" if since else ""))
        if since:
            _, log = sh(["git", "log", "--oneline", f"{since}..{tip}"], cwd=repo)
            _, stat = sh(["git", "diff", "--stat", f"{since}...{tip}"], cwd=repo)
            print("\n".join(log.splitlines()[:15]) + ("\n..." if len(log.splitlines()) > 15 else ""))
            print("\n".join(stat.splitlines()[-25:]))
            w, docs, top = unread(repo, since, tip, risk_globs(st))
            print(f"weighted lines {w} (docs {docs}); read the risky hunks: git diff {since[:9]}...{tip[:9]} -- <path>")
        vals = kv(rest[1:])
        row.update(vals); row["reviewed"] = tip; row["reviewed_at"] = hhmm()
        save(sd, st); event(sd, f"review {rid} {tip[:9]} {vals}")
        print(f"recorded reviewed={tip[:9]}; gate and merge with `lead.py set {rid} status=gated gate=\"...\"`"); return 0
    if cmd == "done":
        key, n = rest[0], int(rest[1]) - 1
        item = st[key].pop(n); save(sd, st); event(sd, f"done {key} {item}")
        print(f"removed: {(item.get('text', '') if isinstance(item, dict) else item)[:80]}"); return 0
    if cmd == "show":
        for rid, r in st["rows"].items():
            print(row_line(rid, r))
        return 0
    if cmd == "resume":
        print(resume_print(sd, st)); return 0
    if cmd == "handoff":
        out = rest[rest.index("--out") + 1] if "--out" in rest else None
        _, head = sh(["git", "log", "-1", "--format=%h %s", "origin/HEAD"], cwd=st["repo"])
        text = (f"# Lead handoff {time.strftime('%Y-%m-%d %H:%M')}\n\nDefault branch: {head}\n\n```text\n"
                + resume_text(sd, st) + "\n```\n\nRestart: load the skill `lead`, run `lead.py init --dir "
                + os.path.abspath(sd) + "` (it resumes), then `lead.py tick`.\n")
        if out:
            with open(out, "w") as f:
                f.write(text)
            print(f"wrote {out} ({len(text)} B)")
        else:
            print(text)
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
