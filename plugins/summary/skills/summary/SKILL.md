---
name: summary
description: "Status summary of everything in flight: one row per tracker task (Asana) with its state and next step, what closed today, the risks with numbers, and what waits on the user. Use for 'summary yap', 'nasıl gidiyor', 'taskler ne durumda', 'status', 'where are we', in a lead session or any session that has a tracker or running work. · v2026-12-26 01:54"
---

# Summary: where everything stands, in one screen

The user asks "how is it going" many times a day. Answer it the same way every time: one screen, their tasks in their
order, exact numbers, bad news first. This skill reads; it changes nothing (no tracker write, no worker message, no job).

Arguments: none = the full summary. `short` = the verdict line plus three bullets. `asana` (or `tracker`) = tasks and
subtasks only. `risks` = the risk list only. Any other word = that one task in depth (its subtasks, last numbers, next step).

## 1. Gather, once, in one parallel block

Read only what is not already in this conversation from the last 15 minutes; reuse the rest and say so.

- **Clock:** `date '+%Y-%m-%d %H:%M'`. Every time in the summary comes from it or from a log line, never from memory.
- **Lead state**, if `<main checkout>/.lead/START-HERE.md` exists: that page (worker table, limits, what is open), then the lead skill's
  `scripts/box.sh peek` (the workers' new lines, nothing is marked read) and `scripts/idle.py`. The lead skill's directory is
  the newest `~/.claude/plugins/cache/zaubar-skills/lead/*/skills/lead`.
- **Tracker**, if a connector is there (Asana: the milestone or project the repo's lead profile or `.lead` rows name):
  each task with `completed`, its subtasks with `completed`, and the newest comment's date. Without a connector, list
  the tasks from the lead rows and write "tracker not read" in the summary.
- **Running jobs**, only for a job whose last known state is older than 15 minutes: one command per machine (its done
  line in the log, `screen -ls`, the trainer's `pgrep -fl`). Never an image, never a whole log.
- **Git**, only when a merge is part of the status: `git log --oneline -1 origin/<shared branch>`.

No connector, no lead state and no running work: summarise this conversation's own task list and say that is the source.

## 2. Write it

In the user's language, in the repo's output style. Files, branch names, commands and numbers stay as they are.

1. **Verdict line.** One sentence: what is on track, what is not. If something failed or slipped, that comes first.
2. **Task table**, one row per tracker task, in the order the user gave them (else the tracker's): `Task | State | Next
   step`. State is a few words with the deciding number ("capture done, 200/200 frames"); next step names the machine
   or the person it waits on.
3. **Closed since the last summary** (or today): subtasks and tasks completed, one line.
4. **Risks**, at most four bullets, each with its number and what it delays ("mini slot ends ~18:45, clip moves to
   ~19:15").
5. **Waiting on you**: only decisions and hands that are really the user's (money, accounts, deleting on another
   machine, wearing a device, a reboot). One line each, with the recommendation. Leave the section out when empty.

Rules that keep it honest:

- A number carries its machine and tool on first use, and `estimate` when it was not measured. An earlier estimate of
  yours that moved is said plainly: old value, new value, why.
- A state read just now and a state taken from the conversation are different: mark the second ("from my record").
- A worker's report is a claim; say "reported" until its artefact was read.
- Explain an internal name once in plain words on first use ("the K4 capture: four key poses per frame"); do not
  assume the user remembers a label coined mid-session.
- No tracker ids, session ids or commit hashes in the table; one commit hash at most, where a merge is the news.
- The whole summary fits one screen (about 25 lines). `short` fits five.

## 3. After it

If the tracker is stale against what you just wrote (a finished subtask still open, no comment on a task whose state
changed), say so in one line and offer to bring it up to date; do it only on a yes, or at once when this session is the
lead (keeping the tracker current is the lead's job, creating a task is still the user's yes).
