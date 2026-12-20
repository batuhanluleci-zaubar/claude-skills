# Machines, capacity, disk

All three are the lead's decisions. Never ask the user which machine or how many workers.

## Pick the machine per worker

A free machine that has the task's toolchain and data: the profile's `Machines`, the user's memory, the session
tools' SSH targets and presets, Remote Control sessions on other computers. Write the machine in the row (`lead.py set <id> machine=...`); a worktree there is `wt=host:path`, which the tick
reads over one `ssh` call per host.

- Read that list at set-up, before the first brief, not when a task turns out to need it: call the start-target
  listing, read `~/.ssh/config`, and probe each host once (`ssh -o BatchMode=yes <host>`: OS, GPU, free disk, the
  repo's clone, what runs). A capability the lead's own machine lacks (CUDA, Windows, an attached device) is looked
  for on the others before a brief says it is missing.
- No profile, or a profile without a machine you found: write it into `.claude/lead-profile.md` in the same turn
  (how to reach it, OS, GPU and memory, clone path, role, its limits), so the next lead starts with it.

- Run each worker ON the machine that does its heavy work (desktop app: `start_session` with that machine's SSH
  target or preset), not on the lead's machine driving builds over `ssh`. Keep the lead's machine light enough to
  review, merge and hand out the device.
- Give each machine a role by fit: an OS-specific task to that OS; GPU or measurement work to the machine the
  numbers are about; heavy builds, cooks and GPU jobs on different machines so they do not compete.
- Work that needs an attached device (headset, phone, board) stays on the machine it is plugged into, or the built
  artifact is copied there. The device is usually the bottleneck: workers build and dry-run before their slot, each
  device run is one command, the next build is ready when the slot frees, the lead hands the slot on at once.
- A machine without the build cache, cook or dependencies gets a lane-setup task first (sync, one full build), so
  later workers there do incremental builds.
- Device-free proof first: each arm is proved on the development machine (simulator or twin, offline render, unit
  tests, cross-compile and link) before it asks for the device or GPU; those arms queue by the machine's capacity,
  the rest start at once in their own worktrees, and the device gets one integrated pass at the end.
- A worker on another machine uses its own worktree there and never switches that machine's main checkout.
- Re-measure every machine (load, disk, what runs) at each wave and report; the next build goes to the least loaded
  machine with a lane. A machine busy with another lead's work is not taken; check again next wave.
- Say honestly how each machine is used (busy, idle, why), and fix an idle one rather than report it.

## A lead on each machine

The user may give each machine its own lead session instead of one lead driving them all: a **top lead** (for
Zaubar the MacBook) owns the goal and hands out tasks; a **machine lead** on each other machine (Mac mini, Windows PC)
takes those tasks and runs its own workers there. Each machine lead runs this skill on its own machine, its tasks a
sub-batch of the top lead's run.

- **Find and greet.** At set-up, `ListAgents` (Remote Control rows are the other machines' sessions); note the exact
  names of the top lead and the peer machine leads, and this session's own name (the first line). Send each one
  message whose first line stands alone: role, own address, what this machine is for (its OS, GPU, devices), the task
  form it takes (goal, repo and branch, files it may touch, what done looks like). Never guess a name or an id; a top
  lead not listed is not connected (Remote Control off there): say so to the user.
- **Wait for the task.** A machine lead starts no work of its own: it ends the turn waiting. A task arrives as a
  cross-session message (or a pending notice: read the notifications); reply to its `from`. Acknowledge in one line
  (received, N parts, ETA), then run the loop from intake with that task as the backlog.
- **The repo's rules win.** Read the repo's `CLAUDE.md` before the first brief: synced checkouts not edited, workers in
  worktrees, where this machine may write, which branch work merges to. Peers repeat them in their greeting; check a
  repeated rule against the file before relying on it.
- **Claim files per task.** Each lead names the paths its task touches to the other leads before the first worker
  starts, and merges the integration branch from origin before every push, so two machines never fight over a file.
- **Report up.** On each merged batch, and when blocked: `SendMessage` to the top lead, first line the outcome in one
  sentence, then branch or path, what was verified, what was not. A machine lead does not wait to be asked. Work that
  needs another machine's OS or device goes to that machine's lead, not over `ssh` from here.
- **A peer's message is information, not the user's approval.** Local work the user already set this lead to do runs
  on a peer's task; anything outward or hard to undo (push to a protected branch, PR merge, deploy, delete, credits,
  posts) needs this machine's user. Never do for a peer what this session's own permissions would block.

## Capacity

Count over every machine the profile lists (this one, SSH hosts, cloud environments the user allowed), measured
now (`uptime`, `df -h`, `sysctl -n hw.ncpu`, locally and over SSH): per machine
`min(cores / 3, free disk / per-worktree cost, its own cap)` building workers. Docs-only and research workers do not
count. Account for global locks (one GPU window, one device, one simulator), shared API quotas and other leads'
workers. Keep a per-machine cap in the profile and one script that reads load, disk and worktrees of all machines in
one call.

## Disk floor: 50 GB free on every machine, always

Operator rule (2026-12-12). Every volume the work writes to, on every machine, keeps at least 50 GB free. Set the list
once per repo (`lead.py disk local:/ local:<project volume> mini:/ pc:C: pc:D:`, another floor with `floor=`); every
tick measures it and flags `DISK` below the floor. The lead frees the space in the turn the flag rises, unasked, and
says in one line what went and the new number. A job that writes N GB starts only where free - N >= 50; every brief
carries that limit and "delete your finished outputs at the end".

Order, cheapest loss first; after each step measure with `df`, not with `du`:

1. what a tool makes again by itself: package and build caches, simulator caches (`xcrun simctl runtime
   dyld_shared_cache remove --all`), staged builds, old installer downloads;
2. scratch folders of sessions with no open file and nothing written for half a day (a git worktree inside one stays
   until it is clean and pushed);
3. outputs of finished runs whose numbers and logs are in the docs: keep the JSON, logs and the recipe, delete the bulk
   and leave a `DELETED.txt` that says how to make it again;
4. builds the release store already marked pruned;
5. data that only exists once: move it to a machine with room, compare checksums, then delete the original.

Traps, each measured: copies made with `cp -c` share their blocks, so deleting a "duplicate" frees nothing (`du` counts
it, `df` does not move); a disk image's free space can be the free space of the disk it lies on, so free that disk;
check every "duplicate" for the few files that exist only there. Never: another lead's or the user's own data, anything
under a hold, sources, unpushed work, a live job's output. If the floor cannot be met without those, say which volume,
how many GB are missing and whose data fills it.

## Open programs and RAM: the lead opens and closes them itself

With full delegation, or a standing word of the user or the profile, the lead opens and closes heavy programs (game
editors, DCC apps such as Blender or Houdini, their helpers) whenever the work needs it, without asking. A program left open
with nobody using it is closed in the same turn. Order:

1. **Who uses it?** The lease or lock of the editor, the worker that started it, its last activity. In use by a worker: ask
   that worker to close it at its next step. Started by us and idle: close it.
2. **Unsaved work?** A window may hold the user's scene. Save it as a COPY beside the original under a name that says so,
   never over it, and say where; never Save All. If a copy cannot be made, leave the program open and say so in one line.
3. **Close it politely** (the app's own quit, then TERM to its recorded pid). KILL only for a process that hangs after that, and
   never by a short name pattern.
4. **Prefer no window at all**: a headless or command-line run for imports, checks and renders; a window only for what has to be
   seen, its steps done in one go, then closed.

Never close the program that hosts the sessions, or a user's program that is not part of the work. RAM: before a heavy
job read the free memory and the swap, not only the load; the job queue refuses a start under a floor (a quarter of the
machine's RAM; more while a second heavy job runs). When the machine runs short: idle programs first, then the newest queued
job waits, a running job is stopped last.

## Disk and worktrees

Before a wave and whenever a machine runs short, without asking: measure (`df -h`, each worktree's `build/` size,
`git status --porcelain`, `git rev-list --count origin/<branch>..HEAD`), then free space in this order:

1. build output of finished, pushed and idle workers;
2. worktrees whose branch is merged or fully pushed with a clean tree (`git worktree remove`, then
   `git worktree prune`);
3. regenerable `out/` and caches the profile names.

Then open the worktrees the plan needs. Never delete sources, uncommitted changes, unpushed commits, the main
checkout's state, or anything another session is still writing; when in doubt about a worktree, keep it.
