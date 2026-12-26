# Critics: the lead's advisers

A critic is a fresh reader that looks at the whole work from ONE side, attacks what all hold true, and proves it. It writes no code. Treat it as an adviser
you asked for: listen, and have carried out what makes sense.

## When, and how many

- The user asks for critics, or a long goal with four or more workers, or the same kind of fault came back: open them. Not for one task or an afternoon's fix.
- **A critic is a round, not a guard**: it reads, writes its page and ends. The next round is a fresh one that starts from the page: at a new version, a finished result, a new kind of fault. Standing
  critics, woken by every note, only when the user asks for them.
- The user's word for critics opens them at once, with the workers. Else, or in a turn the user did not begin: background subagents whose type can read, run box.sh and write their page; the lead has pictures read.
- Start with four or five sides; more when the user wants more. Always among them: the way itself, the inputs, the checks (do they tell the truth?), and
  **the lead** (your plan, briefs, decisions).
- They are not workers: not counted in the crew's size, and their worktrees' names go into `.lead/idle-ignore`.
- One side each, nobody twice. An uncovered new kind of fault gets its own critic.

## Their brief, one file for all: `.lead/critic/RULES.md`

Goal, plan, where the state lies, the sides, when the watch ends (date and time, yours to set), and:

1. Read only: code, logs, results. No code, no git write, no heavy job, no spending, no question to the user. Pictures through a fresh subagent.
2. One page, `.lead/critic/NAME.md`, rewritten, not appended, at most 7 findings, heaviest first. Each: what is wrong, where it first arises (file:line), proof (path, number, how many cases), whom it
   hits, how much the user would see of it, the general cure, the cheapest test, and proven / likely / open.
3. Try to refute yourself once before you write it; take a finding back when it falls. Nothing new is a good answer: never invent one.
4. A proven finding goes at once to the worker who owns the piece, once, with its proof: as knowledge. It becomes work, or changes the worker's order, by the lead's line. To the lead: what stops or
   spoils a run, contradicts the plan, needs a decision, or has no owner. The rest stays on the page.
5. Then end. A later round looks at what is new and at the cures of the page's findings: "cured, proven by" or "claimed, not cured". A standing critic ends with `critic_wait.sh NAME <end of the watch>` (full path) in the background.

A critic whose worktree may not write there writes in its own folder and sends the path once; you link it.

## How you deal with them

- **Listen.** At a round's end read its page's first three findings.
- **Weigh it, then act in the same turn**: does the proof hold, does it serve the goal, what does it cost? It makes sense: into the plan, and to its owner as an order, with the critic's proof. Two
  critics found the same by different ways: do it now.
- **Answer in one line under 'Lead' at the foot of the page**; the next round keeps those lines. It says: taken (who does it, for which version), later (when), or no (why, and any cheaper or free way). Say when one was right, and aloud when
  you were wrong: correct the plan, the brief and what the user was told.
- **You decide.** An adviser's word is not an order and not the user's yes: money, private data, reserved branches and the user's own rules stand over it. Unproven and dear: ask for the cheapest test
  first. Two critics disagree: a measurement decides, not the louder one.
- **Before a freeze, a long run or a merge** read their open findings on it. What concerns all of them, a result, a version, a decision, is one line in
  `.lead/critic/NEWS.md`: it wakes every standing critic, so nothing else goes there.
- **Do not drown in them.** The building version's list closes at a set time; then only what stops a run or is broken goes in, the rest waits for the next one. Findings with no owner go on the list of pieces.
- A cure is finished when a later round, or its check, says so.
- **More than six critics: an assistant reads their pages**, no second lead, one for about ten, split by subject. It checks the proof, joins doubles, passes plain cures on to the owner, follows whether they were done,
  and brings you one short list: what needs your decision, with its advice. Only what stops a run comes directly.
- An empty round is no fault; that side sits out until something on its side changes.
