# The tracker (Asana or another): kept current as part of leading

The tracker is where the user and the team read the work. A result only in the chat or a ledger is not reported.
Through the `asana` skill / connector when the project uses Asana.

## Intake: every row linked

- Every task row carries its tracker task: `lead.py add ID ... tracker=<gid>` (Asana: the task's gid).
- A task with no tracker task yet: propose it under "New tasks" below; the row gets `tracker=` once it exists.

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

## New tasks are the user's decision

- Creating a task or subtask is the user's call. Propose the titles in **one list** and ask once; create on the yes.
- Autonomous mode does not grant it: the list becomes `lead.py decide` and waits.
- Exception: a task the user asked for by name is created without asking.

## Fields

- A new task copies a reference task's projects and fields: sprint board, project field, sprint, priority, due.
- Pick the reference as the nearest sibling in the same milestone.
- The `asana` skill knows the field ids: read them from the reference, never guess.

## Section and state

- The section follows the row's state: planned / running / reported / gated / merged / parked, mapped onto the
  board's sections.
- `completed` only on a passed gate or the user's word, never on a worker's report alone.

## Clock times

Run `date` before writing any clock time ("started 14:05", "ETA 15:30") into a comment: a summary's or a worker's clock
is not the machine's.

Asana `html_text`: only the allowed elements, well-formed, no `<br/>` - one stray tag and the whole comment is
stored as escaped text that shows its tags. Use `<ul>`/`<ol>` for line breaks, or plain `text`.
