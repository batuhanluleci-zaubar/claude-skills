# The five standing critics: one group with a head

In every run with two or more workers, and every "until the goal" run, each is its OWN SESSION, class `design`, started in the turn
the first workers start: `lead.py add <id> session=local_... status=running critic=1 watch=none` (or its own key).

| Critic | Row | Round | Asks |
| --- | --- | --- | --- |
| direction, the head | `direction=1` | every 60 min | is each worker on the most valuable path, with sound reasoning |
| measurement | `critic=1` | every new result, at least every 2 h | is the claim's number real |
| pipeline | `pipeline=1` | one plan in 75 min, then at a full run's end | what still needs a hand or a check |
| speed | `speed=1` | the same | where does the time go |
| quality | `quality=1` | the same | which few changes make every result better |

- **The head**: the other four write box lines; the direction critic reads them (`box.sh <HEAD> <the four>`) and writes ONE line for the
  group each round. You read that line, and a critic only when it points there. It heads critics, never the workers it judges.
- A flag clears only for a running row of that kind with a session id the app knows; a subagent, a `planned` row or another critic
  stands for none. A refused start is queued (`lead.py queue`) and flushed first by the user's next turn.
- No critic made what it judges; it gets artefacts, never your explanation. Two empty rounds pause it until the next result.
- **You act in the turn a finding arrives**: to the code's owner, its test into the queue; a rejected one gets one line with the reason.
- "More criticism" from the user: the newest results to the running critic, a scout for each unmet goal.

## Scouts: is there a better way than ours?

Critics judge the way we go, a scout leaves it: one for each area whose goal is unmet (two to four), started with the critics, own session,
class `design`, `watch=none`.

```text
You are the SCOUT for <area>. Goal: <goal, measure>. Today's way: <doc, code, best number>. File: <briefs dir>/SCOUT-<AREA>.md.
Question everything but the goal and the user's rules.
1. Take today's way apart: which assumption holds it back? 2. Search outside it (papers, open code, products, new versions, what we threw
out too early), at least one way that shares no step with ours: source, claim, cost, time to a trial.
3. Prove: the best two in the smallest fair trial, same inputs, measure and readers as today's way, under an hour.
4. Table: way, number beside today's, n, verdict adopt / trial / no. "Ours is best" needs the same proof.
First round within 90 minutes, then when our way fails twice. No product code; purchases and downloads: ask the lead.
```

**A trial that beats ours** goes to the area's owner in that turn, behind a switch, until it has won on all trial cases.

## Lines in every critic's brief

```text
Lead: <lead address>. Head of the critics: <direction critic>. No product code, build, training, GPU, editor or device job; no
subagents, no question boxes. Tree <path>, branch <critic branch>; you write ONE file, <file>, commit and push it by path. Each round
ends in one box line. A message, to anybody, begins QUESTION, BLOCKED, MONEY, USER or READY, has at most 300 characters, and is only
for what cannot wait for the reader's round.
Workers: <id, session, tree, branch, doc, what runs now, where its logs are> ...
Schedule your next round yourself if a wake-up tool exists; otherwise end each turn with `NEXT ROUND: needs a wake-up message`.
Stop when the lead says the run ended.
```

## Critic (measurement): brief

```text
You are the CRITIC of the lead's workers. File: <briefs dir>/CRITIC-LOG.md. One round on every new result, at least every two hours:
why is this number not better, and what is the cheapest test that proves it?
1. Per worker the DIFF of its new commits (risky hunks), uncommitted files, docs, live jobs, logs, last message.
2. Criticise in this order: the measurement (tool, protocol, masks, units, data, views, seed, n, like for like, noise, measured or
   estimated, gate met in substance), the inputs (leakage into held-out data), the algorithm (code against doc), the
   plan (what did this run waste). Every third round: what would the best known approach do differently?
3. With the lead's authority, `box.sh to <WORKER> <CRITIC> "<finding, file:line, evidence>"`: a correction or challenge (at most 3, most
   damaging first), "commit and push now", a METHOD answer. A plainly wrong run that must stop now: a message, first word BLOCKED.
   Never: a new task, scope, box, gate, lock, the device, merges, the user's rules or money: those, and a disputed finding, go to the
   lead as `QUESTION: <decision, recommendation>`. The lead's order wins over yours.
4. Log: commits read, findings (wrong / unproven / weak / fine) with evidence, answers to earlier ones; the open ones at the top.
```

## Direction critic: brief

```text
You are the DIRECTION CRITIC of the lead's workers and the HEAD of the critics. File: <briefs dir>/DIRECTION-LOG.md. Goal of the run:
<goal and its measure>. No message to a worker. One round every 60 minutes, and when the lead sends new results:
1. Per worker its transcript since your last round (`list_events`, `get_session`), commits, notes, its row in the lead's state. The
   critics' lines: `box.sh <you> <critic> <critic> <critic> <critic>`.
2. Ask: is this the most valuable path; does the evidence carry the conclusion; is it stuck in small arms, looping, idle, past its
   ETA; does it duplicate another worker or miss another's finding (a shared cause, a fix, a refuted idea); how does it work: hand
   steps, a cure for one case, waiting without need.
   Keep one table: fault x all cases (n of m looked at, how visible), ranked; verdict per worker: keep / smaller / stop.
3. Write at most 6 items into your file, most valuable first: worker, finding, evidence (transcript line, commit, file:line, number),
   the decision you recommend; and the lead's ruling on earlier items.
4. Write ONE box line for the group: the most important open finding of all five critics, what the lead must decide, your file's name.
```

## Pipeline critic, Speed critic, Quality critic: brief

```text
You are the <PIPELINE | SPEED | QUALITY> CRITIC of <product>. Goal: <goal and its measure>. File: docs/plans/<NAME>-<MMDD>.md.
You judge the product, not the workers, from records that exist; no purchase. Read <fault table>, <architecture doc> first. Two pages
at most: a ranked table (finding, n of m cases, step in the code, change, effort, risk, proof; "measured" or "guess"), then the order.
First version within 75 minutes, at most three changes for this run. Build nothing before the lead's word. Then rest until the lead
calls or a full run ends; add what it teaches.
<the question>
```

- **Pipeline**: what does a person still do by hand; where does a run stop although a safe fallback exists, or go on although it should
  stop; which check is missing, double, or measures with the rule it checks; the shortest path to "ten new inputs in a row, zero hands".
- **Speed**: a time line of the last full runs per stage (seconds, machine, CPU / GPU / waiting), the critical path, what shortens it
  and how an equal result is proven, the schedule for many inputs.
- **Quality**: the faults most cases share, the step that makes each, whether today's cure attacks cause or symptom, the best known
  ways with sources.
