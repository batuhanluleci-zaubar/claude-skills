#!/usr/bin/env python3
"""The lead's state and its one-call checkpoint. Stdlib only.

State: <main checkout>/.lead/state.json (git-excluded), written only by this script; events.log is append-only and
never read back by the lead. Commands (all print compact text):

  init [--repo PATH] [--lead NAME] [--budget N]     create .lead/ (resume if it exists)
  add ID k=v ...      a task row. keys: task branch base wt (path or host:path) session model effort class machine
                      status eta (HH:MM or ISO) paths (a,b) watch (log:PATH;proc:PATTERN;cmd:COMMAND) wave size next
                      tracker (the task's id in the tracker, e.g. an Asana gid: references/tracker.md)
  set ID k=v ...      update a row (status: planned running reported changes gated merged dropped parked)
  pick ID|CLASS [rounds]  model and effort for a class (read docs code multi design), one class up per failed round
  queue ID [why]      a start that was refused (notification turn): flushed at the next turn that may start
  started ID session=local_...   take ID off the queue, status running
  tracked ID          a comment was written on ID's tracker task now (the tick's TRACKER flag counts from it)
  lock NAME owner=ID [until=HH:MM] | unlock NAME
  note|decide|backlog|ruled TEXT   learning / user decision waiting / backlog arm / parked finding with ruling
  done KIND N         remove entry N (1-based) from decide|backlog
  loop GOAL until=HH:MM [measure=TEXT] | loop off   a run until the goal: the lead sets its end itself; the tick
                      shows it, flags LOOP END past the time and CRITIC when no standing critic runs (row critic=1)
  budget ack          the user asked past the budget: silence BUDGET until spend grows another 50 points
  tick [--all] [SPEC ...]   one line per active worker, flags first; exit 1 when something is flagged
                      SPEC = branch[@base][=worktree] checks branches without a state file (old checkpoint.sh style)
  show | resume | handoff [--out FILE] | wake
"""
import glob
import json
import os
import re
import shlex
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from picks import pick as pick_model  # noqa: E402

ACTIVE = {"running", "reported", "changes"}
SILENT_MIN = int(os.environ.get("SILENT_MIN", "45"))
DIRTY_MIN = int(os.environ.get("DIRTY_MIN", "60"))
BIG_LINES = int(os.environ.get("BIG_LINES", "100"))
TRACKER_MIN = int(os.environ.get("TRACKER_MIN", "120"))   # a running task's tracker comment may be this old (references/tracker.md)
SESS_ROOT = os.environ.get("LEAD_SESSIONS_DIR",
                           os.path.expanduser("~/Library/Application Support/Claude/claude-code-sessions"))
PROJ_ROOT = os.environ.get("LEAD_PROJECTS_DIR", os.path.expanduser("~/.claude/projects"))
QUESTION_RE = re.compile(r"(\?\s*$|\b(shall i|should i|want me to|do you want|which (one|option|variant)|"
                         r"let me know|your call|go ahead\?|okay to|ok to proceed|ister misin|onay\w*|bekliyorum|karar senin)\b)", re.I)
STATUS_RE = re.compile(r"^\s*\**(DONE_WITH_CONCERNS|DONE|NEEDS_CONTEXT|BLOCKED|QUESTION FOR THE LEAD)\b.*", re.M)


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

