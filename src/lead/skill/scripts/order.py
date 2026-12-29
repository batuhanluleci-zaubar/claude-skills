#!/usr/bin/env python3
"""The order card, the one address the user opens, and the proof before a long run (references/order.md). Stdlib only.

  new NAME KIND "<the user's words>" [first=HH:MM] [address=WHERE] [ROLE="ID | note"] ...   the start card, .lead/orders/NAME.md
  say NAME "<later words>"      the user's later words on this order; they are appended, never replace
  check NAME [full]             what is missing: the start card; full: also the head's pass marks and sentences. Exit 1 on a gap
  proof NAME                    the tester's form, .lead/orders/NAME.proof.md
  show NAME [next=HH:MM]        writes the page the user opens (.lead/orders/NAME.html): ready with what works and what does not, or
                                "not ready, next at ..."; exit 1 while it is not ready
  done NAME | off "<why>"       the order is closed | this batch has no result that a user opens
  made OUTPUT SOURCE [COMMIT]   a step records what its output was made from (OUTPUT.source), and by which commit
  smoke RUN                     the small trial before the start, on the run's own computer: first readings, a second start of the same input,
                                the riskiest late step on a clone; writes the record without which preflight refuses
  preflight RUN | token RUN     proves .lead/runs/RUN.run (form: `preflight RUN` without a file writes it) | exit 0 while that proof holds
  fell RUN "<wanted> -> <used>: <why>" | end RUN   the run writes down each fall back at once | its last step: switches, commit, and
                                every fall back since the proof; exit 1 when there is one
The folder is --dir, $LEAD_DIR or .lead of the main checkout.
"""
import datetime as dt
import hashlib
import html
import json
import os
import re
import shlex
import signal
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

COMMON = " place speed closed money test"
ROLES = {"page": "data function look motion words" + COMMON, "film": "data content look motion sound words format" + COMMON,
         "asset": "data shape surface motion format" + COMMON, "pipeline": "data steps refusals quality" + COMMON,
         "service": "data function refusals watch words" + COMMON, "document": "data structure look words" + COMMON,
         "research": "data question method counter words" + COMMON, "other": "data" + COMMON}
NOTE = {"data": "which real items, where they lie, the user's words that allow them there", "place": "where it runs, who signs in",
        "money": "the sum, and what for", "test": "made no part of it", "closed": "who may see and do what"}
QUALITY = re.compile(r"\b(?:(?:very|really|extremely|super|as|çok|sehr) )?(?:good|great|best|better|nice|beautiful|pretty|modern|professional|fast|quick(?:ly)?|"
                     r"simple|easy|clean|smooth|realistic|accurate|perfect|faultless|high[- ]quality|iyi|güzel|hızlı|kaliteli|basit|kolay|modern|"
                     r"gerçekçi|hatasız|kusursuz|mükemmel|gut|schön|schnell|einfach|perfekt)\b|\bwithout (?:faults|errors|bugs)\b|\blike [A-Z]\w+|\b\w+ gibi\b", re.I)
CHECKABLE = re.compile(r"`[^`]+`|\d+\s*(?:of|/|out of)\s*\d+|[<>≤≥]=?\s*\d|\d+(?:\.\d+)?\s*(?:s|ms|min|%|px|mm|MB|GB)\b")


def folder(argv):
    if "--dir" in argv:
        i = argv.index("--dir"); d = argv[i + 1]; del argv[i:i + 2]; return d
    if os.environ.get("LEAD_DIR"):
        return os.environ["LEAD_DIR"]
    p = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True)
    return os.path.join(os.path.dirname(p.stdout.strip()) if p.returncode == 0 else os.getcwd(), ".lead")


def text(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def write(path, s):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)


def part(s, head):
    m = re.search(r"^## %s[^\n]*\n(.*?)(?=^## |\Z)" % re.escape(head), s, re.M | re.S)
    return m.group(1) if m else ""


def field(s, key):
    m = re.search(r"^(?:- )?%s:[ \t]*(.*)$" % re.escape(key), s, re.M)
    return m.group(1).strip() if m else ""


def numbered(s):
    return [x.strip() for x in re.findall(r"^\d+\.[ \t]*(.*)$", s, re.M) if x.strip()]


def quality(words):
    out = []
    for m in QUALITY.finditer(words):
        if m.group(0).lower() not in [x.lower() for x in out]:
            out.append(m.group(0))
    return out


