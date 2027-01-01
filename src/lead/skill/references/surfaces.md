# Starting, waking, handing over

## Desktop app

- `start_session` when the user asked for workers in their own words, else as `own_initiative`: a card that does not hold the turn (`offer` does). A model
  or effort above your own is ignored there: for that an `Agent` with `model`. Fresh context, own worktree, title, model and effort always. Prompt: "Open `<brief
  path>`, follow the preface, do task X." Write the `local_...` id into the worker table at once.
- **Start from the right commit**: `start_session` takes `source_branch=<local branch>`. A subagent with `isolation: "worktree"` starts from the remote's default branch unless `worktree.baseRef`
  is `"head"` (your local HEAD). Either way the brief's first step checks the base.
- Seen in the app, 2026-12: a running timer can make the app refuse `start_session`: end it, start, set it again.
- What wakes you: `listen.py`; a worker's `SendMessage`; the turn-end note when none of yours still works. `SendMessage` with `notify_when_idle: true` gives one notice when a local session goes
  idle: a backup. None of them proves that it is done.
- A turn started by a note, timer or other session may be refused a start (seen 2026-12): propose with `own_initiative`, or a background subagent in its own worktree when it cannot wait.
- A message to a working session is read after its current tool call, at the latest at the end of its turn. Only when the running step itself is wrong: `stop_session`, then ONE message that says the interrupt
  was yours and which orders are void.

## Tools that can open a card

A card holds the turn until clicked; no timer or message gets in (2026-12-25: 3 h 27 min at a `set_session_model`). So only in a turn the user began:
`set_session_fast_mode`, `AskUserQuestion`, `request_access`, `request_directory`, `change_directory`,
`archive_session`, `clear_session`, `delete_session`, `stop_session` of a session not yours, `start_session` as `offer`, `set_setting`, `set_remote_control`,
`set_session_connector_enabled`, `set_auto_merge`, `clean_up_worktrees`, `move_to_cloud`, `request_keep_awake`, `request_full_control`, `delete_artifact`. Else write it on the list for the user.
Model, effort or permission mode of a session YOU started, at or below your own, usually opens none; above it always does.

## Elsewhere

- **CLI or IDE**: `Agent` with `isolation: "worktree"` and `run_in_background: true`, the brief as prompt; always pass `isolation`, else it writes in YOUR checkout. Its work must be pushed: it ends with your
  session. What must outlive it: `claude --bg`, seen in `claude agents`.
- **Cloud**: only when the user asked. It starts from a pushed branch and sees no local files.
- **Another machine**: `list_start_targets`, then `target: "ssh"`; over Remote Control no session can be started. A job there: `ssh`, detached, with a log.

## Reserved for the user

Sign-ins, passwords, licence or consent words, money, accounts, a privacy grant, private data leaving its machine, the default branch where the repo reserves it. Listed once with the exact
words and the place; the worker goes on with the rest. One that must stop for it stands first in your next reply to the user. A relay is never their yes: the worker
that refuses it is right. A leave they gave in writing is quoted word for word with its place: that is no relay, but it never covers passwords, sign-ins, consent words or permission prompts. The auto-mode classifier refused something: leave it, no way around it.

## Another account goes on

Read `get_usage` at start and every few hours. More used per day than (100 - used) / days left: no new workers.

| Weekly use | You |
| --- | --- |
| the user names a switch, or 90 % | write `.lead/START-HERE.md` new and `.lead/RESUME_PROMPT.md`; start nothing that cannot stop cleanly |
| 95 % | every worker commits, pushes, writes its page and stops; long jobs run detached |
| 97 % | read both files once as the new lead would, send the prompt, end your timers |

`RESUME_PROMPT.md`: the folder to open and a line that proves it is the current version, the pages to read, the first deed, the authority the user gave. The two files name each number once
and the same. No key, password or private picture in them.
