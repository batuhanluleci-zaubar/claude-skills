# Set up, intake, waves

## Set up (once per repo, once per batch)

1. Read `CLAUDE.md`, `README.md`, `.claude/lead-profile.md` and memory. No profile: derive one (CI config, build files, README) and offer to
   save it (`profile-template.md`). No "Skills for this project" in it: make it now (`lead.py skills`).
2. List the machines before any plan (`machines.md`). Never write "not available here" into a brief before that.
3. `scripts/preflight.sh [--hosts h1,h2]`: a dirty main checkout or `MERGE_HEAD` (another lead; never touch it), open worktrees and
   branches, disk, cores, memory, API budget.
4. `scripts/lead.py init --lead "<your ListAgents name>" --budget-usd <USD per day> --cap <building workers> [--risk "<globs>"]`; an existing
   `.lead/` prints the state: you are resuming (`state.md`). Then `lead.py machines local <host> <pc>:win`, `disk`, `tracker <project>`.

## Intake: one row per task

Id, one-line goal, owning doc, paths it will touch (grep, do not guess), what it needs from another task, size (S, M, L), cost (`docs`,
`research`, `build`, `device`, `paid`), class (`read`, `docs`, `code`, `multi`, `design`), user decision yes or no.

- Read the code first: part of a request often exists. Shrink the task to the gap. Split a task over two unrelated areas; merge two that
  edit the same few files.
- A change of direction (language, framework, dependency, licence, architecture) is a docs-only task ending in a decision record
  "Proposed"; dependents wait or assume the current direction and say so.
- User decisions in one list (`lead.py decide`); decide the rest and write the reason in the brief.
- **Results before tasks**: what will the user open at the end? Each result, its kind and an owner for each of its roles, each quality word with its
  pass mark: `roles.md`, before the rows.
- Your own model (`set_session_model`, else ask the user): strongest to plan, opus/medium to lead, sonnet/medium to watch long runs.
- Budget: API-list dollars per day from the sessions' transcripts (`lead.py budget` per row); warns at 80 %, stops new starts at 100 %.

## Unit

| Shape | Unit |
| --- | --- |
| A few tool calls, or a small fix outside every worker's scope | yourself, now |
| A piece of one task: reading, research, a check, a visual verdict | subagent, cheapest fitting model |
| A task ending in its own reviewed branch | worker session in its own worktree |
| The same while sessions cannot start | queue it; a long wait: background subagent, `isolation: "worktree"`, same brief, one per arm |
| The user asked for the cloud | cloud session from the pushed lead branch |
| A large fan-out the user opted into | the Workflow tool |

Never one session for all tasks, never one per task without the wave plan. Inside a worker's scope a fix goes back to that worker.

## Waves (`scripts/waves.py tasks.json`)

1. Conflict: overlapping paths or a hot spot (lockfiles, generated code, registries, migrations, CI config) go to different waves.
2. Dependency: a task waits for what it needs, or starts from the dependency's reviewed branch and merges the default branch in later.
3. Critical path first, then L before S. Two to four reviewed branches per integration branch, gated while the rest work on. Prove a fix
   on the failing jobs, then gate in full.
4. One message: the table (task, wave, depends on, touches, unit, model/effort, machine) and the decision list.

## Speed

- Every ready task and every role (`roles.md`) starts in the same turn, as MANY workers (5 to 10 when capacity allows), each in its own worktree and branch, never
  queued behind one worker. "Fast" means widen first. Huge LFS repo: `GIT_LFS_SKIP_SMUDGE=1 git worktree add`.
- Arms that need the one device or GPU are proven without it first and queue by its capacity (`lead.py lock <name> owner=<id>
  until=HH:MM`); the rest start at once; one integrated pass at the end.
- Workers prove their branch with the local precheck; CI runs once per integration batch.
- Every order carries a hard `eta=`; every investigation a timebox (root-cause hunt: 30 to 45 min). First ask "does the root cause change
  the fix?"; if not, ship the fix.
- Main goal at risk: cut the optional tracks. Exploratory variants get a fixed count; a measurable choice is the lead's, not a table for the user.