def card(kind, words, at, first, address, roles):
    lines = [f"- {r}: {roles.get(r, '')}" + ("" if roles.get(r) or r not in NOTE else f"   <!-- {NOTE[r]} -->") for r in ROLES[kind].split()]
    lines += [f"- {r}: {v}" for r, v in roles.items() if r not in ROLES[kind].split()]
    marks = "\n".join(f'- "{w}": ' for w in quality(words)) or '- "": '
    return (f"kind: {kind}\ngiven: {at}\n\n## Words\n\n{words}\n\n## View\n\naddress: {address}\nfirst: {first}\nbuild: \n\n"
            f"## Roles: an owner, or none: why\n\n" + "\n".join(lines) + "\n\n## Side by side\n\nnow: all roles\nlater: \n\n"
            "## Marks, by the head in its first ten minutes: role | against a named example | a command or a count | by whom | fails when\n\n"
            f"{marks}\n\n## Three sentences the user may say in the first minute\n\n1. \n2. \n3. \n\n## Three ways it can stop late\n\n1. \n2. \n3. \n")


def roles_of(c):
    out = {}
    for k, v in re.findall(r"^- (\w+):[ \t]*(.*)$", part(c, "Roles"), re.M):
        out[k] = re.sub(r"<!--.*?-->", "", v).strip()
    return out


def owner(v):
    return "" if not v or v.lower().startswith("none") else v.split("|")[0].strip()


def start_gaps(c, rows=None):
    kind, roles, out = field(c, "kind"), roles_of(c), []
    if kind not in ROLES:
        return [f"kind is one of {' '.join(ROLES)}"]
    empty = [r for r in ROLES[kind].split() if not roles.get(r) or re.fullmatch(r"none:?\s*", roles[r], re.I) or roles[r].startswith("|")]
    if empty:
        out.append("no owner for " + ", ".join(empty))
    out += [f"{r} is never none" for r in ("data", "test") if roles.get(r, "").lower().startswith("none")]
    tester = owner(roles.get("test"))
    made = [r for r, v in roles.items() if r != "test" and tester and owner(v) == tester]
    if made:
        out.append(f"the tester {tester} also makes {', '.join(made)}")
    if owner(roles.get("data")) and "|" not in roles["data"]:
        out.append("data names no real items (OWNER | which, where, allowed by)")
    fake = re.search(r"invent|placeholder|dummy|sample|lorem|fake|uydurma|erfunden", roles.get("data", ""), re.I)
    if fake and "because" not in roles["data"]:
        out.append(f"data is '{fake.group(0)}', not the user's own (else: because <why>, and it stands on the screen)")
    if owner(roles.get("function")) and owner(roles.get("function")) == owner(roles.get("look")):
        out.append("look and function have one owner")
    v = part(c, "View")
    out += [f"the view has no {k}" for k in ("address", "first") if not field(v, k)]
    late = field(part(c, "Side by side"), "later")
    if late and ":" not in late:
        out.append("later: names no reason (X waits for Y: why)")
    for r, o in ((r, owner(x)) for r, x in roles.items()):
        if rows and o in rows and rows[o].get("status") in ("dropped", "parked"):
            out.append(f"{r}: {o} is {rows[o]['status']}")
    return out


def mark_gaps(c):
    out, marks = [], dict(re.findall(r'^- "([^"]*)":[ \t]*(.*)$', part(c, "Marks"), re.M))
    for w in quality(part(c, "Words")) + [m for m in marks if m]:
        if w in marks and w not in [x[0] for x in out]:
            f = [x.strip() for x in marks[w].split("|")]
            if len(f) < 5 or not all(f):
                out.append((w, "needs role | example | check | by | fails when"))
            elif not CHECKABLE.search(f[2] + " " + f[4]):
                out.append((w, "has no command and no count"))
            elif not re.search(r"[A-Z0-9/.]", f[1]):
                out.append((w, "names no example"))
        elif w not in marks:
            out.append((w, "has no pass mark"))
    gaps = [f'"{w}" {why}' for w, why in dict(out).items()]
    if len(numbered(part(c, "Three sentences"))) < 3:
        gaps.append("three sentences the user may say are missing")
    if len(numbered(part(c, "Three ways"))) < 3:
        gaps.append("three ways it can stop late are missing")
    return gaps


