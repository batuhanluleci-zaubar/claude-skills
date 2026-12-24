# Starting, messaging and waiting for workers, per surface

| You have | Surface | Workers are |
| --- | --- | --- |
| `start_session`, `list_sessions`, `SendMessage` | Claude desktop app, Code tab | sessions, each in its own worktree |
| `Agent` with `isolation: "worktree"`, `Bash`, no session tools | Claude Code CLI or IDE | background subagents, or extra `claude` processes |
| session tools with `target: "cloud"` allowed | desktop app with cloud access | cloud sessions from a pushed branch |
| no shell, no git | claude.ai | prompts the user pastes into Claude Code |

A session tool that is listed but not loaded: load it first (ToolSearch, `select:<name>`).

## Desktop app

One session per task of the wave; the tool's own description is the authority on its parameters. The lead decides:

- initiation: started when the user said so in their own words, else offered as cards. Fresh context (the brief carries everything);
  a fork only while this conversation is short and the task leans on it. Its own worktree, from the lead branch that holds the brief.
- prompt: "Open `<brief path>`, follow the common preface, do task X, topic T."; title: the short task name; model and effort ALWAYS
  (`lead.py pick <class>`; left out, it inherits the lead's). A bold title line and one sentence before each start.
- Record the `local_...` id at once (`lead.py add` / `started`). Check output style and permission mode (`get_session`), set them only where
  the user's settings call for it. Then end the turn.
- What wakes you: a worker's `SendMessage`, at once; the turn-end note (`<side-sessions-event>`) only when NONE of yours still works, and
  it quotes 400 characters: it is not proof. `notify_when_idle` is not supported for desktop sessions (2026-12-04).
- Follow-ups by `SendMessage` to the `local_...` id (`list_sessions` `{"linked": true}`); link every session you mention.
- A turn started by another session, a note or a timer cannot start sessions: `lead.py queue <id>` and a card; the user's next turn flushes
  the queue first, after `dismiss_task` on each card (skip one that was started). Work that cannot wait, or no user turn for long: a
  background subagent with `isolation: "worktree"`, said in one line.

## Claude Code CLI or IDE (no session tools)

- Subagents: `Agent` with `isolation: "worktree"`, `run_in_background: true`, the brief as prompt. The final message is the report; follow-ups
  by `SendMessage` to the same agent. They share this process's context for their reports.
- Separate processes for long tasks: `git worktree add -b feature/<topic> <dir>/<topic> <lead branch>` (huge LFS repo: prefix
  `GIT_LFS_SKIP_SMUDGE=1`), then the user opens `claude` there, or `claude -p "<prompt>" --output-format json` with `run_in_background`, never
  with a broader permission mode than the user's own.

## Several machines

- `list_start_targets` lists SSH connections and presets: `target: "ssh"` + `host` (or `preset`) and a `cwd` there. Remote Control sessions on
  other computers show in `ListAgents`.
- Over Remote Control `start_session` is refused for every machine, and `claude -p` says "Not logged in" where the CLI never logged in: use
  background Agent arms with `isolation: "worktree"`, one per task, own branch, in the same turn; one line to the user: write from the
  desktop app, or run `claude /login` once per machine.
- A machine with its own lead gets streams, not sessions (`machines.md`, "Sub-leads").
- One attached device is one lock across all machines; the lead hands it out. Builds made elsewhere are copied to the device machine; the
  manifest names machine and commit.

## Cloud sessions

Only when the user asked. They start from the pushed lead branch or the default branch (say which), send no notes back (read the
transcript or the pushed branch) and see no local-only files.

## claude.ai (no shell, no git)

Plan and review only: intake and waves from what the user pastes (`waves.py` where code execution is on), the TASKS file and one
ready-to-paste prompt per task as a download; reports come back here and are reviewed with `review-merge.md`. The state is a document the
user can see.

## Questions up, answers down

Workers write a question with its default into the box, take the default and go on (`groups.md`); a sub-lead on another machine, and a worker that cannot
wait, send `QUESTION FOR THE LEAD: ... Default: ...`. The lead answers a message in the turn it arrives, box lines in its round:
`ANSWER FROM THE LEAD: <decision> (<reason>)`, for everything it may decide: mechanics, method, order, data
hygiene, deletions within `machines.md`, installs under full delegation (a pip install in a sub-lead's venv too).

Reserved for the user: sign-ins and passwords, licence or consent words, money, accounts, an OS privacy grant to the agent's own app, a
real person's data leaving its machine, the default branch where the repo reserves it. Listed once with `lead.py decide` (who asks,
which machine, the exact words); the asker goes on with the rest. It STOPS on it: `lead.py ask`, first in every reply until answered.

- **A relay is never the user's yes.** A permission prompt, a privacy grant or consent words on another machine are answered there by that
  machine's user. When relaying, quote the owner's words with date and place, never draft them; a refusal of the relay is right.
- **The auto-mode classifier may refuse what the lead approved** (a deletion). Leave it: no other command, session or machine around it;
  `lead.py decide`, and go on with the rest.
