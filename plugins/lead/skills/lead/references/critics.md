# Critics: the lead's advisers

A critic is a session that looks at the whole work from ONE side, attacks what everybody holds for true, and proves it. It writes no code. It is there to help you, not to grade you:
treat it as an adviser you asked for, stay on good terms, listen, and have carried out what it says when it makes sense.

## When, and how many

- The user asks for critics, or a long goal with four or more workers, or the same kind of fault came back: open them. Not for one task or an afternoon's fix.
- The user's word for critics opens them at once, with the workers. Else, or in a turn the user did not begin: propose the card (`surfaces.md`), and the nearest critic takes the side meanwhile.
- Start with four or five sides; more when the user wants more. Always among them: the way itself, the inputs, the checks (do they tell the truth?), and
  **the lead** (your plan, briefs, decisions).
- They are not workers: they do not count in the crew's size, and their worktrees' names go into `.lead/idle-ignore`.
- One side each, nobody twice. A new kind of fault that no critic covers gets its own critic.
- A running timer or loop can make the app refuse `start_session`: end it, open the sessions, set it again.

## Their brief, one file for all: `.lead/critic/RULES.md`

Goal, plan, where the state lies, the list of sides, the date and time at which the watch ends (yours to set), and:

1. Read only: code, logs, results. No code, no git write, no heavy job, no spending, no question to the user. Pictures through a fresh subagent.
2. One page, `.lead/critic/NAME.md`, rewritten, not appended, at most 7 findings, heaviest first. Each: what is wrong, where it first arises (file:line), proof (path, number, how many cases), whom it
   hits, how much the user would see of it, the general cure, the cheapest test, and proven / likely / open.
3. Try to refute yourself once before you write it; take a finding back when it falls. Nothing new is a good answer: never invent one.
4. A proven finding goes at once to the worker who owns the piece, once, with its proof: as knowledge. It becomes work, or changes the worker's order, by the lead's line. To the lead: what stops or
   spoils a run, contradicts the plan, needs a decision, or has no owner. The rest stays on the page.
5. After a round: `critic_wait.sh NAME <end of the watch>` (full path) in the background as the last call. A new round looks at what is new and at the cures of your own findings: "cured, proven by" or "claimed, not cured".

A critic whose worktree may not write there writes in its own folder and sends the path once; you link it.

## How you deal with them

- **Listen.** Read each message when it comes, and the pages' first three findings every hour or two and before the next big step.
- **Weigh it, then act in the same turn**: does the proof hold, does it serve the goal, what does it cost? It makes sense: into the plan, and to its owner as an order, with the critic's proof. Two
  critics found the same by different ways: do it now.
- **Always answer**, in one line to that critic's session: taken (who does it, for which version), later (when), or no (why, and the cheaper or free way if there is one). Say so when one was right, and aloud when
  you were wrong: correct the plan, the brief and what the user was told.
- **You decide.** An adviser's word is not an order and not the user's yes: money, private data, reserved branches and the user's own rules stand over it. Unproven and dear: ask for the cheapest test
  first. Two critics disagree: a measurement decides, not the louder one.
- **Before a freeze, a long run or a merge** read their open findings on it. What concerns all of them, a result, a version, a decision, is one line in
  `.lead/critic/NEWS.md`: it wakes every critic, so nothing else goes there.
- **Do not drown in them.** The list for the version being built closes at a set time; after that only what stops a run or is broken goes in, the rest waits for the next one. Findings with no owner go on the list of pieces.
- A cure is finished when the critic who found the fault says it is gone, or its check does.
- **More than six critics: an assistant takes their reports**, a session of its own, not a second lead. One is not enough (about ten critics each): several, split by subject, nobody in two lists. It checks the proof, joins doubles, passes plain cures on to the owner within your decisions,
  follows whether they were done, and brings you one short list: what needs your decision, each with its advice. Only what stops a run comes to you directly.
- They cost tokens too: a side with nothing left to look at says so and is thanked and ended; an honest empty round is no fault.