def proof_gaps(c, p):
    if not p:
        return ["no proof by the tester (order.py proof)"]
    out, roles = [], roles_of(c)
    by, tester = field(p, "by"), owner(roles.get("test"))
    if not by or by != tester:
        out.append(f"the proof is by {by or 'nobody'}, the tester is {tester or 'nobody'}")
    build = field(p, "build")
    cmd = re.search(r"`([^`]+)`", field(part(c, "View"), "build"))
    if not build:
        out.append("the proof names no build")
    elif cmd:
        now_ = subprocess.run(["bash", "-c", cmd.group(1)], capture_output=True, text=True, timeout=30).stdout.strip()
        if now_ != build:
            out.append(f"the proof is of build {build}, there is {now_ or 'none'} now")
    m = re.match(r"(\d+) of (\d+)", field(p, "controls"))
    if not m or int(m.group(2)) < 1:
        out.append("controls pressed: n of m")
    elif int(m.group(1)) < int(m.group(2)) and not field(p, "not yet"):
        out.append("controls are open and 'not yet' is empty")
    if not field(p, "data seen"):
        out.append("no real data named as seen")
    if len(numbered(part(p, "Answers"))) < 3:
        out.append("the three sentences are not answered")
    return out


def page(name, c, p, gaps, nxt):
    e, address = html.escape, field(part(c, "View"), "address")
    link = f'<a href="{e(address)}">{e(address)}</a>' if re.match(r"(https?|file)://", address) else e(address)
    body = (f"<p class=ok>Ready</p><p>{link}</p><h2>Works</h2><p>{e(field(p, 'works'))}</p><h2>Not yet</h2><p>{e(field(p, 'not yet') or 'nothing known')}</p>"
            f"<p>Tried by {e(field(p, 'by'))}: {e(field(p, 'controls'))} controls, build {e(field(p, 'build'))}</p>" if not gaps else
            f"<p class=no>Not ready, next at {e(nxt)}</p><h2>Still missing</h2><ul>" + "".join(f"<li>{e(g)}</li>" for g in gaps) + "</ul>")
    return ("<!DOCTYPE html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>%s</title><style>body{font:17px/1.5 system-ui;"
            "max-width:40em;margin:3em auto;padding:0 1em}.ok{color:#17703a;font-size:1.6em}.no{color:#9a4a00;font-size:1.6em}</style><h1>%s</h1>"
            "<p>%s</p>%s" % (e(name), e(name), e(part(c, "Words").strip()), body))


# ---------- before a long run ----------

RUN_FORM = """source: <the one file everything is made from>
input: <file>
start: <the command of this run>
real: <the command the real use sends>
differs: <a part of the command that differs> because <reason>
want: <NAME=VALUE, one line for every switch this run is about, or none: why>
effective: <a command that prints the switches as the program itself resolves them, NAME=VALUE a line>
commit: <sha> in <checkout the run uses, or none: why>
kept: <a file kept from an earlier run instead of made anew; one line each, or none>
late: <a command that runs one check of the last steps on the real strings, exit 0 = good; one line each, or none: why>
on: <here, or the ssh name of the computer this run uses; the smoke lines run there>
smoke first: <a command: this run's first readings, with the real inputs, in minutes>
smoke again: <a command: a second start of the same input, or none: why>
smoke risky: <a command: the riskiest late step on a clone, never on the real output, or none: why>
"""
SMOKE = ("first", "again", "risky")
SMOKE_HOURS = 12


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run_shell(cmd):
    try:
        p = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, timeout=60)
        return p.returncode, p.stdout, (p.stdout + p.stderr).strip()[-160:]
    except subprocess.TimeoutExpired:
        return 1, "", "over 60 s"


def version_gaps(s):
    """Wanted against effective: the switches, and the commit of the checkout. Used for the proof and again at the start (token)."""
    get = lambda k: [x.strip() for x in re.findall(r"^%s:[ \t]*(.+)$" % k, s, re.M)]
    none = lambda xs: len(xs) == 1 and re.match(r"none:\s*\S", xs[0])
    bad, want, eff, commit = [], get("want"), get("effective"), get("commit")
    if not none(want):
        if not want or not eff or any("=" not in w for w in want):
            bad.append("want (NAME=VALUE) and effective (the command that prints them) are needed, or want: none: <why>")
        else:
            rc, out, tail = run_shell(eff[0])
            has = dict((k.strip(), v.strip()) for k, v in (x.split("=", 1) for x in out.splitlines() if "=" in x))
            if rc:
                bad.append(f"effective failed: {tail}")
            else:
                for k, v in ((k.strip(), v.strip()) for k, v in (w.split("=", 1) for w in want)):
                    if has.get(k) != v:
                        bad.append(f"switch {k}: wanted {v}, effective {has.get(k, '(not there)')}")
    if not none(commit):
        m = re.fullmatch(r"([0-9a-f]{7,40}) in (.+)", commit[0]) if commit else None
        if not m:
            return bad + ["commit: <sha> in <checkout> is needed, or none: <why>"]
        git = lambda *a: subprocess.run(["git", "-C", os.path.expanduser(m[2]), *a], capture_output=True, text=True)
        head, dirty = git("rev-parse", "HEAD").stdout.strip(), git("status", "--porcelain", "-uno").stdout.strip()
        if not head.startswith(m[1]):
            bad.append(f"commit: wanted {m[1][:9]}, {m[2]} stands at {head[:9] or '(no checkout)'}")
        if dirty:
            bad.append(f"commit: {m[2]} has uncommitted changes: {dirty.splitlines()[0].strip()}")
    return bad