def probe_script(items):
    """items: list of (key, kind, arg). Prints KEY<TAB>value lines."""
    parts = ['n=$(sysctl -n hw.ncpu 2>/dev/null || nproc 2>/dev/null); '
             'l=$(uptime | sed "s/.*load averages*: //" | tr -s ", " " " | cut -d" " -f1); '
             'g=$(command -v nvidia-smi >/dev/null && nvidia-smi --query-gpu=utilization.gpu,memory.used '
             '--format=csv,noheader,nounits 2>/dev/null | head -1 | tr -d " "); '
             'echo "MACHINE\tcores $n load $l${g:+ gpu% ,MiB $g}"']
    for key, kind, arg in items:
        q = shlex.quote(arg)
        if kind == "wt":
            parts.append(f'if [ -d {q} ]; then s=$(git -C {q} status --porcelain 2>/dev/null); c=$(printf "%s" "$s" | grep -c .); '
                         f'm=$(cd {q} && printf "%s\\n" "$s" | sed "s/^...//" | while read -r f; do [ -e "$f" ] && '
                         f'(stat -f %m "$f" 2>/dev/null || stat -c %Y "$f"); done | sort -n | tail -1); '
                         f'd=$(df -k {q} | tail -1 | awk "{{print int(\\$4/1048576)}}"); '
                         f'echo "{key}\twt $c ${{m:-0}} $d"; else echo "{key}\twt missing"; fi')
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
    for line in text.splitlines():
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
        for w in r.get("watch", []):
            kind, _, arg = w.partition(":")
            if kind in ("log", "proc"):
                items.append((f"{rid}.{kind}", kind, os.path.expanduser(arg) if host == "local" else arg))
            elif kind == "cmd":
                cmds.append((f"{rid}.cmd", arg))
    probes = {h: run_probe(h, i, c) for h, (i, c) in hosts.items() if i or c or h == "local"}
    lines, quiet, flagged, cur = [], [], 0, {}
    file_owner = {}
    for rid, r in rows.items():
        g = git_facts(repo, r.get("branch", rid), r.get("base"), r.get("paths")) if r.get("branch") else {"missing": True}
        p = probes.get(r["_host"], {})
        flags, parts = [], []
        sess = session_info(r["session"]) if r.get("session") else None
        live = None
        if "missing" in g:
            parts.append("branch not pushed")
        else:
            c = f"{g.get('commits', '?')}c" if "commits" in g else ""
            parts.append(f"{c} last {g['age']}m" + (f" +{g['add']}/-{g['del']} top {g['top']}" if "add" in g else ""))
            for fpath in g.get("files", []):
                file_owner.setdefault(fpath, []).append(rid)
            grown = g.get("add", 0) + g.get("del", 0) - prev.get(rid, {}).get("lines", 0)
            cur[rid] = {"lines": g.get("add", 0) + g.get("del", 0), "age": g["age"]}
            if prev.get(rid) and grown > BIG_LINES:
                flags.append(f"BIG +{grown} lines: read the hunks of {g.get('top')}")
            if g.get("outside"):
                flags.append(f"DRIFT {len(g['outside'])} files outside brief: {g['outside'][0]}")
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
                        flags.append("DIRTY >1h: 'commit and push'")
        lg = p.get(f"{rid}.log")
        if lg and lg.startswith("log ") and "missing" not in lg[:12]:
            _, mt, *t = lg.split(" ", 2) + [""]
            la = int((now() - int(mt)) / 60) if mt.isdigit() else -1
            parts.append(f"log {la}m \"{compact(' '.join(t), 70)}\"")
        elif lg:
            parts.append("log missing")
        pr = p.get(f"{rid}.proc")
        if pr:
            live = int(pr.split()[1]) > 0
            parts.append("job alive" if live else "job NOT running")
        if p.get(f"{rid}.cmd"):
            parts.append(compact(p[f"{rid}.cmd"], 80))
        if sess:
            parts.append(f"sess {sess['state']} {sess['quiet']}m")
            if r.get("model") and sess.get("model") and r["model"] not in (sess["model"], sess["model"].replace("claude-", "").split("-")[0]):
                flags.append(f"MODEL ledger {r['model']} vs session {sess['model']}")
            text = sess.get("text") or ""
            if sess["state"] == "idle" and text:
                st_line = STATUS_RE.search(text)
                tail = text[-300:]
                if st_line and not st_line.group(1).startswith("QUESTION"):
                    flags.append(f"REPORT {compact(st_line.group(0), 90)}")
                elif st_line or QUESTION_RE.search(tail):
                    flags.append(f"QUESTION \"{compact(tail, 120)}\": answer now")
                elif r.get("status") == "running" and live is not True:
                    flags.append(f"IDLE \"{compact(tail, 80)}\": status now")
            elif sess["state"] == "idle" and r.get("status") == "running" and live is not True:
                flags.append("IDLE (no last message): status now")
        if "missing" not in g and g.get("age", 0) > SILENT_MIN and r.get("status") == "running":
            if live is True or (sess and sess["state"] == "working"):
                parts.append("(no commit, but alive)")
            else:
                flags.append(f"SILENT {g['age']}m: 'one-line status now'")
        if pr and not live and r.get("status") == "running":
            flags.append("JOB DEAD: ask or re-plan")
        eta = parse_eta(r.get("eta"))
        if eta and now() > eta and r.get("status") == "running":
            flags.append(f"ETA {r.get('eta')} passed: status + new ETA")
        last_c = r.get("tracked_at") or r.get("since")
        if r.get("tracker") and r.get("status") == "running" and last_c and now() - float(last_c) > TRACKER_MIN * 60:
            flags.append(f"TRACKER {int((now() - float(last_c)) // 60)}m without a comment on {r['tracker']}: comment now, then `lead.py tracked {rid}`")
        name = rid + (f" {r['task'][:24]}" if r.get("task") else "")
        mdl = (r.get("model", "").replace("claude-", "").split("-")[0] + "/" + r.get("effort", "")[:3]) if r.get("model") else ""
        head = f"{name} [{r.get('status', '?')}{' ' + mdl if mdl else ''}{' @' + r['_host'] if r['_host'] != 'local' else ''}]"
        changed = prev.get(rid, {}).get("age") != cur.get(rid, {}).get("age")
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
            flagged += 1
            break
    if quiet:
        lines.append("  unchanged, no flags: " + " ".join(quiet))
    for h, pv in probes.items():
        lines.append(f"  machine {h}: {pv.get('MACHINE', '?')}")
    if st:
        if st.get("pending"):
            lines.append("! PENDING STARTS " + ", ".join(f"{x['id']}({x.get('why', '')})" for x in st["pending"])
                         + ": start them now if this turn may start sessions (a user turn), else leave queued")
            flagged += 1
        unarchived, gone = [], []
        for k, v in st["rows"].items():
            sid = str(v.get("session", ""))
            if v.get("status") not in ("merged", "dropped") or v.get("archived") or not sid.startswith("local_"):
                continue
            si = session_info(sid) if session_index() else {"state": "?"}
            if si is None or si.get("state") == "archived":
                v["archived"] = 1; gone.append(k)       # session gone or archived already: nothing to do
            else:
                unarchived.append(k)
        if gone:
            save(sd, st); event(sd, "archived (session gone or archived): " + " ".join(gone))
        if unarchived:
            lines.append("! ARCHIVE " + ", ".join(f"{k}({st['rows'][k]['session']})" for k in unarchived)
                         + ": work done - archive_session now, remove its worktree, then `lead.py set <id> archived=1`")
            flagged += 1
        for name, lk in (st.get("locks") or {}).items():
            u = parse_eta(lk.get("until"))
            over = " OVERDUE: hand on or extend" if u and now() > u else ""
            lines.append(f"{'!' if over else ' '} lock {name}: {lk.get('owner')} since {lk.get('since')} until {lk.get('until', '?')}{over}")
        b, s = st.get("budget"), st.get("spent", 0)
        if b:
            pct = int(100 * float(s) / float(b))
            ack = st.get("budget_ack")
            if pct >= 80 and (ack is None or pct >= int(ack) + 50):
                lines.append(f"! BUDGET {pct}% ({s}/{b}): cut optional tracks" + ("; start nothing new unless the user asks"
                             " (then `lead.py budget ack`), autonomous: `lead.py decide`" if pct >= 100 else ""))
            elif pct >= 80:
                lines.append(f"  budget {pct}% ({s}/{b}), acknowledged at {ack}%")
        running = sum(1 for v in st["rows"].values() if v.get("status") == "running")
        cap = st.get("cap")
        if cap and running < int(cap) and st.get("backlog"):
            lines.append(f"! CAPACITY {running}/{cap} running, backlog {len(st['backlog'])}: start '{st['backlog'][0][:60]}'")
            flagged += 1
        lp = st.get("loop")
        if lp:
            u = parse_eta(lp.get("until"))
            if u and now() > u:
                lines.append(f"! LOOP END {lp.get('until')} reached ({lp.get('goal', '')[:60]}): report the goal's measure, "
                             "then `lead.py loop off` or set a new end")
                flagged += 1
            else:
                lines.append(f"  loop until {lp.get('until', '?')}: {lp.get('goal', '')[:70]}"
                             + (f" | measure: {lp['measure'][:50]}" if lp.get("measure") else ""))
            crit = [k for k, v in st["rows"].items() if v.get("status") == "running"
                    and (str(v.get("critic", "")) in ("1", "true") or v.get("class") == "critic")]
            if not crit:
                lines.append("! CRITIC none: a run until the goal keeps a standing critic (checkpoint.md) - start one, "
                             "`lead.py add <id> ... critic=1`")
                flagged += 1
            for k in crit:
                si = session_info(st["rows"][k].get("session", "")) if session_index() else None
                if si and si.get("quiet", 0) > TRACKER_MIN:
                    lines.append(f"! CRITIC {k} quiet {si['quiet']}m: send it the newest result for a round")
                    flagged += 1
        if st.get("decide"):
            lines.append(f"  waiting on the user: {len(st['decide'])}")
        with open(snap, "w") as f:
            json.dump(cur, f)
    print(f"tick {hhmm()} {len(rows)} active, {flagged} flagged")
    print("\n".join(lines))
    if not flagged:
        print("nothing to act on: end the turn")
    return 1 if flagged else 0


