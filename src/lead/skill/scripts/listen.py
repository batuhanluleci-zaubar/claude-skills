#!/usr/bin/env python3
"""The lead's listener: run it in the background, always. It ends, and so wakes the lead, at the first of:

  a box line with BLOCKED, FREE, FAULT or "needs: yes ..." (box.sh put)    any other box line, 5 minutes after it (LISTEN_BATCH): they come together
  a worker whose turn has ended and who took no step for QUIET minutes, unless its last put said until=HH:MM and that is still to come (`! SILENT`);
      one that started a background job which has not reported its end is given 45 minutes
  a worker stopped by the usage limit (`! LIMIT`) or by another error of the API (`! ERROR`)
  a worker without a step for 20 minutes (LISTEN_HUNG) although its turn is open: a card, a dead command, an outage (`! HUNG`), or its
      session is no longer among the running ones (`! GONE`)
  a worker that waits at a permission card (`! CARD`), or works for an hour (LISTEN_ADRIFT) without a commit or a box line (`! ADRIFT`)
  the DEADLINE: it names the open goals. Every wake also names, once, each session that grew by LEAD_FULL tokens, the lead's own too (`! FULL`), and each file that two live worktrees changed (`! OVERLAP`).
  listen.py off      all workers are closed: the plugin's Stop hook (lead_guard.py) no longer asks this session for a listener. Refused while START-HERE.md
                     holds an open goal (`- [ ]`): `- [x]` with its proof, `- [!]` with what it waits for, `- [-]` stopped by the user.

What a worker waits for is taken from the app's own list, which the plugin's Stop hook keeps in .lead/states/; without it, from the transcript.

  listen.py [QUIET] [DEADLINE] [HEAD ...]     with groups: only the heads' lines wake it. Minutes, default 16 and 20: a worker's own waking command comes within 15.
                                   Start it again FIRST at every wake, then act. A second one ends at once.

A worker that is a subagent is seen as well; its end the app tells by itself. The lines it prints count as read; when nobody took the output (a closed pipe), the next start tells them. Each silence is told once, until that worker works again. Workers, .lead/ and idle-ignore: as in idle.py.
"""
import fcntl, json, os, re, subprocess, sys, time
from pathlib import Path
from idle import FULL, WINDOW_MIN, by_state, context, git, goals, inbox, last_step, log_folder, projects, reported, session_log, stamp, tokens, workers

HUNG = float(os.environ.get("LISTEN_HUNG", "20"))
ADRIFT = float(os.environ.get("LISTEN_ADRIFT", "60"))
BOX = Path(__file__).with_name("box.sh")
URGENT = re.compile(r"\b(BLOCKED|FREE|FAULT)\b|needs: *yes|\| to you: .*\?")


def box(*a):
    out = subprocess.run(["bash", str(BOX), *a], capture_output=True, encoding="utf8", errors="replace").stdout
    return [l for l in out.splitlines() if l and not l.startswith("! ")]


def ended(folder):
    """The session's last word closed its turn: no tool is running, nobody has written to it since. "" open, else "ended", "job" (its own job has not
    reported its end), "limit: <what the app said>" or "error: <the same>"."""
    path = session_log(folder)
    return closed(path) if path else ""


@by_state
def closed(path):
    with open(path, "rb") as f:
        f.seek(max(0, os.path.getsize(path) - 400_000))
        rows = f.read().decode("utf8", "replace").splitlines()
    for row in reversed(rows):
        try:
            d = json.loads(row)
        except ValueError:
            continue
        if d.get("type") in ("assistant", "user"):
            said = d.get("message") or {}
            if d["type"] == "user" or said.get("stop_reason") in (None, "tool_use", "pause_turn"):
                return ""
            if d.get("error"):
                return ("limit: " if d["error"] == "rate_limit" else f"error: {d['error']} ") + " ".join(str(c.get("text", "")) for c in said.get("content") or [] if isinstance(c, dict))[:90]
            return "job" if jobs(path) else "ended"
    return ""


STARTED = re.compile(r"(?:running in background with ID: |moved to the background \(ID: |Monitor started \(task |internal metadata.{0,200}?agentId: |resumedAgentId\\*\":\\*\")([\w-]+)")
STIRS = (b"background with ID: ", b"the background (ID: ", b"Monitor started (task ", b"agentId: ", b"resumedAgentId", b"stopped task: ", b"<task-notification>")