def smoke_key(run):
    """What a smoke record holds for: every line but the reasons and the dry late checks, and the content of the files named."""
    lines = [x.strip() for x in text(run).splitlines() if x.strip() and not re.match(r"(differs|late):", x)]
    files = [x.split(":", 1)[1].strip() for x in lines if re.match(r"(source|input|kept):", x)]
    return hashlib.sha256("\n".join(lines + [sha(f) for f in files if os.path.isfile(f)]).encode()).hexdigest()


def smoke_lines(run):
    """The computer, the three commands, and what is missing in them."""
    s = text(run)
    get = lambda k: (re.findall(r"^%s:[ \t]*(.+)$" % k, s, re.M) or [""])[0].strip()
    on, cmds, bad = get("on"), {k: get("smoke " + k) for k in SMOKE}, []
    if not re.fullmatch(r"\w[\w.@-]*", on):
        bad.append("on: here, or the ssh name of the computer the run uses")
    for k, c in cmds.items():
        if not c or c.startswith("<") or re.fullmatch(r"none:?\s*", c) or k == "first" and c.startswith("none"):
            bad.append(f"smoke {k}: a command is needed" + ("" if k == "first" else ", or none: <why>"))
    return on, cmds, bad


def smoke(run, record):
    for f in (record, record + ".log"):
        if os.path.exists(f):
            os.remove(f)
    on, cmds, bad = smoke_lines(run)
    bad += version_gaps(text(run))
    if bad:
        return bad
    key, most = smoke_key(run), float(os.environ.get("LEAD_SMOKE_MIN", "5"))
    with open(record + ".log", "w", encoding="utf-8") as log:
        for k, c in cmds.items():                              # all three also after a miss: one round shows every stop
            if c.startswith("none"):
                continue
            log.write(f"== {k} on {on}: {c}\n")
            log.flush()
            p = subprocess.Popen(["bash", "-c", c] if on == "here" else ["ssh", "-o", "BatchMode=yes", on, c], stdin=subprocess.DEVNULL,
                                 stdout=log, stderr=log, start_new_session=True)
            try:
                rc = p.wait(most * 60)
                if rc:
                    bad.append(f"smoke {k} failed, exit {rc}: {c}")
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
                bad.append(f"smoke {k} took over {most:g} minutes: a smaller piece of it" + ("" if on == "here" else f"; it may still run on {on}"))
    if smoke_key(run) != key:
        bad.append("the smoke changed an input or the form: let it work on a clone")
    bad += version_gaps(text(run))
    if not bad:
        write(record, json.dumps({"at": dt.datetime.now().timestamp(), "key": key}))
    return bad


def smoke_gaps(run, record):
    bad, t, name = smoke_lines(run)[2], json.loads(text(record) or "{}"), os.path.basename(run)[:-4]
    if bad:
        return bad
    if not t:
        return [f"no smoke record: order.py smoke {name}"]
    if t["key"] != smoke_key(run):
        return [f"the smoke was of other inputs, switches or commands: order.py smoke {name}"]
    if dt.datetime.now().timestamp() - t["at"] > SMOKE_HOURS * 3600:
        return [f"the smoke is over {SMOKE_HOURS} hours old: order.py smoke {name}"]
    return []


