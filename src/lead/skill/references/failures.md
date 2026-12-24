# Failures and answers

Only what stands nowhere else. A flag of the tick has its answer in `checkpoint.md`.

| Symptom | Answer |
| --- | --- |
| A report is long or narrates | ask for the brief's format; read only what the format asks |
| The user asks whether the workers are being checked, or sees them idle | `lead.py tick --all` now, say honestly what had not been done; each idle session's last message in full; one line each to the user |
| A GPU timing looks off, or a job was missed | a slot per timing, jobs by full command line; a timing under load is not quoted |
| A candidate wins a score by construction, or a full-frame score looks fine on a broken subject | score against the capture, not a reference made from one candidate; on the subject's pixels plus a box on what matters |
| A "PASS" came from zero scored frames | never relay a pass without its count |
| `git lfs pull` does nothing in a clone (`lfs.fetchexclude=*`) | build scripts pull with the exclude lifted and refuse to build on pointer files |
| A message to a working worker is read late, older orders still run | when priority changes: `stop_session`, then ONE instruction that voids the older ones |
| After `stop_session` the worker takes the interrupt for the user's | first line of the next message: "the interrupt was the lead's stop_session". Still refuses: quote the user's standing delegation verbatim or replace the worker; never ask the user to unblock it |
| A self-starting waiter behind another job began at the wrong moment | one serial queue per machine; the lead relays each go after reading free RAM and what runs |
| The biggest lever was held back to keep a queue fair | measure it first, with the smallest experiment |
| A time in a message was wrong | times come from `date`, never from memory |
| Heavy jobs before any machine-level guard | start the memory guard before the first heavy job of the day |
| An end-to-end estimate from the cheapest stages | a total is the sum of EVERY stage, from the end-to-end record |
