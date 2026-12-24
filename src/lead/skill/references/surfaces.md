# Starting, messaging and waiting for workers, per surface

## Desktop app (`start_session`, `list_sessions`, `SendMessage`)

- Started when the user said so in their own words, else offered as cards. Fresh context (a fork only from a short conversation); its own
  worktree, from the lead branch that holds the brief.
- Prompt: "Open `<brief path>`, follow the common preface, do task X, topic T."; title: the short task name; model and effort ALWAYS
  (`lead.py pick <class>`).
- Record the `local_...` id at once (`lead.py add` / `started`). Output style and permission mode are set only where the user's settings
  call for it. Then end the turn.
- What wakes you: a worker's `SendMessage`, at once; the turn-end note only when NONE of yours still works, and it is no proof.
- Follow-ups by `SendMessage` to the `local_...` id (`list_sessions` `{"linked": true}`); link every session you mention.
- A turn started by another session, a note or a timer cannot start sessions: `lead.py queue <id>` and a card; the user's next turn flushes
  the queue first, after `dismiss_task` on each card (skip one that was started). Work that cannot wait, or no user turn for long: a
  background subagent with `isolation: "worktree"`, said in one line.

## Other surfaces

- **CLI or IDE, no session tools**: `Agent` with `isolation: "worktree"`, `run_in_background: true`, the brief as prompt; its final message is
  the report, follow-ups by `SendMessage`. A separate `claude` process never gets a broader permission mode than the user's own.
- **Cloud sessions**: only when the user asked. They start from the pushed lead branch or the default branch (say which), send no notes
  back (read the transcript or the pushed branch) and see no local-only files.
- **claude.ai, no shell**: plan and review only; one prompt per task to paste.

## Several machines

- `list_start_targets` lists SSH connections and presets: `target: "ssh"` + `host` (or `preset`) + `cwd`. `ListAgents` shows Remote
  Control sessions.
- Over Remote Control `start_session` is refused for every machine, and `claude -p` says "Not logged in" where the CLI never logged in: use
  background Agent arms with `isolation: "worktree"`, one per task, own branch, in the same turn; one line to the user: write from the
  desktop app, or run `claude /login` once per machine.
- One attached device is one lock across all machines; the lead hands it out. A build made elsewhere names its machine and commit.

## Questions up, answers down

A question stands in the box with its default (`groups.md`), or comes as `QUESTION: ...` when it cannot wait. The lead
answers a message in the turn it arrives, box lines in its round, `ANSWER FROM THE LEAD: <decision> (<reason>)`, for all it may
decide: method, order, deletions within `machines.md`, installs under full delegation (a sub-lead's venv too).

Reserved for the user: sign-ins and passwords, licence or consent words, money, accounts, an OS privacy grant to the agent's own app,
anybody's private data leaving its machine, the default branch where the repo reserves it. Listed once with `lead.py decide` (who asks,
which machine, the exact words); the asker goes on with the rest. It STOPS on it: `lead.py ask`.

- **A relay is never the user's yes.** A permission prompt, a privacy grant or consent words on another machine are answered there by that
  machine's user. When relaying, quote the owner's words with date and place, never draft them; a refusal of the relay is right.
- **The auto-mode classifier may refuse what the lead approved** (a deletion). Leave it: no other command, session or machine around it;
  `lead.py decide`, and go on with the rest.
