# Before a long run, and the order card

## 1. Smoke, then preflight: a run over ten minutes

`order.py preflight <run>` writes the form `.lead/runs/<run>.run`. Fill it, then `order.py smoke <run>`, then `order.py preflight <run>` again.

- **Smoke** runs three commands on the computer named in `on:`, five minutes each at most, all three even when one fails, so that one round shows every stop:
  `smoke first:` the run's first readings with the real inputs; `smoke again:` a second start of the same input (what does the first one leave behind?);
  `smoke risky:` the late step most likely to stop the run, on a clone. They work on copies, spend nothing without the user's yes, and change no input.
  `none: <why>` only when the run has no such step; "no time" is no why. The first readings are never none. Preflight prints what was not tried: the user hears it.
- **The run is on another computer**: only the smoke lines go there by themselves. `effective:`, `late:`, `commit:` and the inputs are read where `order.py` runs: run it on that computer, in the run's checkout, with `on: here`.
- Its record holds for these inputs, switches, commands and this commit, 12 hours. A cure is a new commit: smoke again, it takes minutes.
- A fault in the smoke is a stop: two workers (`broken.md`, 6); a refusal is not.
- **Preflight refuses**: no smoke record; a switch, a value (`want: HEIGHT=170`, with an `effective:` command that prints HEIGHT from the input) or a commit
  that is not the wanted one; a stage kept from another commit; an input made from another file or from nobody knows what; a start that is not the real one
  without a reason; a `late:` check (consent words, date form, names, lists, free disk) that fails now on the real strings.
- Every value of the case's record is a `want:` line, else only files are compared.
- An input-making step records it: `order.py made <output> <source> <commit>`. The launcher or queue asks `order.py token <run>` before it starts the job.
- What the run fell back to it writes at once (`order.py fell`); its last step, `order.py end <run>`, prints it: such a result is not the wanted one.

## 2. The order card: optional

Worth it when the user will open a page and two or more build it: a part nobody was asked for is found missing by the user. It holds back no first run.

`order.py new <name> <kind> "<their words, unchanged>" first=HH:MM data="P1 | <which real items, where, their words that allow it>" look=P2 test=P4 ...`

- `order.py check <name>` lists the parts without an owner; an empty part is `none: <why>`. The tester made none of it. Real data only where the user's
  words allow it; invented data says so on the screen.
- Each quality word ("very good", "fast") gets a mark that can fail: against which named example, by which command or count, by whom.
- The user's later words: `order.py say <name> "..."`.
- `order.py proof <name>` is the tester's form; `order.py show <name>` says ready only with a proof of THIS build. Send the address with what does not work
  yet, worst first. Not ready at the promised minute: tell the new one.

**The user names a fault**: it is a sample. Look for the same gap in the other parts in that turn, tell the user which, then the cause.

## 3. Before you ask the user

- Words they must type or say went through the check that reads them; a link was opened the way they will.
- A key, account or setting: first how their existing product does it; often a signed-in page needs none.
- An amount (money, gigabytes, hours) is the sum of a list with what each item is for, never a round figure.
- A new page, list or tool: first whether they already have the place where it belongs.
