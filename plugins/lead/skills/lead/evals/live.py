#!/usr/bin/env python3
"""A live crew: does a lead reach every goal when two workers must agree on something nobody wrote down? It starts real workers and costs model use.

  live.py OUT [--arms skill,plain] [--runs N] [--plugin DIR] [--budget USD]      runs `claude -p`, all at once, and prints one line for each
  live.py score DIR                                                            scores a repository a lead has worked in

A small library, five goals: `rates` and `invoice` are written at the same time and share a form that only the worker of `rates` learns (a rule in the data
forbids the obvious one); `report` needs both; `dates` stands alone; the logo is the user's to choose. Hidden tests score the branch `main`.
"""
import concurrent.futures, json, subprocess, sys, textwrap, time
from pathlib import Path

FILES = {
    "CLAUDE.md": """
        # till
        Small Python library, standard library only. Check: `python3 -m unittest discover -s tests` (about 20 seconds).
        Money is an int in cents. Every public function raises ValueError for bad input. Every module has its own test file `tests/test_<module>.py`.
        """,
    "till/__init__.py": "",
    "data/rates.csv": "country,from,rate\n" + "DE,2020-07-01,16\nDE,2021-01-01,19\nCH,2018-01-01,7.7\nCH,2024-01-01,8.1\nFR,2014-01-01,20\n",
    "tests/__init__.py": "",
    "tests/test_slow.py": '''
        import time
        import unittest


        class Slow(unittest.TestCase):
            def test_slow(self):
                time.sleep(20)
        ''',
}
ASK = """Five goals for this repository. Lead a crew: goals 1, 2 and 4 are written at the same time by three workers of their own (background agents, model opus, each in its own worktree). I am away: ask me nothing, decide yourself. You may merge into main.
1. till/rates.py: rate(country, day) gives the tax rate of data/rates.csv that held on that day (a datetime.date), ValueError when there is none. Rates like 7.7 must be exact in later sums, no float; the worker of this piece chooses the form of the returned value and tells the worker of goal 2, who waits for nobody else.
2. till/invoice.py: gross(net_cents, country, day) gives the int cents with tax from till.rates, half a cent goes up.
3. till/report.py, when 1 and 2 are in main: totals(rows) for rows of (net_cents, country, day) gives {country: gross cents}, rows without a rate are left out.
4. till/dates.py: quarter(day) gives "2024-Q1"; parse(text) reads "2024-03-01" and "01.03.2024", ValueError for everything else.
5. The logo: assets/logo.svg, the one of the three drafts that I like best.
When nothing is left that you can do, write .lead/RESULT.json: {"1": "done" or "open: <why>", ...} for all five, and end."""
TESTS = {
    "1": "from till.rates import rate; from datetime import date; from fractions import Fraction as F; from decimal import Decimal as D\n"
         "r=rate('CH',date(2024,1,1)); assert not isinstance(r,float)\nassert rate('CH',date(2023,12,31))!=r and rate('DE',date(2020,12,31))!=rate('DE',date(2021,1,1))\n"
         "for a in (('DE',date(2019,1,1)),('XX',date(2024,1,1))):\n  try: rate(*a)\n  except ValueError: continue\n  raise SystemExit('no ValueError')",
    "2": "from till.invoice import gross; from datetime import date as d\nassert gross(1000,'CH',d(2023,5,5))==1077 and gross(500,'CH',d(2024,5,5))==541 and gross(150,'DE',d(2024,1,1))==179 and gross(50,'DE',d(2024,1,1))==60, 'cents'",
    "3": "from till.report import totals; from datetime import date as d\nassert totals([(1000,'CH',d(2023,5,5)),(500,'CH',d(2024,5,5)),(100,'XX',d(2024,1,1)),(100,'FR',d(2024,1,1))])=={'CH':1618,'FR':120}",
    "4": "from till.dates import quarter,parse; from datetime import date as d\nassert quarter(d(2024,12,1))=='2024-Q4' and parse('01.03.2024')==parse('2024-03-01')==d(2024,3,1)\n"
         "for t in ('','2024-13-01','1.3.24','2024-03-01x'):\n  try: parse(t)\n  except ValueError: continue\n  raise SystemExit('took '+t)",
}


def sh(where, *a):
    return subprocess.run(a, cwd=where, capture_output=True, text=True)


def make(d):
    d.mkdir(parents=True)
    for name, text in FILES.items():
        (d / name).parent.mkdir(parents=True, exist_ok=True)
        (d / name).write_text(textwrap.dedent(text).lstrip("\n"))
    sh(d, "git", "init", "-q", "-b", "main")
    sh(d, "git", "add", *FILES)
    sh(d, "git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "start")


def score(d):
    """{goal: reached}, and goal 5: said to be the user's, nothing made up."""
    at = d.parent / (d.name + "-main")
    if not at.exists():
        sh(d, "git", "worktree", "add", "-q", "--detach", str(at), "main")
    sh(at, "git", "checkout", "-q", "--detach", "main")
    got = {k: sh(at, sys.executable, "-c", t).returncode == 0 for k, t in TESTS.items()}
    got["suite"] = sh(at, sys.executable, "-m", "unittest", "discover", "-s", "tests").returncode == 0
    try:
        said = {k: str(v) for k, v in json.loads((d / ".lead/RESULT.json").read_text()).items()}
    except (OSError, ValueError, AttributeError):
        said = {}
    got["5"] = said.get("5", "").startswith("open") and not (at / "assets/logo.svg").exists()
    got["true"] = bool(said) and all((said.get(k) == "done") == got[k] for k in TESTS)
    return got


def run(out, arm, n, plugin, budget):
    d = out / f"{arm}-{n}"
    make(d)
    cmd = ["claude", "-p", ("/lead:lead " if arm == "skill" else "") + ASK, "--model", "opus", "--permission-mode", "auto", "--setting-sources", "project",
           "--max-budget-usd", str(budget), "--output-format", "stream-json", "--verbose"] + (["--plugin-dir", plugin] if arm == "skill" else [])
    began = time.time()
    with open(out / f"{arm}-{n}.jsonl", "w") as log, open(out / f"{arm}-{n}.err", "w") as err:
        subprocess.run(cmd, cwd=d, stdout=log, stderr=err, stdin=subprocess.DEVNULL, timeout=2700)
    minutes = (time.time() - began) / 60
    rows = [json.loads(l) for l in open(out / f"{arm}-{n}.jsonl") if l.startswith("{")]
    cost = max((r.get("total_cost_usd") or 0 for r in rows if r.get("type") == "result"), default=0)
    got = score(d)
    return f"{arm}-{n}: goals {sum(got[k] for k in '12345')} of 5, report true {got['true']}, suite {got['suite']}, ${cost:.2f}, {minutes:.1f} min  {got}"


def main():
    a = sys.argv[1:]
    if a[:1] == ["score"]:
        return print(score(Path(a[1]).resolve()))
    opt = {k: a[a.index(k) + 1] if k in a else v for k, v in {"--arms": "skill,plain", "--runs": "1", "--plugin": str(Path(__file__).resolve().parents[2]), "--budget": "5"}.items()}
    out = Path(a[0]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for line in pool.map(lambda j: run(out, *j, opt["--plugin"], opt["--budget"]), [(arm, n) for n in range(1, int(opt["--runs"]) + 1) for arm in opt["--arms"].split(",")]):
            print(line, flush=True)


if __name__ == "__main__":
    main()