# ---------- views ----------

def row_line(rid, r):
    keys = ["task", "status", "branch", "base", "session", "model", "effort", "machine", "eta", "next", "tracker", "archived", "critic"]
    return f"{rid}: " + " ".join(f"{k}={r[k]}" for k in keys if r.get(k))


def resume_text(sd, st):
    out = [f"LEAD STATE {st.get('updated')} repo={st.get('repo')} lead={st.get('lead', '?')} budget={st.get('spent', 0)}/{st.get('budget', '?')}"]
    done = [k for k, v in st["rows"].items() if v.get("status") in ("merged", "dropped")]
    for rid, r in st["rows"].items():
        if rid not in done:
            m = (r.get("model", "").replace("claude-", "").split("-")[0] + "/" + r.get("effort", "")[:3]) if r.get("model") else ""
            bits = [rid, r.get("status", "?"), f"{r.get('branch', '')}@{r.get('base', '')[:8]}", r.get("session", ""), m,
                    r.get("wt", "") if ":" in r.get("wt", "") else "", f"eta {r['eta']}" if r.get("eta") else "",
                    f"next: {r['next'][:60]}" if r.get("next") else "", (r.get("task") or "")[:28]]
            out.append(" ".join(x for x in bits if x))
    if done:
        out.append("closed: " + " ".join(f"{k}({st['rows'][k]['status']})" for k in done))
    for key, label in (("pending", "pending starts"), ("decide", "user decisions"), ("backlog", "backlog"),
                       ("ruled", "parked with ruling")):
        if st.get(key):
            vals = [x["id"] if isinstance(x, dict) else x for x in st[key]]
            out.append(f"{label}: " + " | ".join(v[:90] for v in vals))
    if st.get("locks"):
        out.append("locks: " + " ".join(f"{k}={v.get('owner')}" for k, v in st["locks"].items()))
    if st.get("notes"):
        out.append("notes: " + " | ".join(n[:90] for n in st["notes"][-3:]))
    out.append(f"wake prompt: {wake_prompt(sd)}")
    return "\n".join(out)


