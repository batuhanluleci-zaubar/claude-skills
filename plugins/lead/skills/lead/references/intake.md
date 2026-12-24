# Set up, intake, waves

## Set up (once per repo, once per batch)

1. Read `CLAUDE.md`, `README.md`, `.claude/lead-profile.md` and memory. No profile: derive one (commands from CI
   config, `Makefile`, `package.json`, `pyproject.toml`, `Cargo.toml`, `CMakePresets.json`; doc owners from the
   README) and offer to save it (`profile-template.md`). Its section "Skills for this project" is the skill map:
   `lead.py skills` checks it; without one, make it now (the project's skills folder plus the installed list).
2. List the machines before any plan: the profile's `Machines`, the start targets (desktop app:
   `list_start_targets`), `~/.ssh/config`, memory. Never write "not available here" (a GPU, CUDA, another OS, a
   device) into a brief before this list is read; a machine the profile lacks is added to it (`machines.md`).
3. `scripts/preflight.sh [--hosts h1,h2]`: a dirty main checkout or `MERGE_HEAD` (another lead; never touch it), open
   worktrees and branches, disk, cores, memory, API budget.
4. `scripts/lead.py init --lead "<your ListAgents name>" --budget-usd <USD per day> --cap <building workers>
   [--risk "<globs>"]`. If `.lead/` exists it
   prints the state instead: you are resuming (`state.md`).

## Intake: one row per task

Id (A, B, ...), one-line goal, owning doc, paths it will touch (grep, do not guess), what it needs from another task,
size (S, M, L), cost (`docs`, `research`, `build`, `device`, `paid`), class (`read`, `docs`, `code`, `multi`,
`design`: picks the model), user decision yes or no.

- Read the code first: part of a request often exists. Shrink the task to the gap.
- Split a task over two unrelated areas; merge two tasks that edit the same few files.
- A change of direction (language, framework, dependency, licence, architecture) becomes a docs-only task ending in a
  decision record "Proposed"; dependents wait or assume the current direction and say so.
- Collect user decisions in one list (`lead.py decide`); decide the rest and write the reason in the brief.
- Token budget at intake (`--budget-usd`, per day): API-list dollars, read from the sessions' transcripts
  (`lead.py budget` shows today's spend per row). The tick warns at 80 % (cut the optional tracks, one line) and 100 %
  (start nothing, ask). The old `--budget` points (S = 1, M = 2, L = 4 per start) remain a fallback and count starts,
  not tokens.

## Unit

| Shape | Unit |
| --- | --- |
| A few tool calls, or a fix outside every worker's scope that you found | yourself, now |
| A piece of one task: reading, research, a check, a visual verdict | subagent, cheapest fitting model; result returns this turn |
| A task ending in its own reviewed branch | worker session in its own worktree |
| The same while sessions cannot start (automated or Remote Control turn) | queue it (`lead.py queue`); a long wait or no user turn coming: background subagent, `isolation: "worktree"`, same brief, one per arm |
| The user asked for the cloud | cloud session from the pushed lead branch |
| A large fan-out the user opted into | the Workflow tool |

Never one session for all tasks; never one session per task without the wave plan. Inside a worker's scope a fix goes
back to that worker.

## Waves (`scripts/waves.py tasks.json`)

1. Conflict: overlapping paths or a shared hot spot (lockfiles, generated code, registries, migrations, CI config) go
   to different waves.
2. Dependency: a task waits for what it needs, or starts from the dependency's reviewed branch (pipeline) and merges
   the default branch in before its own merge.
3. Capacity and machines are the lead's decision, never a question (`machines.md`). Fill every idle machine.
4. Order in a wave: critical path first, then L before S. Integrate in small batches: two to four reviewed branches
   per integration branch, gated while the rest keep working. Prove a fix on the failing jobs, then gate in full.
5. Show the table (task, wave, depends on, touches, unit, model/effort, machine) and the decision list in one message.

## Speed

- Start every ready task in the same turn; independent tool calls in one message. Idle capacity with a ready backlog
  is a lead failure: the user never has to ask for more workers.
- Independent arms run as MANY workers (5 to 10 when ready and capacity allows), each in its own worktree and branch,
  never queued behind one worker; each arm merges as its gate passes. "Fast" means widen first. Huge LFS repo:
  `GIT_LFS_SKIP_SMUDGE=1 git worktree add`.
- Prove every arm without the scarce device first (simulator or twin, offline renders, unit tests, cross-compile and
  link); the device or GPU gets ONE integrated pass at the end. Device and GPU arms queue by that machine's capacity;
  CPU and offline arms start at once.
- A single global lock (one device, one GPU) is the critical path: `lead.py lock <name> owner=<id> until=HH:MM`;
  workers code while another holds it; the lead batches the proofs into one pass.
- Workers prove their branch with the local precheck; CI runs once per integration batch (two to four branches).
- Timebox every investigation in its brief (root-cause hunt: 30 to 45 min). First ask "does the root cause change the
  fix?"; if not, ship the fix. At the box's end the lead decides a policy or a workaround; no extension.
- Every order carries a hard ETA (`eta=` in the row: the tick flags it when passed).
- Main goal at risk: cut the optional tracks. Exploratory variants get a fixed count; the lead takes a measurable
  decision itself instead of preparing a table for the user.
