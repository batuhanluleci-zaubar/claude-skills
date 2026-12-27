# Starting, waking, handing over

## Desktop app

- **The normal worker** is a `lead:worker` `Agent` (`SKILL.md`, 2). Prompt: "Open `<brief path>`, follow the preface, do task X." It ends with
  your session, so it pushes after each step.
- **A full session** (`start_session`) only when the piece needs the browser, a connector or MCP server (an editor's too), a skill it cannot read as a file, or the user's own talk with it, must outlive your
  session, or runs on another machine. When the user asked for workers in their own words, else as `own_initiative`: a card that does not hold the
  turn (`offer` does). Title, model and effort always; a model or effort above your own is ignored there.
- **A new worktree may start from the default branch, not from yours** (`worktree.baseRef`), an `Agent`'s too: the brief's first step moves it to the base commit.
- A running timer can make the app refuse `start_session`: end it, start, set it again.
- What wakes you: an `Agent`'s end; a session's `SendMessage`; the turn-end note when none of yours works. Neither proves that it is done.
- A turn started by a note, timer or other session cannot start sessions: a background `Agent` takes the next piece; the full session gets none.
  A piece only a full session can do waits.
- A message to a working session is read late. The order changes: `stop_session`, then ONE message that says the interrupt was yours and which orders are void.

## Tools that can open a card

A card holds the turn until clicked; no timer or message gets in (2026-12-25: 3 h 27 min at a `set_session_model`). So only in a turn the user began:
`set_session_model`, `set_session_effort`, `set_session_fast_mode`, `set_session_permission_mode`, `AskUserQuestion`, `request_access`, `request_directory`, `change_directory`,
`archive_session`, `clear_session`, `delete_session`, `stop_session` of a session not yours, `start_session` as `offer`, `set_setting`, `set_remote_control`,
`set_session_connector_enabled`, `set_auto_merge`, `clean_up_worktrees`, `move_to_cloud`, `request_keep_awake`, `request_full_control`, `delete_artifact`. Else write it on the list for the user.

## Elsewhere

- **CLI or IDE**: the `Agent` workers only.
- **Cloud**: only when the user asked. It starts from a pushed branch and sees no local files.
- **Another machine**: `list_start_targets`, then `target: "ssh"`; over Remote Control no session can be started. A job there: `ssh`, detached, with a log.

## Reserved for the user

Sign-ins, passwords, licence or consent words, money, accounts, a privacy grant, private data leaving its machine, the default branch where the repo reserves it. Listed once with the exact
words and the place; the worker goes on with the rest. One that must stop for it stands first in your next reply to the user. A relay is never their yes: the worker
that refuses it is right. The auto-mode classifier refused something: leave it, no way around it.

## Another account goes on

Read `get_usage` at start and every few hours. More used per day than (100 - used) / days left: no new workers.

| Weekly use | You |
| --- | --- |
| the user names a switch, or 90 % | write `.lead/START-HERE.md` new and `.lead/RESUME_PROMPT.md`; start nothing that cannot stop cleanly |
| 95 % | every worker commits, pushes, writes its page and stops; long jobs run detached |
| 97 % | read both files once as the new lead would, send the prompt, end your timers |

`RESUME_PROMPT.md`: the folder to open and a line that proves it is the current version, the pages to read, the first deed, the authority the user gave. The two files name each number once
and the same. No key, password or private picture in them.
