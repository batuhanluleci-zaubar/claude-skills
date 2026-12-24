# Failures and answers

Only what the other files do not say. A flag of the tick has its answer in `checkpoint.md`.

| Symptom | Answer |
| --- | --- |
| Worker silent after its turn ended without a report | "report now in the brief's format" |
| Worker idle, "waiting for my build", or its turn ended on a job in `screen` / `nohup` | check the result now, go on in the foreground, or arm a `Monitor` until-loop on the done line; the preface says so |
| Its report is long or narrates | ask for the format; read only what the format asks |
| Worker widened the scope | the extra work moves to a new branch or is dropped; the lead decides |
| Two workers need the same file mid-wave | the later one stops at a commit, waits for the earlier merge, merges it in |
| Context running low, or compacted | `lead.py resume`, then `tick`; SKILL.md again only if its rules are gone |
| A brief says a capability is missing and the user names a machine that has it | the machine list was not read at set-up: probe the hosts, correct the worker, add the machine to the profile |
| The user asks whether the workers are being checked, or sees them idle | run `lead.py tick --all` now, say honestly what had not been done; per idle session its last message in full: a live job -> second task, a question -> answer, finished -> review and close, nothing alive -> status or re-plan; one line each to the user |
| The batch burns too many tokens or takes too long | every live worker's model and effort down to what its CURRENT work needs; pause critics that find nothing; say in one line what changed |
| A GPU timing looks off, or a job was missed (`ps comm` cuts long paths; a wait loop matched an announcement with the same words) | a slot per timing (owner, start, end), jobs by full command line, a NEW done line, machine and busy state at every number; timings under load are not quoted |
| A crash's evidence was lost (each step cleared the device log) | stream it to a file for the whole pass; never clear the crash buffer unsaved |
| A candidate wins a score by construction, or a full-frame score looks fine on a broken subject | score against the capture, not a reference made from one candidate; on the subject's pixels plus a box on what matters |
| A "PASS" came from zero scored frames (a stale gate file) | never relay a pass without its count |
| `git lfs pull` does nothing in a clone (`lfs.fetchexclude=*`) | build scripts pull with the exclude lifted and refuse to build on pointer files |
| A plain push could land on a peer's branch | the arm branch's upstream is its own remote branch, set before the first push |
| The skill is reloaded on every timed wake (87 times in one session, 2026-12-04) | the wake prompt is `lead.py wake`'s line |
| The lead reads renders, or checks workers by hand (18 images were 6.0 of 7.5 MB of one lead's tool results; 1034 Bash calls) | a `read` subagent; `watch=` on each row and the tick. What the tick misses is added to the tick |
| A message to a working worker was read late and older queued orders still ran | it is seen at the next tool round or after the turn; when priority changes, `stop_session`, then ONE instruction that voids the older ones |
| After `stop_session` the worker took the interrupt for the user's and refused the lead's go | first line of the next message: "the interrupt was the lead's stop_session". Still refuses: quote the user's standing delegation verbatim or replace the worker; never ask the user to unblock it |
| A self-starting waiter behind another job began at the wrong moment | one serial queue per machine; the lead relays each go after reading free RAM and what runs |
| The biggest lever was held back to keep a queue fair | measure it first, with the smallest experiment |
| A time in a message came from memory and was wrong | times come from `date` |
| Heavy jobs ran before any machine-level guard existed (watchdog panic) | start the memory guard before the first heavy job of the day |
| An end-to-end estimate was made from the cheapest stages (22 to 32 h against a measured 84 h) | a total is the sum of EVERY stage, from the end-to-end record |
| An ask to the user stood under result tables and was not seen for an hour (2026-12-21) | `lead.py ask` in the turn the note arrives; it is the first paragraph of every reply |
| Critic rounds ran as subagents and a `planned` row silenced the flag (2026-12-21) | each critic is its own session, started with the first workers (`critics.md`) |
| The user opened a page and found in ten minutes: poor look, no motion, invented data, untested buttons; the briefs had asked for function and words, the pass mark measured neither (2026-12-24) | `roles.md`: owners, pass marks, first minute; `lead.py roles` |
| A rehearsal got its places from another picture of the same thing and proved nothing (2026-12-24) | one line per input, all from one source, read by a second session before the start |
| A run stopped after 85 minutes because the last step wanted another date form (2026-12-24) | late checks first, on the real strings |
| The user was given a link that did not open for them, or words the page refuses (2026-12-24) | open it and type them yourself first, the way they will |
| The user was asked for keys although their other product uploads from the signed-in page (2026-12-24) | look first how the existing product does it |
| "$20" and "11 GB" were asked for as round figures; the list came to $1.20 and 2.4 GB (2026-12-24) | ask with the list, only what is needed |
| The lead cured faults one case at a time for days (2026-12-24) | n of m first; the direction critic's table gives the order |
| The lead did long work itself while the user talked to it (2026-12-24) | hand it on in the same turn; the lead stays free |
