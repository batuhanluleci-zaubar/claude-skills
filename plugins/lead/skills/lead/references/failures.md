# Failures and answers

| Symptom | Answer |
| --- | --- |
| Worker silent after its turn ended without a report | message it: "report now in the brief's format" |
| Worker idle, "waiting for my build" (its own background command) | message it: check the result now and run the rest in the foreground |
| Worker ended its turn on a job in `screen` / `nohup` and nothing woke it (2026-12-04: a cook finished, the ship worker sat idle until the lead nudged it) | message it: arm a `Monitor` until-loop on the job's done condition (or rerun the job with `run_in_background`) and continue in the same turn when it fires; the brief's preface says so |
| A worker's question or report sat unanswered while another worker kept running (the app wakes the lead on a turn-end note only when no started session works) | the worker sends it by `SendMessage` to the lead's address; check every brief carries `<lead address>` filled in |
| Sessions cannot be started (turn from an automated event or another session) | `lead.py queue <id>` and propose the card; the next user turn flushes the queue first; a background subagent (`isolation: "worktree"`) only when no user turn is expected for long |
| Worker widened the scope | ask it to move the extra work to a new branch or drop it; the lead decides |
| Worker report longer than the brief's format, or narrating | ask for the format; read only what the format asks |
| Gate red on a flaky test | rerun once; red again is real, back to the worker with the log |
| Gate red on infrastructure (runner, quota, cache) | fix or report the infrastructure; do not blame the worker |
| Two workers need the same file mid-wave | the later one stops at a commit, waits for the earlier merge, merges it in |
| Disk below the profile's floor, or too little for the next workers | free space as `machines.md` says, then start the workers; never sources, uncommitted or unpushed work |
| API quota low | stop watchers, check gates once, space them out |
| CI queue long, runs waiting for runners | cancel superseded runs and every run of a worker branch; one run per integration branch; workers use the local precheck; say why in one line |
| Main checkout dirty or mid-merge by someone else | wait and retry; never commit, abort or reset their state |
| User decision blocks a task | park the task in the ledger, keep the rest moving, ask in one short question |
| Context running low, or compacted | the state is already in `.lead/`; after the compaction `lead.py resume` then `tick`; re-read SKILL.md only if its rules are gone |
| Investigation past its timebox | stop it; the lead decides a policy or workaround now, the hunt becomes a follow-up task only if the root cause would change the fix (2026-11-24: a GPU hang was bisected for hours though the path it hit could never meet the frame budget; the policy fix was there from the start) |
| Worker reports `NEEDS_CONTEXT` | answer with the fact or the file to read, in the same session; add it to the brief for the next batch |
| Worker reports `BLOCKED` | a user decision: park the task and ask; a lock: schedule it; a broken plan: re-plan the task |
| `drift.py` shows a branch outside its brief's paths, or two running branches on one file | ask the later one to stop at a commit; move or drop the extra work, or re-wave |
| Review finding still open after three rounds | the lead re-plans, takes the task, or parks the finding with a ruling in the ledger; never drops it |
| `waves.py` verdict `serial` | do the chain yourself or give it to one worker; no fan-out |
| Token budget at 80 % | cut the optional tracks, say so in one line; at 100 % start nothing new and ask |
| Workers queued on one device or GPU | schedule the lock in the ledger (owner, slot, hand-back); the others keep coding; one batched device pass by the lead |
| Worker past its ETA without a status | message it: "one-line status now: done, blocked on, or new ETA" |
| A brief says a capability is missing ("no CUDA here", "no Windows") and the user names a machine that has it | the machine list was not read at set-up: list the start targets and SSH hosts, probe them, correct the running worker with a message, add the machine to the profile |
| The lead only waited for final reports; the user asks whether the workers are being checked | run `lead.py tick` now (`checkpoint.md`), say honestly that it had not been done, schedule the next ones |
| A worker sits idle: its last message ended in a question or an offer, and the lead read only the note's first lines | read its last message in full, answer it now in its session (the lead's decision, with the reason), add "questions go to the lead, first line, keep working" to the running briefs |
| The user sees workers idle ("they are just standing there") | per idle session, its last message in full and its machine: a live job -> hand it work that does not need the result; a question -> answer it now; finished -> review, merge, next task or close; nothing alive -> status request, re-plan. Tell the user the state of each in one line |
| The lead accepted "gate met" from tables and diff stats; the user asks for more inspection and criticism | challenge the result now (seed, baseline, noise, measured or estimated, the code behind the number); a tick on every wake; both standing critic sessions must already run (`checkpoint.md`, "Standing critics"): if one does not, start it now and tell the workers |
| The user says the batch burns too many tokens or takes too long | list every live worker's model and effort; move each down to what its CURRENT work needs (`lead.py pick`); stop critics or watchers that find nothing; shorten the lead's own checkpoints; say in one line what changed |
| User talks over Remote Control: `start_session` refused for every machine, `claude -p` headless "Not logged in" on a machine whose CLI never logged in (2026-11-29) | fall back to background Agent arms with `isolation: "worktree"`, one per task, each on its own branch; tell the user in one line how to unlock real sessions (write from the desktop app, or run `claude /login` once per machine) |
| A GPU timing on a shared machine looks off, or a job was missed (`ps comm` truncates long venv paths and hid a train4d; a wait loop matched an announcement with the same words) | give every GPU timing a slot (owner, start, end) in the ledger; detect jobs by full command line (`pgrep -f`, args), never `ps comm`; wait loops match a NEW done line; label each number with machine and busy state; timings under load are not quoted |
| A crash's evidence was lost on a device pass (each step cleared logcat) | stream logcat to a file for the whole pass; never clear the crash buffer without saving it first |
| A candidate wins a quality score by construction, or full-frame PSNR looks fine on a broken subject (black background) | score against the capture/training truth, not a reference rendered from one candidate's own pose source; score on the subject's pixels plus a face/mouth box |
| The integration branch carries commits no device has run, and the default branch is about to move | a release branch equals a device-tested build: device-test a build of the integrated tree first, then move the default branch |
| `git lfs pull` does nothing in a clone (`lfs.fetchexclude=*`) | build scripts pull with the exclude lifted and refuse to build on pointer files |
| A worker's branch upstream tracks another worker's branch, so a plain push could land on a peer | set the arm branch's upstream to its own remote branch (`git push -u origin <branch>`) before the first push |
| The lead reloads the whole skill on every timed wake (`/lead:lead` as the wake prompt; 2026-12-04: 87 reloads of 22.7 KB in one AachenLeader session, 12 compactions in 36 h) | the wake prompt is `lead.py wake`'s line: a tick, no skill reload |
| The lead reads screenshots and renders itself (2026-12-04: 18 image reads were 6.0 MB of one lead's 7.5 MB of tool results) | a `read`-class subagent looks and returns one verdict line |
| The lead checks workers by hand with `ls`, `tail`, `ps`, `ssh`, `git log` loops (2026-12-04: 1034 Bash calls, `checkpoint.sh` used 3 times) | give each row `watch=log:...;proc:...` and run `lead.py tick`; add what it misses to the tick, not to the lead's habits |
| A worker's last message announces work ("running the scores now") but the session is idle | the tick flags `IDLE`; "one-line status now", and the preface forbids ending on an announcement |
| A worker started its own reviewer subagent or workflow | tell it to stop it; the lead reviews (the preface forbids it) |

## 2026-12-05

| Symptom | Answer |
| --- | --- |
| A message to a working worker was read late: it is seen at the worker's next tool round or after its turn, so older queued orders still ran | when priority changes, `stop_session` the worker's turn, then send ONE instruction that voids the older queued ones |
| A self-starting waiter was pre-queued behind another job and began at the wrong moment | never pre-queue one; one serial queue per machine, the lead relays each go after checking free RAM and that no other job runs |
| A "region PASS" was relayed with no scored-frame count (0 scored frames reads as PASS from a stale `region_gate.json`) | never relay a region PASS without the scored-frame count |
| The biggest lever was held back to keep a queue fair | do not delay it; measure it first with the smallest experiment |
| A timestamp in a message came from memory and was wrong | timestamps in messages come from `date`, never from memory |
| Heavy jobs ran before any machine-level guard existed (editor + trainers drove a MacBook to a watchdog panic) | start a machine-level memory guard before the first heavy job of the day |
| After `stop_session` a worker took the interrupt for the user's own and refused the lead's later go ("only the operator can lift it"); the lead then told the user to type "continue" there | `stop_session` reads as a USER interrupt in the worker: say so in the first line of the next message ("the interrupt was the lead's stop_session"), and prefer a message with `notify_when_idle` over a stop. If it still refuses, quote the user's standing delegation verbatim or replace the worker; never ask the user to unblock it |
| Workers waited for a GPU slot for hours with nothing to do while the user asked for new methods | a one-job-per-machine queue does not idle the others: give each waiting worker web research, design or code reading in the same turn, or tell it to stop (its session stays open for the user) |
| An end-to-end estimate was quoted from the cheapest stages only (22-32 h vs a measured 84 h) | a total is the sum of EVERY stage of the one-command run; quote it only from the end-to-end ledger |
| A publish worker waited about an hour for the user's own typed yes (another project's token, a public upload) while the lead put the ask at the end of three result messages and never ran the tick; the operator had to find it (2026-12-21) | a worker stopped on the user is `lead.py ask` in the turn its note arrives, and the FIRST paragraph of every reply until answered (`USER FIRST`); results come after it |
| A lead run of several workers ran its critic rounds as background subagents and silenced the tick's `CRITIC none` with a `planned` row carrying `critic=1`; the owner had to ask again for the critic session (2026-12-21) | the standing critic is its own session, started in the turn the first workers start (`checkpoint.md`, "Standing critics"); a subagent round or a planned row is no critic. The tick now clears `CRITIC` only for a running `critic=1` row with a session id the app knows |
| The same day the owner asked for a second standing critic: one on direction, not numbers. A direction session found one shared cause behind three workers' problems, which no measurement critic would have seen (2026-12-21) | two critic sessions start with the first workers: measurement (`critic=1`) and direction (`direction=1`, every 90 min, ranked list to the lead only). The tick flags `DIRECTION` until the direction session runs |
