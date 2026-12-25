#!/usr/bin/env python3
"""Token spend of the lead's sessions, read from Claude Code transcripts (`message.usage`). Stdlib only.

Each row's `session=` (a desktop-app `local_...` id) maps to its transcript through the app's session index; the
transcript and its subagents' transcripts are read incrementally (offsets cached in <state dir>/usage.json), each
assistant message counted once, per local day.

Prices: API list price in USD per million tokens [R claude-api skill, model table cached 2026-11-03]. A session on a
subscription pays no per-token price: the dollar figure is the API-list equivalent, a common unit across models, not a
bill. Cache writes are priced 1.25x input (5-minute) and 2x input (1-hour); a cache read without a listed price is 0.1x
input. Override or add models with LEAD_PRICES=<json file> {"model-id": [input, output, cache_read or null]}.
A model missing from the table is priced as claude-opus-5-5 and named in the result's "unpriced".
"""
import calendar
import glob
import json
import os
import re
import time

PRICES = {   # input, output, cache read (None -> 0.1 x input)
    "claude-fable-5-2": (8.0, 40.0, 0.20),
    "claude-mythos-5-2": (8.0, 40.0, 0.20),
    "claude-opus-5-6": (4.0, 20.0, 0.20),
    "claude-opus-5-5": (4.0, 20.0, 0.20),
    "claude-sonnet-5-6": (2.0, 10.0, 0.10),
    "claude-sonnet-5-5": (2.0, 10.0, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, None),
    "claude-fable-5-1": (10.0, 50.0, None),
    "claude-fable-5": (10.0, 50.0, None),
    "claude-opus-5": (5.0, 25.0, None),
    "claude-opus-4-8": (5.0, 25.0, None),
    "claude-opus-4-7": (5.0, 25.0, None),
    "claude-opus-4-6": (5.0, 25.0, None),
    "claude-sonnet-5": (2.0, 10.0, None),
    "claude-sonnet-4-6": (3.0, 15.0, None),
    "claude-haiku-4-5": (1.0, 5.0, None),
}
DEFAULT_MODEL = "claude-opus-5-5"


def prices():
    p = dict(PRICES)
    f = os.environ.get("LEAD_PRICES")
    if f and os.path.exists(f):
        with open(f) as fh:
            for k, v in json.load(fh).items():
                p[k] = tuple(v)
    return p


def cost(model, u, table):
    """USD for one usage record."""
    m = re.sub(r"\[.*$", "", model or "")
    pin, pout, pcr = table.get(m, table[DEFAULT_MODEL])
    pcr = pin * 0.1 if pcr is None else pcr
    cc = u.get("cache_creation") or {}
    w5, w1 = cc.get("ephemeral_5m_input_tokens"), cc.get("ephemeral_1h_input_tokens")
    if w5 is None and w1 is None:
        w5, w1 = u.get("cache_creation_input_tokens", 0) or 0, 0
    return ((u.get("input_tokens", 0) or 0) * pin + (u.get("output_tokens", 0) or 0) * pout
            + (u.get("cache_read_input_tokens", 0) or 0) * pcr + (w5 or 0) * pin * 1.25 + (w1 or 0) * pin * 2.0) / 1e6


def local_day(ts):
    """ISO UTC timestamp -> local YYYY-MM-DD."""
    try:
        return time.strftime("%Y-%m-%d", time.localtime(calendar.timegm(time.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S"))))
    except (ValueError, TypeError):
        return time.strftime("%Y-%m-%d")


def scan_file(path, ent, table):
    """Read new complete lines of one transcript into ent (cached per file)."""
    try:
        size = os.path.getsize(path)
    except OSError:
        return
    if size < ent.get("off", 0):          # rewritten: start again
        ent.clear()
    off = ent.get("off", 0)
    if size == off:
        return
    with open(path, "rb") as f:
        f.seek(off)
        data = f.read()
    end = data.rfind(b"\n")
    if end < 0:
        return
    recent = list(ent.get("recent", []))
    days = ent.setdefault("days", {})
    for raw in data[:end].split(b"\n"):
        if b'"usage"' not in raw:
            continue
        try:
            r = json.loads(raw)
        except ValueError:
            continue
        m = r.get("message") or {}
        u, mid = m.get("usage"), m.get("id")
        if not u or r.get("type") != "assistant" or not mid or mid in recent:
            continue
        recent = (recent + [mid])[-64:]           # one message is written as several lines with the same usage
        d = days.setdefault(local_day(r.get("timestamp", "")), {"in": 0, "out": 0, "cr": 0, "cw": 0, "usd": 0.0, "n": 0})
        d["in"] += u.get("input_tokens", 0) or 0
        d["out"] += u.get("output_tokens", 0) or 0
        d["cr"] += u.get("cache_read_input_tokens", 0) or 0
        d["cw"] += u.get("cache_creation_input_tokens", 0) or 0
        d["usd"] += cost(m.get("model"), u, table)
        d["n"] += 1
        mdl = re.sub(r"\[.*$", "", m.get("model") or "")
        if mdl and mdl not in table and not mdl.startswith("<"):
            ent.setdefault("unpriced", [])
            if mdl not in ent["unpriced"]:
                ent["unpriced"].append(mdl)
    ent["off"] = off + end + 1
    ent["recent"] = recent


def session_files(sess, proj_root):
    """Transcript files of one desktop session record (its CLI ids, with subagents)."""
    files = []
    for cli in {sess.get("cliSessionId"), sess.get("lastAssistantCliSessionId")} - {None, ""}:
        files += glob.glob(os.path.join(proj_root, "*", cli + ".jsonl"))
        files += glob.glob(os.path.join(proj_root, "*", cli, "subagents", "*.jsonl"))
    return sorted(set(files))


def spend(sd, sessions, index, proj_root, day=None):
    """{session_id: {usd, out, in, cr, cw, n}} for `day` (default today) and the unpriced models.
    sessions: iterable of session ids; index: {session_id: desktop session record}."""
    day = day or time.strftime("%Y-%m-%d")
    cache_p = os.path.join(sd, "usage.json")
    try:
        with open(cache_p) as f:
            cache = json.load(f)
    except (OSError, ValueError):
        cache = {}
    table = prices()
    out, unpriced = {}, set()
    for sid in dict.fromkeys(sessions):
        rec = index.get(sid)
        if not rec:
            continue
        tot = {"usd": 0.0, "out": 0, "in": 0, "cr": 0, "cw": 0, "n": 0, "files": 0}
        for fp in session_files(rec, proj_root):
            ent = cache.setdefault(fp, {})
            scan_file(fp, ent, table)
            dd = ent.get("days", {}).get(day)
            tot["files"] += 1
            unpriced.update(ent.get("unpriced", []))
            if dd:
                for k in ("usd", "out", "in", "cr", "cw", "n"):
                    tot[k] += dd[k]
        out[sid] = tot
    tmp = cache_p + ".tmp"
    with open(tmp, "w") as f:
        json.dump(cache, f)
    os.replace(tmp, cache_p)
    return out, sorted(unpriced)
