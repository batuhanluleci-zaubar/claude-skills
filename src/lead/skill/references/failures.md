# Failures and answers

Only what stands nowhere else. A flag of the tick has its answer in `checkpoint.md`.

| Symptom | Answer |
| --- | --- |
| A GPU timing looks off, or a job was missed | a slot per timing, jobs by full command line; a timing under load is not quoted |
| A candidate wins a score by construction, or a full-frame score looks fine on a broken subject | score against the capture, not a reference made from one candidate; on the subject's pixels plus a box on what matters |
| `git lfs pull` does nothing in a clone (`lfs.fetchexclude=*`) | build scripts pull with the exclude lifted and refuse to build on pointer files |
| A message to a working worker is read late, older orders still run | when priority changes: `stop_session`, then ONE instruction that voids the older ones |
| After `stop_session` the worker takes the interrupt for the user's | first line of the next message: "the interrupt was the lead's stop_session". Still refuses: quote the user's standing delegation verbatim or replace the worker; never ask the user to unblock it |
| A self-starting waiter behind another job began at the wrong moment | one serial queue per machine; the lead relays each go after reading free RAM and what runs |
| An end-to-end estimate from the cheapest stages | a total is the sum of EVERY stage, from the end-to-end record |
| The lead said nothing for hours, its timer and messages came all at once | its turn hung, mostly at a card (`surfaces.md`): `watch.py`; afterwards every waiting question in one go, `idle.py`, then what opened the card into `decide` |
| A "PASS" came from zero scored frames | never relay a pass without its count |
| A time in a message was wrong | times come from `date`, never from memory |