def jobs(path):
    """Background commands, agents and monitors this session started and whose end it has not been told. In order, and far back: of 6,898 jobs one in three
    ended over 400 KB after its start; TaskStop sends no notice; a stopped agent can be resumed; a notice without a status is a monitor's event."""
    mine = set()
    with open(path, "rb") as f:
        f.seek(max(0, os.path.getsize(path) - 100_000_000))
        for row in f:
            if not any(s in row for s in STIRS):
                continue
            try:
                kind, text = json.loads(row).get("type"), row.decode("utf8", "replace")
            except ValueError:
                continue
            if kind == "user":
                mine.update(STARTED.findall(text))
                mine.difference_update(re.findall(r"stopped task: ([\w-]+)", text))
            if kind in ("user", "queue-operation", "attachment"):
                for note in re.findall(r"<task-notification>.*?(?:</task-notification>|$)", text):
                    if "<status>" in note or "[Monitor expired" in note:
                        mine.difference_update(re.findall(r"<task-id>([\w-]+)</task-id>", note))
    return mine


def kept(lead, log):
    """What the plugin's hook wrote for this session, if the session took no step since."""
    try:
        d = json.loads((lead / "states" / f"{Path(log).stem}.json").read_text())
        return d if stamp(log) <= d["at"] + (0 if "card" in d else 10) else {}      # the last words are written just after the Stop
    except (OSError, ValueError, TypeError, KeyError):
        return {}


def running():
    """{session id: what it waits for, "" for none} of the sessions that run now; {} when `claude agents` does not answer."""
    try:
        out = subprocess.run(["claude", "agents", "--json"], capture_output=True, stdin=subprocess.DEVNULL, timeout=10).stdout
        return {s.get("sessionId"): (s.get("waitingFor") or "an answer") if s.get("status") == "waiting" else "" for s in json.loads(out)}
    except (OSError, ValueError, AttributeError, TypeError, subprocess.SubprocessError):
        return {}


def adrift(lead, tree, name, now):
    """Minutes since this worker's last commit, box line or start: of 10,347 stretches between two of them 97 % were under 33 working minutes."""
    marks = [Path(tree) / ".git", inbox(lead) / f".name_{name}"]
    newest = max((p.stat().st_mtime for p in marks if p.exists()), default=now)
    return (now - max(newest, int(git("-C", tree, "log", "-1", "--format=%ct").strip() or 0))) / 60


def box_state(lead):
    """Changes with every line written or read: box.sh runs only then."""
    try:
        return sorted((e.name, e.stat().st_size, e.stat().st_mtime_ns) for e in os.scandir(inbox(lead)))
    except OSError:
        return time.time()


def say(unsaid):
    """Prints the kept lines; they are let go only when the output took them."""
    try:
        sys.stdout.buffer.write(unsaid.read_bytes())
        sys.stdout.buffer.flush()
    except OSError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), 1)
        sys.exit("listen: nobody took this output (a pipe that closed?): its lines are kept, the next listen.py tells them")
    unsaid.unlink()


def waits(lead, name, now):
    """Its last put said until=HH:MM, and that is still to come."""
    try:
        return float((inbox(lead) / f".until_{name}").read_text()) > now
    except (OSError, ValueError):
        return False


def full(lead, told):
    out, now = [], time.time()
    for tree, name in workers(lead):
        folder = log_folder(tree)
        step = last_step(folder, now)
        if not step or now - step > WINDOW_MIN * 60:
            continue
        log, (size, grown) = session_log(folder), context(folder)
        if grown > FULL and told.get("full " + tree) != log:
            told["full " + tree] = log
            known = inbox(lead) / f".name_{name}"
            line = f"! FULL {name} {size // 1000}k: "
            if known.exists():
                who = known.read_text().strip()
                box("to", who, "LEAD", "FULL: at this piece's end write your page, put FREE and stop; a fresh session goes on")
                out.append(line + f"{who} gets it at its next tool call; a fresh session takes its next piece")
            else:
                out.append(line + "it has no box name: tell it with one message to stop at its piece's end")
    return out