def wake_prompt(sd):
    me = os.path.abspath(__file__)
    skill = os.path.join(os.path.dirname(os.path.dirname(me)), "SKILL.md")
    return (f"lead wake: run `python3 {me} tick --dir {os.path.abspath(sd)}` first and act only on its flagged lines. "
            f"The lead rules are in context; only if they are not (after a compaction) read {skill} once; "
            f"if that path is gone (plugin updated), run /lead:lead once and take the new prompt from `lead.py wake`. "
            f"Then schedule the next wake with this same prompt.")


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
            print(f"resuming {sd}\n" + resume_text(sd, st)); return 0
        repo = rest[rest.index("--repo") + 1] if "--repo" in rest else (main_checkout() or os.getcwd())
        sd = os.path.join(repo, ".lead") if "--dir" not in argv else sd
        os.makedirs(sd, exist_ok=True)
        st = {"repo": os.path.abspath(repo), "rows": {}, "pending": [], "locks": {}, "decide": [], "backlog": [],
              "ruled": [], "notes": [], "spent": 0}
        for flag, key in (("--lead", "lead"), ("--budget", "budget"), ("--cap", "cap")):
            if flag in rest:
                st[key] = rest[rest.index(flag) + 1]
        excl = os.path.join(repo, ".git", "info", "exclude")
        if os.path.isdir(os.path.dirname(excl)):
            txt = open(excl).read() if os.path.exists(excl) else ""
            if ".lead/" not in txt:
                with open(excl, "a") as f:
                    f.write("\n.lead/\n")
        save(sd, st); event(sd, "init")
        print(f"state {sd}/state.json (git-excluded)\nwake prompt: {wake_prompt(sd)}"); return 0
    if cmd == "tick":
        return tick(sd, st, rest)
    if cmd == "pick":
        cls = rest[0] if rest else "code"
        if st and cls in st["rows"]:
            cls = st["rows"][cls].get("class", "code")
        m, e = pick_model(cls, int(rest[1]) if len(rest) > 1 else 0)
        print(f"{m} {e}"); return 0
    if cmd == "wake":
        print(wake_prompt(sd)); return 0
    if not st:
        print(f"no state in {sd}: run `lead.py init` first"); return 2
    if cmd in ("add", "set"):
        rid, vals = rest[0], kv(rest[1:])
        row = st["rows"].setdefault(rid, {"status": "planned"}) if cmd == "add" else st["rows"].get(rid)
        if row is None:
            print(f"no row {rid}"); return 2
        if cmd == "add" and "model" not in vals and "class" in vals:
            vals["model"], vals["effort"] = pick_model(vals["class"])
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
        if row.get("status") != "running":
            row["since"] = now()
            st["spent"] = st.get("spent", 0) + {"S": 1, "M": 2, "L": 4}.get(row.get("size", "M"), 2)
        row.update(vals); row["status"] = "running"; save(sd, st); event(sd, f"started {rid} {vals}")
        print(row_line(rid, row)); return 0
    if cmd == "tracked":
        row = st["rows"].get(rest[0]) if rest else None
        if row is None:
            print(f"no row {rest[0] if rest else ''}"); return 2
        row["tracked_at"] = now(); save(sd, st); event(sd, f"tracked {rest[0]} {' '.join(rest[1:])}")
        print(f"tracked {rest[0]} at {hhmm()}" + (f" ({row['tracker']})" if row.get("tracker") else " (no tracker= on the row)")); return 0
    if cmd == "lock":
        name, vals = rest[0], kv(rest[1:])
        vals["since"] = hhmm(); st["locks"][name] = vals; save(sd, st); event(sd, f"lock {name} {vals}")
        print(f"lock {name}: {vals}"); return 0
    if cmd == "unlock":
        st["locks"].pop(rest[0], None); save(sd, st); event(sd, f"unlock {rest[0]}"); print(f"unlocked {rest[0]}"); return 0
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
        m = re.match(r"^(\d{1,2}):(\d{2})$", vals["until"])
        if m:   # an HH:MM end earlier than now is tomorrow's ("until 01:30" said at 14:00)
            t = time.localtime(); end = time.mktime((t.tm_year, t.tm_mon, t.tm_mday, int(m[1]), int(m[2]), 0, 0, 0, -1))
            if end <= time.time():
                end += 86400
            vals["until"] = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(end))
        st["loop"] = {"goal": goal, "since": hhmm(), **vals}; save(sd, st); event(sd, f"loop {st['loop']}")
        print(f"loop until {vals['until']}: {goal}"); return 0
    if cmd == "budget":
        b, s_ = st.get("budget"), st.get("spent", 0)
        pct = int(100 * float(s_) / float(b)) if b else 0
        st["budget_ack"] = pct; save(sd, st); event(sd, f"budget ack {pct}%")
        print(f"budget acknowledged at {pct}% ({s_}/{b}): BUDGET flags again from {pct + 50}%"); return 0
    if cmd == "done":
        key, n = rest[0], int(rest[1]) - 1
        item = st[key].pop(n); save(sd, st); event(sd, f"done {key} {item}"); print(f"removed: {item[:80]}"); return 0
    if cmd == "show":
        for rid, r in st["rows"].items():
            print(row_line(rid, r))
        return 0
    if cmd == "resume":
        print(resume_text(sd, st)); return 0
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
