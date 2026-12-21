# Starting, messaging and waiting for workers, per surface

Find out which surface you are on from the tools you have, not from guesses:

| You have | Surface | Workers are |
| --- | --- | --- |
| `start_session`, `list_sessions`, `SendMessage` (desktop app session tools) | Claude desktop app, Code tab | sessions, each in its own worktree |
| `Agent` with `isolation: "worktree"`, `Bash`, no session tools | Claude Code CLI or IDE | background subagents, or extra `claude` processes |
| session tools with `target: "cloud"` allowed | desktop app with cloud access | cloud sessions from a pushed branch |
| no shell, no git (claude.ai chat, a project) | claude.ai | prompts the user pastes into Claude Code |

If a session tool is listed but not loaded, load it first (ToolSearch, `select:<name>`).

## Desktop app

Start one session per task of the wave. The session tool's own description is the authority on its parameters (they
change with the app); what the lead decides:

- initiation: started because the user said so in their own words, otherwise offered as cards they start.
- a fresh context (the brief carries everything); a fork only while this conversation is short and the task leans
  on it.
- its own worktree, based on the lead branch that holds the committed brief.
- prompt: "Open `<brief path>`, follow the common preface, do task X, topic T."; title: the short task name.
- model and effort: ALWAYS set, from the task's class (`lead.py pick <class>`); omitting them inherits the lead's model.
- Write a bold title line and one sentence before each start; mark a chapter before starting several.

After starting:

- The result names each session (`local_...` id, short name). Record it at once: `lead.py add <id> session=local_...
  ...` (or `lead.py started <id> session=...` for a queued one); the tick reads that session's state and last message.
