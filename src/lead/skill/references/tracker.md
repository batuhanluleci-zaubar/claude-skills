# The tracker: kept current as part of leading

The user and the team read the work there; the user never has to say "update the tasks". Through the project's tracker skill or connector.

- `lead.py tracker <project id>` once, with the project the user or the profile names. From then on the tick flags `TRACKER` for an open
  row without a task, a running task without a fresh comment, and a closed row whose task is open.
- **New work: its task in the turn of the brief**, `lead.py add ID ... tracker=<gid>`; look first for one that means the same. Also a
  second task, a fault that gets an owner. Not a question or a retry (`tracker=none`). Rows never share a task.
- **One comment a day per task that changed**, and one when the tick flags it: result with its number, machine, `measured` or `estimate`,
  commit, blocker or ETA (clock times from `date`); then `lead.py tracked ID`.
- **The row closes** (gate passed and merged, or the result delivered and checked): one comment with the number, `completed`,
  `lead.py tracked ID closed`, in that turn. Never on a worker's report alone. Dropped: say why, then complete it, or leave it if the
  user opened it.
- **May create**: tasks for the run's own work, in the project the user or the profile named; a unit under a milestone is a standalone
  task and the milestone's dependency, its fields copied from the nearest sibling. In a project other people plan in: the titles in one
  list, asked once (autonomous: one `lead.py decide`).
- **Never**: deleting a task, changing other people's tasks, assigning a person who did not ask, private data, pictures of people, keys or
  local paths with names.