def preflight(run):
    s, get = text(run), lambda k: [x.strip() for x in re.findall(r"^%s:[ \t]*(.+)$" % k, text(run), re.M)]
    bad, seen = [], {"run": hashlib.sha256(s.encode()).hexdigest()}
    src = (get("source") or [""])[0]
    if not os.path.isfile(src):
        return [f"source {src or '(none)'} is no file"], seen
    want = seen[src] = sha(src)
    kept = [k for k in get("kept") if not k.startswith("none")]
    inputs = get("input") + kept
    for i in inputs:
        if not os.path.isfile(i):
            bad.append(f"input {i} is no file"); continue
        seen[i] = sha(i)
        from_ = (text(i + ".source").splitlines() or [""])[0].split()
        if seen[i] != want and not from_:
            bad.append(f"input {i}: nobody recorded what it was made from (order.py made)")
        elif seen[i] != want and from_[0] != want:
            bad.append(f"input {i} was made from another file: {' '.join(from_[2:]) or from_[0][:12]}, not {os.path.basename(src)}")
        elif seen[i] != want and len(from_) > 1 and from_[1] != seen[i]:
            bad.append(f"input {i} was changed after its source was recorded")
    if not [i for i in inputs if i not in kept]:
        bad.append("no input is named")
    if not get("kept"):
        bad.append("kept is empty: name what is kept from an earlier run, or none")
    now_at = (re.findall(r"^commit:[ \t]*([0-9a-f]{7,40}) in ", s, re.M) or [""])[0]
    for k in kept:
        by = (re.findall(r"^commit (\S+)$", text(k + ".source"), re.M) or ["(not recorded)"])[0]
        if now_at and not (by.startswith(now_at) or now_at.startswith(by)) and not any(k in x and "because" in x for x in get("differs")):
            bad.append(f"kept {k} was made by commit {by[:12]}, this run is {now_at[:9]}: make it anew, or differs: {k} because <why it is the same>")
    bad += version_gaps(s)
    a, b = (shlex.split((get(k) or [""])[0]) for k in ("start", "real"))
    if not a or not b:
        bad.append("start and real: both commands are needed")
    reasons = [x for x in get("differs") if re.search(r"\bbecause\b.+", x)]
    bad += [f"start differs from the real use without a reason: {t}" for t in sorted(set(a) ^ set(b)) if not any(t in r for r in reasons)]
    late = get("late")
    if not late or any(re.fullmatch(r"none:?\s*", x) for x in late):
        bad.append("no late check named, and no reason")

    def dry(cmd):
        rc, _, tail = run_shell(cmd)
        return f"late check failed: {cmd}: {tail}" if rc else None
    bad += smoke_gaps(run, run[:-4] + ".smoke")
    with ThreadPoolExecutor(4) as ex:
        bad += [x for x in ex.map(dry, [x for x in late if not x.startswith("none")]) if x]
    return bad, seen


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return 0
    sd = folder(argv)
    cmd, rest = argv[0], argv[1:]
    od = os.path.join(sd, "orders")
    if cmd == "off":
        if not rest:
            print("off \"<why>\": why does this batch have no result that the user opens?"); return 2
        write(os.path.join(od, "off"), " ".join(rest) + "\n"); print("no order card: " + " ".join(rest)); return 0
    if cmd == "made" and len(rest) in (2, 3):
        write(os.path.abspath(rest[0]) + ".source", f"{sha(rest[1])} {sha(rest[0])} {os.path.basename(rest[1])}\n"
              + (f"commit {rest[2]}\n" if rest[2:] else "")); return 0
    if not rest or not re.fullmatch(r"[\w.-]+", rest[0]):
        print(__doc__); return 2
    name, more = rest[0], rest[1:]
    if cmd in ("fell", "end"):
        s, log = text(os.path.join(sd, "runs", name + ".run")), os.path.join(sd, "runs", name + ".fell")
        if cmd == "fell":
            if not more:
                print("fell RUN \"<wanted> -> <used>: <why>\""); return 2
            write(log, text(log) + f"{dt.datetime.now().timestamp():.0f} {dt.datetime.now():%H:%M} {' '.join(more)}\n"); return 0
        t = json.loads(text(os.path.join(sd, "runs", name + ".ok")) or "{}")
        if not t:
            print(f"{name}: it ran without a proof (order.py preflight {name}): nobody knows its switches"); return 1
        fell = [x.split(" ", 1)[1] for x in text(log).splitlines() if int(x.split()[0]) >= int(t["at"])]
        print("\n".join(re.findall(r"^(?:want|commit|kept):.*", s, re.M)))
        print("\n".join("FELL BACK " + x for x in fell) or "fell back: nothing recorded"); return 1 if fell else 0
    if cmd in ("preflight", "token", "smoke"):
        run, ok = (os.path.join(sd, "runs", name + x) for x in (".run", ".ok"))
        if cmd == "token":
            t = json.loads(text(ok) or "{}")
            if not t or dt.datetime.now().timestamp() - t["at"] > 7200:
                print(f"{name}: no proof of the last two hours: order.py preflight {name}"); return 1
            old = [f for f, h in t["seen"].items() if (hashlib.sha256(text(run).encode()).hexdigest() if f == "run" else os.path.isfile(f) and sha(f)) != h]
            old += version_gaps(text(run))
            print(f"{name}: " + ("changed since the proof: " + ", ".join(old) if old else "proof holds")); return 1 if old else 0
        if not os.path.exists(run):
            write(run, RUN_FORM); print(f"fill in {run}, then run this again"); return 2
        if cmd == "smoke":
            record = run[:-4] + ".smoke"
            bad = smoke(run, record)
            print("SMOKE FAILED\n" + "\n".join("- " + x for x in bad) if bad else f"{name}: smoke good, now order.py preflight {name}")
            if os.path.exists(record + ".log"):
                print(f"log: {record}.log")
            return 1 if bad else 0
        bad, seen = preflight(run)
        if os.path.exists(ok):
            os.remove(ok)
        if bad:
            print("NO START\n" + "\n".join("- " + x for x in bad)); return 1
        write(ok, json.dumps({"at": dt.datetime.now().timestamp(), "seen": seen})); print(f"{name}: may start, {len(seen) - 2} inputs, late checks good")
        print("\n".join(f"NOT TRIED, tell the user: smoke {k}: {c}" for k, c in smoke_lines(run)[1].items() if c.startswith("none")) or "smoke: all three tried"); return 0
    path = os.path.join(od, name + ".md")
    c, p = text(path), text(os.path.join(od, name + ".proof.md"))
    if cmd == "new":
        if c or len(more) < 2 or more[0] not in ROLES:
            print(f"{path} is there already" if c else f"new NAME KIND \"<words>\" ...: kind is one of {' '.join(ROLES)}"); return 2
        kv = dict(a.split("=", 1) for a in more[2:] if "=" in a)
        now_ = dt.datetime.now()
        first = kv.pop("first", (now_ + dt.timedelta(minutes=45)).strftime("%H:%M"))
        address = kv.pop("address", "file://" + os.path.abspath(os.path.join(od, name + ".html")))
        c = card(more[0], more[1], now_.strftime("%Y-%m-%d %H:%M"), first, address, kv)
        write(path, c); write(os.path.join(od, name + ".html"), page(name, c, "", start_gaps(c) + mark_gaps(c), first))
        if os.path.exists(os.path.join(od, "off")):
            os.remove(os.path.join(od, "off"))
        print(path); cmd = "check"; more = []
    elif not c:
        print(f"no card {path}"); return 2
    if cmd == "say":
        c = c.replace("\n## View", f"\n{dt.datetime.now():%H:%M}: {' '.join(more)}\n\n## View", 1)
        write(path, c); cmd = "check"; more = []
    if cmd == "check":
        a, b = start_gaps(c), mark_gaps(c)
        print("start card: " + ("; ".join(a) or "complete") + "\nby the head: " + ("; ".join(b) or "complete"))
        return 1 if a or (b and "full" in more) else 0
    if cmd == "proof":
        f = os.path.join(od, name + ".proof.md")
        if not p:
            asks = "".join(f"{i}. \n" for i in (1, 2, 3))
            write(f, "by: \nbuild: \nopened: <address, device, signed in as>\ncontrols: 0 of 0\ndata seen: \nworks: \nnot yet: \n\n"
                  "## Answers to the three sentences of the card\n\n" + asks + "\n## What the user will complain about first (a reader without the brief)\n\n" + asks)
        print(f); return 0
    if cmd == "show":
        gaps = start_gaps(c) + mark_gaps(c) + proof_gaps(c, p)
        nxt = next((a[5:] for a in more if a.startswith("next=")), field(part(c, "View"), "first"))
        out = os.path.join(od, name + ".html")
        write(out, page(name, c, p, gaps, nxt))
        print((f"NOT READY, next at {nxt}: " + "; ".join(gaps) if gaps else f"READY\nworks: {field(p, 'works')}\nnot yet: {field(p, 'not yet') or 'nothing known'}\n"
               f"complaints: {' / '.join(numbered(part(p, 'What the user'))) or 'none written'}") + f"\npage: {out}")
        return 1 if gaps else 0
    if cmd == "done":
        write(path, c.rstrip("\n") + f"\n\ndone: {dt.datetime.now():%Y-%m-%d %H:%M}\n"); print(f"{name} done"); return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