- Check the output style and permission mode the user expects (`get_session`; `set_session_output_style`,
  `set_session_permission_mode` only where the user's settings call for it).
- End the turn. Two event channels wake you (SKILL.md, "Workers reach you"):
  - a worker's `SendMessage` to the lead's address, at once - every brief carries that address;
  - the `<side-sessions-event>` when a session ends a turn, but the app wakes you only when NONE of yours is still
    working; otherwise its note waits for your next turn. The note quotes the first 400 characters only; the tick
    reads the last message (QUESTION / REPORT / IDLE flags). A note is the first part of the report, not proof.
- `SendMessage` with `notify_when_idle: true` is NOT supported for Claude Desktop sessions (2026-12-04: "only supported
  for Claude sessions on this machine in this release"); do not plan on it there.
- Follow-ups: `SendMessage` to the `local_...` id. Find sessions with `list_sessions` `{"linked": true}`.
- Link every session you mention: `[title](#local_<id>)`.
- Never archive a worker's session: after the merge it stays open for the user, who archives it when done.
- A turn started by another session or an automated event cannot start sessions: `lead.py queue <id>` and propose
  the start as a card (the user may click it); the next user turn flushes the queue first (`PENDING STARTS`), after
  `dismiss_task` on each card (skip it when the card was started). A background subagent with `isolation: "worktree"`
  only when no user turn is expected for long: its progress notifications cost the lead a turn each.

## Claude Code CLI or IDE (no session tools)

Option 1, subagents (inside this process):

- `Agent` with `isolation: "worktree"`, `run_in_background: true`, `subagent_type` per task, the brief as prompt.
  You are re-invoked when each finishes; its final message is its report.
- Follow-ups go to the same agent with `SendMessage` to its id.
- Limits: they share this process's context budget for their reports, and they end when the work ends; a long task
  that needs back-and-forth with the user is better as its own session.

Option 2, separate processes (for long tasks):

- Make the worktree yourself: `git worktree add -b feature/<topic> <worktrees dir>/<topic> <lead branch>`.
  In a huge LFS repo prefix `GIT_LFS_SKIP_SMUDGE=1` (no content download per worktree; pull only the paths the task needs).
- Either ask the user to open a terminal there and run `claude` with the task prompt, or run a headless worker in
  the background with Bash (`run_in_background: true`): `claude -p "<prompt>" --output-format json` from the worktree
  directory, with the permission mode the user allows (check `claude --help` for the flags of the installed
  version; never pick a broader permission mode than the user's own).
- You are notified when the background command exits; read its output file and the branch.

## Several machines

- Desktop app: `list_start_targets` lists SSH connections and presets; start a worker there with `target: "ssh"` +
  `host` (or `preset`) and a `cwd` on that machine. Remote Control sessions on other computers show in `ListAgents`;
  message one to run a task on its computer.
- Over Remote Control the desktop app refuses `start_session` for every machine, and `claude -p` fails "Not logged in" on a machine whose CLI never logged in (measured 2026-11-29). Fall back to background Agent arms with `isolation: "worktree"`, one per task, own branch; tell the user in one line: write from the desktop app, or run `claude /login` once per machine, to unlock real sessions.
- A machine with its own lead session (a sub-lead, `machines.md`, "Sub-leads") opens workers there itself: give it a
  backlog of streams by `SendMessage` and record one row per stream; it reports one line per stream end.
- A worker may also drive another machine over `ssh` (builds, cooks, measurements) from its own worktree there.
- One attached device is one global lock across all machines: the lead hands it out ("device go" / "device free")
  and workers run nothing on it without that.
- Builds made elsewhere are copied to the device machine before deploy; the build's manifest names the machine and
  the commit it was built from.

## Cloud sessions

- Only when the user asked for the cloud. The session starts from the pushed lead branch (commit and push the brief
  first) or from the default branch; say which in the brief.
- A cloud session sends no notes back: read its transcript or its pushed branch when the user says it is done.
- It cannot see local-only files (secrets, large content, local tools). Brief it with what exists in the remote.

## claude.ai (no shell, no git)

You can plan and review, not run workers:

1. Build the intake and waves from what the user pastes or a connected source (GitHub connector, uploaded files).
   `scripts/waves.py` runs here if code execution is on.
2. Produce the TASKS file and one ready-to-paste prompt per task (the common preface plus the task block) as a
   document or a file the user downloads.
3. The user starts the workers in Claude Code. They paste each report (or a PR link the connector can read) back
   here; review it with `references/review-merge.md` and answer with the next action.
4. Keep the state as a document the user can see (the shape of `lead.py resume`); update it on every report.

## Questions up, answers down

Workers and sub-leads send every question to the lead's address (`QUESTION FOR THE LEAD: <decision>. Default: <what I
do>`), take the default and go on; never to their user. The lead answers each in the turn it arrives, without asking
the user, for everything it may decide: mechanics, method, order, data hygiene, deletions within `machines.md`'s rules,
installs and dependencies under full delegation (a pip install in a sub-lead's venv included). The answer goes back in
that session: `ANSWER FROM THE LEAD: <decision> (<reason>)`, one line, recorded with `lead.py decide` when it is a decision
the user would want to see.

Reserved for the user (the system rules or the repo name them): sign-ins and passwords, licence or consent words, money,
accounts, an OS privacy grant to the agent's own app, a real person's data leaving its machine, the repo's default branch
where the repo reserves it. These the lead lists once with `lead.py decide` (who asks, on which machine, the exact words
needed) and tells the asker to keep working on what does not depend on it. When the asker STOPS until the user answers
(it will not take a relayed yes, or nothing else is left for it), it is `lead.py ask` instead: the tick flags `USER
FIRST` on every wake and the lead's reply opens with it, the session linked and the exact words to type there, until
`lead.py done ask N`.

### Known limits (2026-12-20)

- **A relay is never the operator's yes.** A permission prompt, an OS privacy grant or consent words on another machine are
  answered there by that machine's user. The sub-lead asks its own user; the main lead lists it once and, when relaying,
  quotes the owner's own words with date and place, never drafts them. A sub-lead that refuses a relayed grant is right.
- **A turn started by another session's message or a timed wake cannot start new sessions.** Answer, then `lead.py queue
  <id>` and propose a card; the next user turn flushes the queue. For work that cannot wait, a background subagent with
  `isolation: "worktree"`, and say so in one line.
- **The auto-mode classifier may refuse a deletion (or another action) the lead approved.** Leave it: do not route around
  it through another command, session or machine. Record it with `lead.py decide` for the user and go on with the rest.
