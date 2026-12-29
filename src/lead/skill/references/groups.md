# Wakes, box, lists, claims

**One channel for one news.** In the desktop app a worker's last message, which the app's note brings you, is the news: no `put` and no `SendMessage` with the same words. (`next` writes its line by itself; it wakes nobody.) The box is for a
block that cannot wait for the end of the turn, for terminal sessions and for other machines.

**At a wake** act on the `!` lines of `idle.py` and `box.sh`:

- `! IDLE`: a piece in this turn, or close it. A finished worker or a critic: its worktree's full name and `box:<its box name>` into `.lead/idle-ignore`; then neither script names it again.
- `! FULL`: its piece is done: `box.sh to NAME LEAD "FULL"`, a fresh session goes on. In the middle of a piece it finishes first. Without a `FULL`, a worker whose next piece lies in the same files goes on. You too: hand over at the
  user's next turn.
- `! LIST`, `! EMPTY`: only while pieces are left.
- A watcher ends on result, fault or deadline.

## The box

`scripts/box.sh`, over `ssh` from another machine.

| Command | What it does |
| --- | --- |
| `put NAME "<true now, with its number> \| <next step> \| needs: nothing / yes to X"` | the report, at most 250 characters; prints changed rules and NAME's unread lines |
| `to NAME ME "<line>"` | to a colleague, or your answer to a worker; read at its next `put`, or with `mine NAME` |
| `news "<rule, and its file>"` | a rule for everybody, once, never a message to each |
| `add GROUP "<piece> \| <mark>"` / `next GROUP NAME "<what is finished>"` | the list of free pieces: closes the piece NAME took last and takes the next in one step. A fresh session under the same NAME first calls `next GROUP NAME "<what the old one finished>"` |
| `wait NAME` | in the background before a worker ends its turn on somebody's word: the answer, or after 20 minutes "do your default" |
| (nothing) | what is new since your last look; names once those who do not read |

- **A line needs an answer only when it asks for one.** All at your next look.
- **A message** wakes its reader and makes it read its whole conversation, after an hour's pause at up to 40 times the price: only when something breaks, one stands still without a default, or one has been idle under an hour; idle longer, replace it.
- **No answer is a yes** to the worker's own default. Never for money, deleting, privacy, a merge, another's outputs, or what the user or the repo reserved.
- **The list** is ranked, most cases first, each line with its pass mark. Empty: the worker takes the step its last result asks for, else it stops its jobs and ends.
- **What only one may use**: `claim.sh run <thing> -- <command>` holds it while the command lives; taken: it says by whom. A quiet hour: `claim.sh hold <machine>
  until=HH:MM "<why>"`. Never remove another's claim by hand.
- **Machines**: `look.sh local <host> <pc>:win` once, then `look.sh`: load, memory, disks, GPU, the busiest jobs.

**More than eight workers**, if the user wants it: groups of 4 to 6 by subject, each with a head who works too, decides inside it, and writes one line for it. You read the heads.
Every hour: finished pieces. Fewer than with half the crew: halve it.
