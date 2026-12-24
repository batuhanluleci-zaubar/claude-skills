# Roles: who owns each part of a result

Read at intake, before the first brief. A brief gets what it asks for: a part nobody was asked for is missing at the end, and the user finds it.

## 1. Every role has an owner

A result is what the user opens, watches, runs or reads. Name it, take its kind, give every role to a row:
`lead.py roles <result> <kind> data=P1 function=P1 look=P2 ... speed=none:"three visitors a day"`. The tick flags `ROLE` for an empty one, for one whose row is
gone, for a tester who made a part of it, and for a role that waits without a reason. No result behind the batch (loose fixes): `lead.py roles off "<why>"`.

| Kind | Roles, each with an owner |
| --- | --- |
| page | data, function, look, motion, words, speed, closed, test |
| film | content, look, motion, sound, words, format, test |
| asset | reference, shape, surface, motion, format, speed, test |
| pipeline | input, steps, refusals, quality, speed, cost, closed, test |
| service | data, function, refusals, speed, watch, closed, words, test |
| document | facts, structure, words, look, test |
| research | question, sources, method, counter, words, test |
| other | test, and the roles you name |

- **data**: the user's own, real, from the first view on. **function**: every control does what it says. **look**: layout, type, colour, by somebody who
  designs. **motion**: what moves, when, how long; in an asset the rig. **words**: every text a person reads, errors too. **closed**: who may see and do what, nothing
  private leaks. **refusals**: what it does with a wrong input, and what it says. **watch**: how a failure is noticed. **counter**: who tries to refute it.
- **test** is a row that made NO part of this result. It uses the thing as the user will: every control, every path, wrong inputs, the real data.
- One row may hold several roles, but look and function never share one. An empty role is written down with its reason (`=none:<why>`)
  and told to the user in one line at the start.
- The brief names its roles, and which row holds the neighbours: they talk to each other.

## 2. The user's words are pass marks

Each quality word of the order ("very good", "like <product>", "fast", "without faults", "simple") goes into the brief as one line, before the work starts:

`"<word>": <role> | against <a named example, opened, or the user's own best piece> | <check, by whom> | fails when <number or observation>`

- "very good look": the same screen beside the named example, readers who do not know which is which; fails when fewer than 4 of 5 rate it equal or better.
- "fast": the time a user waits, measured on their device; fails over <seconds>. "without faults": the tester's list of all controls; fails at one open.
- "quickly" said of the delivery: a clock time, told to the user; fails when it is missed.
- A word without such a line is a fault of the brief, not of the worker. "12 of 12 tasks done" says nothing about "beautiful". The line holds the example's own
  name (title, address) and the checker's row before the brief goes out: "one I will choose" is an empty line. The user named none: write the best known one, tell them which. Taste is judged by readers side by side, never by the maker.

## 3. In parallel by default

Roles that do not write the same file start in the same turn: look and motion on a mock-up while the function is built, the tester on the list of controls and
paths. Agree the seams first (names, shared parts, data form). "Later, after X" needs its reason in the row (`next="waits for X: <why>"`); "first it must work" is none.

## 4. The first minute, before the user sees it

1. The first view shows their real data. Not possible yet: examples marked as such on the screen, and said in the first sentence, before the link.
2. The address or file is opened the way they will: same link, device, sign-in. You see that it answers; what it looks like a `read` subagent says. A link
   nobody opened is not handed over.
3. A fresh reader (a subagent without the brief; the user's own words of the order, nothing else) opens it as the user would and writes **the five things they will complain about
   first**, each with its place.
4. Cure them now, or tell them in the same message as the link, worst first. A half-done thing shown on purpose is called that in the first line.

This stands beside the review and the gate: a green gate says that it works, not that it is what they asked for.

## 5. A fault the user names

It is a sample, not a list. In that turn: which role should have found it, and which OTHER results have the same gap (`lead.py roles`)? Open the work for all of
them at once, tell the user which. Then the cause: a role without an owner, a word without a mark, no first minute; cure that, not only the spot.

## 6. Before a long run, and before asking the user

- **Inputs**: one line per file: name, hash, made from what. All from the same source; one from a near relative (another crop, an older version) makes the run
  worthless. A second session reads the lines before the start.
- **A rehearsal starts exactly as the real thing does**: the same command, the same form of every argument; each difference written down with its reason.
- **Late checks first**: what the last steps will refuse (words of consent, date form, names, lists, free disk) is run on the real strings before the first step.
- **Words the user must type or say** went through the check that reads them, before you ask for them.
- **A key, account or setting** is asked for only after a look at how their existing product does the same thing; often a signed-in page needs none.
- **An amount** (money, gigabytes, hours) is the sum of a list you can show, with what each item is for; never a round figure.
- **A new page, list or tool**: first whether the user already has the place where it belongs.
