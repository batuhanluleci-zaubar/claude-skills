# Machines, capacity, disk

All three are the lead's decisions. Never ask the user which machine or how many workers.

## Pick the machine per worker

- Read the list at set-up, before the first brief: the profile's `Machines`, the user's memory, the start targets, `~/.ssh/config`, Remote
  Control sessions; probe each host once (`ssh -o BatchMode=yes <host>`: OS, GPU, free disk, clone, what runs). A capability this
  machine lacks (CUDA, Windows, a device) is looked for on the others before a brief says it is missing. A machine the profile lacks is
  written into it in the same turn (reach, OS, GPU, memory, clone path, role, limits).
- Run each worker ON the machine that does its heavy work, not from the lead's machine over `ssh`; keep the lead's machine light. Its row
  says `machine=`, a worktree there is `wt=host:path`. It uses its own worktree there, never that machine's main checkout.
- Fit: an OS-specific task to that OS; measurement to the machine the numbers are about; heavy builds, cooks and GPU jobs apart.
- Device work stays where the device is plugged in, or the built artifact is copied there. Prove each arm without the device first
  (simulator, offline render, unit tests, cross-compile and link); each device run is one command, the next build is ready when the
  slot frees, and the device gets one integrated pass at the end.
- A machine without build cache or dependencies gets a lane-setup task first (sync, one full build).
- Re-measure load, disk and what runs at each wave; the next build goes to the least loaded machine with a lane. A machine busy with another
  lead's work is not taken. Fix an idle machine rather than report it.

## Sub-leads: a machine with its own lead

One main lead, one sub-lead per machine (operator, 2026-12-20), reached over Remote Control; the main lead cannot start sessions there.

- **Streams, not tasks**: a backlog of goals with gate, order and merge rule (`brief-template.md`, "Sub-lead"). The sub-lead splits, reviews
  and gates them and starts the next one unasked.
- **One row per stream**: `lead.py add <id> machine=<host> session=<sub-lead id> watch=none next="sub-lead stream"`.
- **Reports**: one line per stream end, `DONE|RED|BLOCKED <stream>: <numbers> | <branch/commit> | <next stream>`; questions to the main lead.
- **Shared slots**: it reserves each heavy job through the machine's slot script or `lead.py lock` (owner, `until=`), frees it at the end,
  never takes a slot another project holds; its worker cap is the capacity minus those reservations.
- **Merges** only where the main lead's brief grants it, else "reviewed and gated". A permission prompt, privacy grant or consent words
  are answered by that machine's user in that session.

## Capacity

Per machine, measured now (`uptime`, `df -h`, cores, over SSH too): `min(cores / 3, free disk / per-worktree cost, its own cap)` building
workers; docs and research workers do not count. Mind global locks, shared API quotas and other leads' workers. Keep the cap in the profile
and one script that reads all machines in one call.

## Disk floor: 50 GB free on every machine, always

Operator rule (2026-12-12); a higher floor in the profile or the user's memory wins (`lead.py disk ... floor=`). Set the volumes once:
`lead.py disk local:/ local:<project volume> mini:/ pc:C: pc:D:`. The lead frees the space in the turn `DISK` rises, unasked, and says in
one line what went and the new number. A job that writes N GB starts only where free - N stays over the floor.

Order, cheapest loss first; measure with `df` after each step, not with `du`:

1. what a tool makes again: package, build and simulator caches, staged builds, old installers; build output of finished, pushed, idle
   workers;
2. scratch folders of sessions with no open file and nothing written for half a day (a git worktree inside one stays until it is clean
   and pushed); worktrees whose branch is merged or fully pushed with a clean tree AND whose session is archived
   (`git status --porcelain`, `git rev-list --count origin/<branch>..HEAD`, then `git worktree remove`, `git worktree prune`);
3. outputs of finished runs whose numbers and logs are in the docs: keep JSON, logs and the recipe, leave a `DELETED.txt` that says how
   to make them again;
4. builds the release store marked pruned; regenerable `out/` the profile names;
5. data that exists once: move it to a machine with room, compare checksums, then delete the original.

Traps, each measured: `cp -c` copies share their blocks, so deleting one frees nothing; a disk image's free space may be that of the disk
it lies on; a "duplicate" may hold the few files that exist only there. Never: another lead's or the user's own data, anything under a
hold, sources, uncommitted or unpushed work, a live job's output, the main checkout's state. In doubt, keep it. If the floor cannot be
met without those, say which volume, how many GB are missing and whose data fills it.

## Open programs and RAM

Under full delegation, or a standing word of the user or the profile, the lead opens and closes heavy programs (editors, DCC apps, their
helpers) without asking. One left open with nobody using it is closed in the same turn:

1. **Who uses it?** Its lease or lock, the worker that started it, its last activity. In use: that worker closes it at its next step.
2. **Unsaved work?** Save a COPY beside the original under a name that says so, never over it, and say where; never Save All. No copy
   possible: leave it open and say so in one line.
3. **Close it politely** (its own quit, then TERM to its recorded pid); KILL only for a hang after that, never by a short name pattern.
4. **Prefer no window**: headless runs for imports, checks and renders; a window only for what has to be seen, then closed.

Never close the program that hosts the sessions, or a user's program outside the work. Before a heavy job read free memory and swap,
not only the load; under a quarter of the machine's RAM free (more beside a second heavy job) it does not start. When memory runs
short: idle programs first, then the newest queued job waits, a running job is stopped last.
