# The tracker (Asana or another): kept current as part of leading

The user and the team read the work there; a result only in the chat is not reported. The user never has to say "update the tasks".
Through the `asana` skill / connector when the project uses Asana.

- `lead.py tracker <project id>` once, with the project the user or the profile names; then the tick flags every open row without a task
  and every closed row whose task is open.
- **New work -> its task first**, in the turn of the brief: look for one that means the same, else create it, then
  `lead.py add ID ... tracker=<gid>`. Also: a second task for a worker, a fault that gets an owner, an order of the user in chat, a
  follow-up that will be done. Not a question, a status call or a retry (`tracker=none`). One task per piece with a result of its own;
  rows never share one. Title: what will be true. Notes: what done looks like, one to three lines, and its row.
- **Every wake that changed a task's state**: ONE comment in that turn with the result and its number, the machine, `measured` or `estimate`,
  the commit (short sha, branch), the blocker if any; then `lead.py tracked ID`. No running task goes two hours without one (step, ETA).
- **The row closes** (gate passed and merged, or the result delivered and checked): one comment with the number, `completed`, `lead.py tracked ID
  closed`, in that turn. Never on a worker's report alone. Dropped: one comment why, then completed, or left if the user opened it.
- A parent closes when its subtasks are closed and its own condition holds; one found wrongly closed is opened again, with the reason. A
  moved date is changed on the task, old and new in the comment. The section follows the row's state.
- Work under a task is its **subtask**. Work for a milestone is a **standalone task added as the milestone's dependency**, never its subtask.
- Every two hours compare the project's open tasks with `lead.py show`: work without a task, done but open, dates in the past.

**What the lead may create**: in the project the user or the profile named, tasks and subtasks for the run's own work, without asking. In a
project other people plan in: propose the titles in one list and ask once (autonomous: `lead.py decide`). Never: deleting a task, changing
other people's tasks, assigning a person who did not ask, private data, pictures of people, keys or local paths with names.

**Fields**: copy projects and fields (sprint, priority, due) from the nearest sibling in the same milestone; never guess an id. Clock times
come from `date`. Asana `html_text` takes only its allowed elements, well-formed, no `<br/>`: one stray tag and the comment shows its
tags; use `<ul>` / `<ol>` or plain `text`.
