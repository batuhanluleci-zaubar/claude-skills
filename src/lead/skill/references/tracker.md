# The tracker (Asana or another): kept current as part of leading

The tracker is where the user and the team read the work. A result only in the chat or a ledger is not reported.
Through the `asana` skill / connector when the project uses Asana.

The lead keeps it unasked: the user never has to say "update the tasks". A task is created when the work is opened,
commented while it runs, and completed when it is done, each in the turn it happens.

## Set up and intake: every piece of work has its task

- `lead.py tracker <project id>` once, with the project the user or the repo's profile names. From then on the tick flags
  every open row without a task and every closed row whose task is still open.
- **New work -> its task first**, in the same turn as the brief: look for an existing task that means the same (by name, in
  that project), else create one; then `lead.py add ID ... tracker=<gid>`. New work is also: a second task for a worker, a
  fault that gets an owner, an order of the user in chat, a follow-up that will be done. One task per piece with a result of
  its own; a question, a status call or a retry is none.
- A task says in its notes what done looks like, in one to three lines, and the row it belongs to. Title: what will be true.
- Part of a bigger task: a subtask of it. Several rows never share one task; the parent gets the summary.
- A row that is no work of its own: `tracker=none`.

## Every wake: comment in the same turn

After the rulings of a wake, each task whose state changed gets ONE comment on its tracker task, in that turn:

- the result with its number;
- the machine;
- the label `measured` or `estimate`;
- the commit (short sha, branch);
- the blocker, if any.

Then `lead.py tracked ID`.

No running task goes two hours without a comment: the tick flags `! ... TRACKER <n>m without a comment on <gid>` (from
`tracked`, else from the start; `TRACKER_MIN`, default 120). Act on it like any flag: comment what is true now
(running, step, ETA), then `tracked`.

## Where work goes

- Work units under a task are **subtasks of that task**, never subtasks of a milestone.
- Work for a milestone is a **standalone task added as the milestone's dependency** (dependency / "blocked by").

## What the lead may create

- In the project the user or the profile named: tasks and subtasks for the run's own work, without asking.
- In a project other people plan in, and the user did not name for this run: propose the titles in one list and ask once;
  in autonomous mode the list becomes `lead.py decide`.
- Never: deleting a task, changing other people's tasks, assigning work to a person who did not ask for it, private data,
  pictures of people, keys or local paths with names in a task.

## Fields

- A new task copies a reference task's projects and fields: sprint board, project field, sprint, priority, due.
- Pick the reference as the nearest sibling in the same milestone.
- The `asana` skill knows the field ids: read them from the reference, never guess.

## Section and state

- The section follows the row's state: planned / running / reported / gated / merged / parked, mapped onto the
  board's sections.
- **Completed in the same turn the row closes**: gate passed and merged, or the result delivered and checked. One comment with
  the result and its number, `completed`, then `lead.py tracked ID closed`. Never on a worker's report alone.
- Dropped work: one comment why, then completed as "dropped" or left to the user if he opened it; `tracked ID closed` too.
- A parent closes when all its subtasks are closed and its own condition holds; a task found wrongly closed is opened again,
  with the reason.
- A date that moved is changed on the task, with old and new date in the comment.

## Every two hours: compare

Read the project's open tasks once (names, `completed`, due) against `lead.py show`: work that runs without a task, tasks done but
open, dates in the past. Correct them in that turn.

## Clock times

Run `date` before writing any clock time ("started 14:05", "ETA 15:30") into a comment: a summary's or a worker's clock
is not the machine's.

Asana `html_text`: only the allowed elements, well-formed, no `<br/>` - one stray tag and the whole comment is
stored as escaped text that shows its tags. Use `<ul>`/`<ol>` for line breaks, or plain `text`.