def full_lead(told):
    """The lead's own session, which no list of workers holds."""
    me = os.environ.get("CLAUDE_CODE_SESSION_ID")
    for log in projects().glob(f"*/{me}.jsonl") if me else ():
        size, grown = tokens(str(log))
        if grown > FULL and told.get("full lead") != me:
            told["full lead"] = me
            return [f"! FULL LEAD {size // 1000}k: this is you: START-HERE.md true now, then hand over at the next piece's end"]
    return []


def silent(lead, quiet, told):
    out, hung, now, runs, me = [], [], time.time(), None, os.environ.get("CLAUDE_CODE_SESSION_ID")
    for tree, name in workers(lead):
        folder = log_folder(tree)
        step = last_step(folder, now)
        age = (now - step) / 60
        if not step or age > WINDOW_MIN or told.get(tree) == step:
            continue
        how, log = ended(folder), session_log(folder)
        state, longest = kept(lead, log) if log else {}, 45
        if how in ("ended", "job") and "waits" in state:
            how, longest = "job" if state["waits"] else "ended", 65 if state["waits"] == "timer" else 45      # a wake-up is set for an hour at the most
        if not how and log and age >= 2:
            runs = running() if runs is None else runs
            card = runs.get(Path(log).stem)
            asked = state.get("card") if told.get("card " + tree) != step else None
            if card or asked:
                out.append(f"! CARD {int(age)}m {name}: " + (f"it waits at a card ({card}): only the user may answer: tell them in one line which session and what for; they are away: its piece without that step to a fresh worker" if card else
                           f"it asked ({asked}) and took no step since: unanswered, or allowed and running: one line to the user, who alone may answer"))
                told[tree if card else "card " + tree] = step
                continue
        since = told["at work " + tree] = told.get("at work " + tree, now) if not how and age < 5 else now      # this stretch of work, as far as it was watched
        if (now - since) / 60 >= ADRIFT and not waits(lead, name, now) and (lost := min(adrift(lead, tree, name, now), (now - since) / 60)) >= ADRIFT and now - told.get("adrift " + tree, 0) > ADRIFT * 60:
            told["adrift " + tree] = now
            out.append(f"! ADRIFT {int(lost)}m {name}: it works, but no commit and no box line: ask in one line what stands and what it tried; twice the same: a fresh worker with what failed")
            continue
        if how and reported(folder):
            continue
        if how.startswith("limit"):
            out.append(f"! LIMIT {name}: {how[7:] or 'the usage limit'}: it is no idle worker: do not close it; set a timer at its reset now, nothing else wakes it; until then only the first goal, or another model if only this one is used up")
        elif how.startswith("error"):
            out.append(f"! ERROR {name}: {how[7:].strip()}: its turn stopped there and nothing wakes it: one message to go on; the same again: a fresh session")
        elif waits(lead, name, now):
            continue
        elif how and age >= (max(quiet, longest) if how == "job" else quiet):
            out.append(f"! SILENT {int(age)}m {name}: " + ("its background job has not reported back: does it still run?" if how == "job" and longest == 45 else "its wake-up is overdue: one message" if how == "job" else
                       "its turn has ended and nothing woke it: a real piece now, or close it"))
        elif not how and age >= HUNG and log:
            hung.append((f"{int(age)}m {name}", Path(log).stem))
        else:
            continue
        told[tree] = step
    runs = running() if hung and runs is None else runs or {}
    dead = {i for _, i in hung if me in runs and i not in runs and re.fullmatch(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", i)}      # a list without the lead itself cannot see these sessions
    out += [f"! GONE {h}: its session ended in the middle of a turn: look at its worktree, then a fresh session goes on there" for h, i in hung if i in dead]
    hung = [h for h, i in hung if i not in dead]
    if len(hung) > 2:
        out.append(f"! HUNG {len(hung)} at once ({', '.join(hung)}): an outage, the limit or this machine, not the workers: find that first")
    else:
        out += [f"! HUNG {h}: no step, its turn is open: a card, a dead command or an outage; read its last step, never stop it on the minutes alone" for h in hung]
    return out


def overlaps(lead, told):
    """Files two live workers both changed since their branches parted, uncommitted ones too; one line a file, told again when one more joins.
    What came in by a merge or a fast-forward of the default branch is not the worker's change."""
    from concurrent.futures import ThreadPoolExecutor   # here: the hook and every poll do without it
    now, out = time.time(), []
    trees = git("worktree", "list", "--porcelain") or git("-C", str(lead.parent), "worktree", "list", "--porcelain")
    main, heads = trees.split("\n")[0][9:], dict(re.findall(r"^worktree (.+)\nHEAD (\w+)$", trees, re.M))
    live = [(t, name, heads[t]) for t, name in workers(lead) if t in heads and now - last_step(log_folder(t), now) < WINDOW_MIN * 60]
    pairs = [(a, b) for i, a in enumerate(live) for b in live[i + 1:]]
    if not pairs:
        return out
    default = [c for r in ("HEAD", "origin/HEAD") if (c := git("-C", main, "rev-parse", "--verify", "-q", r).strip())]

    def files(tree, *a):   # None after an error. Committed work is read commit to commit, the rest by `status` without a lock: never the index.lock of a worker's checkout
        r = subprocess.run(["git", "--no-optional-locks", "-c", "core.preloadindex=false", "-C", tree, *a], capture_output=True, encoding="utf8", errors="replace")
        return None if r.returncode else {f.strip("\n") for f in r.stdout.split("\0")} - {""}

    def loose(tree):
        return {f[3:] for f in files(tree, "status", "--porcelain", "-z", "-uall", "--no-renames") or ()}

    def parted(ha, hb):
        return ha if ha == hb else git("-C", main, "merge-base", ha, hb).strip() or None

    def committed(base, head):
        own = files(main, "log", "-z", "--first-parent", "--no-merges", "--format=", "--name-only", f"{base}..{head}", "--not", *default)
        both = own and files(main, "diff", "-z", "--name-only", "--no-renames", base, head)
        return None if own is None or both is None else sorted(own & both)

    kept, used = told.get("git", {}), {}    # commits never change: git is asked once for each answer, an error is asked again

    def each(pool, job, items):
        items = {" ".join([job.__name__, *i, *(default if job is committed else ())]): i for i in items}
        got = dict(zip(items, pool.map(lambda k: kept[k] if k in kept else job(*items[k]), items)))
        used.update((k, v) for k, v in got.items() if v is not None)
        return {items[k]: v for k, v in got.items()}

    with ThreadPoolExecutor(4) as pool:
        dirty = dict(zip((t for t, _, _ in live), pool.map(loose, (t for t, _, _ in live))))
        bases = each(pool, parted, {(a[2], b[2]) for a, b in pairs})
        done = each(pool, committed, {(base, h) for two, base in bases.items() if base for h in two})
    told["git"], shared = used, {}
    for (ta, a, ha), (tb, b, hb) in pairs:
        base = bases[ha, hb]
        both = base and sorted(dirty[ta].union(done[base, ha] or ()) & dirty[tb].union(done[base, hb] or ()))
        for f in both or ():
            shared.setdefault(f, {}).update({a: 1, b: 1})
    known = told.setdefault("shared", {})
    fresh = sorted((f for f in shared if set(shared[f]) - set(known.get(f, ()))), key=lambda f: (-len(shared[f]), f))
    told["shared"] = {f: sorted({*shared[f], *known.get(f, ())}) for f in shared}      # a file no longer shared is forgotten: shared again, it is told again
    out = [f"! OVERLAP {f}: {' + '.join(shared[f])}: one owner pushes first, the others go on elsewhere meanwhile, then merge it" for f in fresh[:6]]
    return out + ([f"! OVERLAP and {len(fresh) - 6} more files: " + ", ".join(fresh[6:16])] if len(fresh) > 6 else [])


def main():
    words = sys.argv[1:]
    if words != ["off"] and not all(re.fullmatch(r"(\d+(\.\d+)?)?", w) for w in words[:2]):
        sys.exit(f"listen: not understood: {' '.join(words)}: listen.py [QUIET] [DEADLINE] [HEAD ...] in minutes, or listen.py off alone")
    quiet, deadline = (float(a) if a else d for a, d in zip(([] if words == ["off"] else words) + ["", ""], (16, 20)))
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    if not common and "LEAD_DIR" not in os.environ:
        sys.exit("listen: not in a repository")
    lead = Path(os.environ.get("LEAD_DIR") or Path(common).parent / ".lead")
    memory, unsaid = lead / ".listen_told.json", lead / ".listen_unsaid"
    try:
        told = json.loads(memory.read_text())
    except (OSError, ValueError):
        told = {}
    lead.mkdir(exist_ok=True)
    owner, me = lead / ".listen_owner", os.environ.get("CLAUDE_CODE_SESSION_ID")
    had = owner.read_text().strip() if owner.exists() else ""
    other = me and had not in ("", me)
    tree = os.path.basename(git("rev-parse", "--show-toplevel").strip())
    if other and (inbox(lead) / f".name_{tree}").exists():
        sys.exit(f"listen: {tree} is a worker's worktree and another session leads: only the lead listens (you lead: start it from your own checkout; it is gone: delete {owner})")
    place = projects().parent / "lead-dir" / me if me else None     # LEAD_DIR given to this command only: here the Stop hook finds it
    if words == ["off"]:
        if other:
            sys.exit(f"listen: the listener is session {had}'s, not yours to end (it is gone: delete {owner})")
        if left := goals(lead):
            sys.exit(f"listen: not off: {len(left)} goal(s) still open in {lead / 'START-HERE.md'}: " + "; ".join(g[:120] for g in left[:4])
                     + ". Start the next piece of the first one; or `- [x]` with its proof, `- [!]` with what it waits for, `- [-]` stopped by the user, in their words; then off")
        owner.unlink(missing_ok=True)
        if place:
            place.unlink(missing_ok=True)
        return
    lock = open(lead / ".listen_lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit(f"already listening: for session {had}, not for yours: two leads? It wakes that one only. One of you leads, the other works or ends" if other
                 else "already listening: nothing to start")
    if me:
        owner.write_text(me)
        try:
            if "LEAD_DIR" in os.environ:
                place.parent.mkdir(exist_ok=True)
                place.write_text(str(lead.resolve()))
            else:
                place.unlink(missing_ok=True)
        except OSError as e:
            print(f"listen: the Stop hook will not find {lead}: {e}", file=sys.stderr)
    (lead / ".goals_held").unlink(missing_ok=True)      # lead_guard.py: work went on, so the next end over an open goal is asked about again
    for old in (lead / "states").glob("*.json"):
        if time.time() - old.stat().st_mtime > 2 * 86400:
            old.unlink(missing_ok=True)
    if unsaid.exists():
        return say(unsaid)
    heads = ["LEAD", *words[2:]] if words[2:] else []
    end = time.time() + deadline * 60
    batch, first = float(os.environ.get("LISTEN_BATCH", "5")) * 60, None
    state, looked = None, 0
    while True:
        if me and not owner.exists():
            return print("listener off: all workers are closed")
        now, before, quiet_ones = time.time(), state, []
        state = box_state(lead)
        if state != before:
            new = box("peek", *heads)
        if now - looked >= 60 or now >= end:      # silence is counted in minutes
            quiet_ones, looked = silent(lead, quiet, told), now
            if me:
                try:
                    os.utime(owner)      # crew_guard.py: an owner untouched for an hour leads no more
                except OSError:      # `off` came just now: the next round ends
                    pass
        first = (first or now) if new else None
        if quiet_ones or now >= end or new and (any(map(URGENT.search, new)) or now - first >= batch):
            seen = full_lead(told) + full(lead, told) + overlaps(lead, told)      # before the box: reading it marks its lines as read
            if other:
                seen.append(f"! LEAD the listener was session {had}'s and is yours now: after a restart that is right; two leads: one of you stops, nothing guards that one any more")
            if new:      # box.sh marks them read: a listener killed right then leaves them for the next one
                unsaid.write_text("\n".join(new + quiet_ones + seen + [""]), encoding="utf8")
            out = (box(*heads) if new else []) + quiet_ones
            if any(re.search(r"\bDONE", l) for l in out):
                seen.append(f"DONE is a claim: {Path(__file__).resolve().parent.parent / 'references/review-merge.md'} before you merge it")
            unsaid.write_text("\n".join((out or [f"no event and nobody silent in {deadline:g} minutes. " + ("Open: " + "; ".join(g[:120] for g in goals(lead)[:4]) + ": which has nobody on it?" if goals(lead) else "Which goal in START-HERE.md has not moved?")]) + seen
                                        + ["NOW: start listen.py again in the background, then act on these lines", ""]), encoding="utf8")
            memory.write_text(json.dumps(told))
            return say(unsaid)
        time.sleep(float(os.environ.get("LISTEN_POLL", "10")))


if __name__ == "__main__":
    main()
