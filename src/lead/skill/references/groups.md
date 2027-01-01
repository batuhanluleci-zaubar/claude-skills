# Box, lists, claims

`scripts/box.sh`, over `ssh` from another machine.

| Command | What it does |
| --- | --- |
| `put NAME "<true now, with its number> \| <next step> \| needs: nothing / yes to X"` | the report, at most 250 characters; prints changed rules and NAME's unread lines |
| `to NAME ME "<line>"` | to a colleague, or your answer to a worker; read at its next `put`, or with `mine NAME` |
| `news "<rule, and its file>"` | a rule for everybody, once, never a message to each |
| `add GROUP "<piece> \| <mark>"` / `next GROUP NAME "<what is finished>"` | the list of free pieces: closes the piece NAME took last and takes the next in one step. A fresh session under the same NAME first calls `next GROUP NAME "<what the old one finished>"` |
| `wait NAME` | only for something reserved or a fact a colleague holds, and only with no other piece: the answer, or after 15 minutes "do your default" |
| (nothing) | what is new since your last look; names those who do not read |

- **A `put` is an event.** It begins with its word: `BLOCKED`, `FREE` and `FAULT` wake the lead at once, as does `needs: yes to X`; `DONE` and progress come within 5 minutes, together. `until=HH:MM` in the line says how long
  a job is waited for: until then the worker does not count as silent. An answer only when the line asks for one. One channel for one news.
- **A message** wakes its reader and makes it read its whole conversation, once its cache has expired (1 hour; subagents 5 minutes) at up to 40 times the price: only when something breaks, one stands still without a default, or one has been idle under an hour; idle longer, replace it.
- **No answer is a yes** to the worker's own default. Never for money, deleting, privacy, a merge, another's outputs, or what the user or the repo reserved.
- **The list** is ranked: the user's first goal, then most cases; each line has its pass mark. Empty: the worker takes the step its last result asks for, if it serves a goal that may run now, else it puts `FREE`.
- **What only one may use**: `claim.sh run <thing> -- <command>` holds it while the command lives; taken: it says by whom. A quiet hour: `claim.sh hold <machine>
  until=HH:MM "<why>"`. Never remove another's claim by hand.
- **Machines**: `look.sh local <host> <pc>:win` once, then `look.sh`: load, memory, disks, GPU, the busiest jobs.

**More than eight workers**, if the user wants it: groups of 4 to 6 by subject, each with a head, a worker who also decides inside it and writes one line for it. You read the heads.
Each hour: fewer finished pieces than with half the crew: halve it.
