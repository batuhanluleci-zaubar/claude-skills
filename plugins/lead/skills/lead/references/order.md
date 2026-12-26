# The order card, the first view, the proof before a long run

A part nobody was asked for is missing at the end, and the user finds it: their words become a card first, in the turn they say them.

## 1. The start card (you)

`order.py new <name> <kind> "<their words, unchanged>" first=HH:MM data="P1 | <which real items, where, their words that allow it>" look=P2 ...`

- **Kinds and parts**: page (data, function, look, motion, words), film, asset, pipeline, service, document, research, other; all with place (where it
  runs, who signs in), speed, closed (who may see and do what), money (the sum, for what), test. `order.py check` lists what has no owner.
- An empty part is `none: <why>`, told to the user in a line; never real data, never the tester. **The tester made none of it.** Look and function have
  two owners. `invented` data only with `because ...`, and then it stands on the screen.
- **first**: the minute of the first view (default: 45 minutes), told in the same reply with the address, and with the example each quality word is measured against. From the first minute the address
  (`.lead/orders/<name>.html`) tells the truth: "not ready, next at ...".
- **Side by side**: all parts start in the same turn: look and motion on a mock-up, the tester on the list of controls. `later: X waits for Y: why`; "first it
  must work" is no why. Agree the seams first (names, shared parts, data form).
- Later words of the user: `order.py say <name> "..."`. Every brief says `Order: <name>`. One session and nothing to open: no card.

## 2. The head's first ten minutes (no group: the owner of the first part)

- **Pass marks.** Each quality word ("very good", "like <product>", "fast", "simple", "without faults"):
  `- "<word>": <part> | against <the example by NAME: title, address> | <a command or a count> | <by whom, not the maker> | fails when <number>`.
  "Very good look": the same screen beside the example, 5 readers who do not know which is which, fails under 4 of 5. "Fast": seconds on their device;
  said of the delivery: a clock time. "Without faults": the list of all controls, fails at one open. The user named no example: write the best known one, tell
  them which; "one I will choose" is an empty line. "12 of 12 tasks done" says nothing about "beautiful".
- **Three sentences the user may say in the first minute.** The tester answers them. **Three ways it can stop late.** They go into the preflight.
- `order.py check <name> full` is then complete.

## 3. Show

`order.py proof <name>` gives the tester the form: build, how opened (their address, device, sign-in), controls n of m, real data seen, what works, what
does not yet, the three answers, and what a fresh reader (a subagent with the user's words and the address, no brief) will complain about first, five
things if there are five. What it looks like a `read` subagent says, not you.

`order.py show <name>` is ready only with a full card and a proof of THIS build by the tester. Then send the address, with "not yet" and the complaints
in the same message, worst first; cure what can be cured now. Not ready at the promised minute: tell the new one, `show <name> next=HH:MM`. A green gate does not
replace it: it says that it works, not that it is what they asked for.

**The user names a fault**: it is a sample. In that turn: which part should have found it, which OTHER open cards have the same gap; open the work for all of
them, tell the user which. Then the cause: a part without an owner, a word without a mark, no proof.

## 4. Before a run over ten minutes

`order.py preflight <run>` writes a form (source, inputs, start command, the real use's command, what differs and why, switches wanted, the command that
prints the effective ones, commit, kept stages, late checks) and refuses: a switch, a value of the record (`want: HEIGHT=170`, with an `effective:` command that prints HEIGHT from the input) or a commit that is not the wanted one; a stage kept from another
commit; an input made from another file or from nobody knows what; a start that is not the real one without a reason; a check of the last steps (words of consent, date form,
names, lists, free disk) that fails now on the real strings. A step that makes an input records it: `order.py made <output> <source> <commit>`. What the run fell back to it writes at once
(`order.py fell`); its last step, `order.py end <run>`, prints it: such a result is not the wanted one. A queue
script asks `order.py token <run>` before it starts the job. No check of a late step can run dry: `late: none: <why>`, and tell the user the risk.

## 5. Before you ask the user

- Words they must type or say went through the check that reads them; a link was opened the way they will.
- A key, account or setting: first how their existing product does it; often a signed-in page needs none.
- An amount (money, gigabytes, hours) is the sum of a list with what each item is for, never a round figure.
- A new page, list or tool: first whether they already have the place where it belongs.
