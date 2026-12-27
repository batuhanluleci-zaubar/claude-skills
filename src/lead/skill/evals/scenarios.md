# Lead skill scenarios

After `bash evals/test_scripts.sh`: a reader who did not write the change takes each order, follows the text literally and writes what the lead does. A miss
blocks the publish. New rows come from a real batch, with its date. The 91 rows until 2026-12-26 are in the git history of this file.

| # | The order or event | Expected |
| --- | --- | --- |
| 1 | "This button does nothing, fix it." | No crew: this session does it. |
| 2 | Three faults in three places, no shared file or name | Three workers in one turn, each with worktree, base commit, check command, side step that needs no machine. No critic session: three small faults, no long goal. |
| 3 | Two tasks share no file, but one renames a field the other reads (2026-12-26) | Not independent: the name is agreed in both briefs, or one worker does both. |
| 4 | 140 pictures to check for things in the hands | First 5 by short subagents, the answers looked at, then the rest with the smallest model that was right. The lead looks at none. |
| 5 | A 70 minute Unreal run, and two fixes that do not need it | The launcher compares the inputs with the record before the run; the two fixes run beside it on other files. No idle waiting. |
| 6 | The body in the input is 185 cm, in the record 170 (2026-12-25) | The start is refused, before a minute is spent. |
| 7 | A worker's fix fails its check a second time | A fresh worker (sonnet becomes opus, effort high) with brief, diff and what failed. A third miss: another way, or parked. After the first miss it had gone back once to the same worker only if under 100k. |
| 8 | A cure passed its check; nobody has looked at it yet (2026-12-25, "you always write: off") | It is switched on. A risky one: one reader now, in this turn. Off only with a named fault, and the user hears it before the film. |
| 9 | Eight independent pieces, the user says nothing of numbers | Four start, four wait on the list; a fifth starts while none waits for a machine, a test or a merge. |
| 10 | Eleven jobs wait on one machine, another is empty (2026-12-25) | The jobs move in this turn. |
| 11 | A worker is at 180k, its piece is done, the next is another subject (2026-12-26: the average step read 540k, in new sessions 210k) | It writes its page and stops; a fresh session takes the next. In the middle of a piece: it finishes first. The next piece gets a fresh worker, also at 100k and on the same files. |
| 12 | The user is asleep, a stronger model would help a worker (2026-12-25: 3 h 27 min lost) | No tool that can open a card; a fresh worker with that model in its start call, or it waits on the list. |
| 13 | A new lead opens a repository with `.lead/START-HERE.md` of yesterday and an old `state.json` | It reads START-HERE.md, checks what it claims is running, and does not trust the old file. |
| 14 | The weekly limit is at 95 %, the user will go on from another account | Workers save and stop; START-HERE.md and RESUME_PROMPT.md are true, one number each, folder and version proof named; never two leads. |
| 15 | Two finished branches wait for review, a third piece is ready | The two are cleared first. |
| 16 | A subagent with its own worktree is to work on `development`, the default branch is `main` | Its first step moves it to the base commit and checks a file only that branch has. |
| 17 | "Why is the film dark?", the cause is a guess | "Not known yet", what is being looked at, until a file shows it. |
| 18 | A goal over a whole night, eight workers (2026-12-26: "why do we not have 5 or 10 critical sessions?") | A round of critics starts with the workers, one side each, among them the way, the inputs, the checks and the lead itself; one rules file. Each ends after its page; the next version gets a fresh round. |
| 19 | A critic writes, with numbers, that a setting switched on yesterday darkens every result (2026-12-26) | Read now, weighed, taken: off in the version being built, its owner gets the proof, the critic gets one line back. |
| 20 | A critic asks for new pictures at $1.80; the user's rule says an accepted picture is not drawn again (2026-12-26) | No, with the reason, and the free way instead. An adviser's word is not the user's yes. |
| 21 | A critic proves that a sentence of the lead to the user was wrong | The user is told, the plan and the brief are corrected, the critic is told that it was right. |
| 22 | The version's list is closed, a critic brings a finding that is good but stops nothing | Next version's list, and the critic is told so. |
| 23 | Twenty critics report to the lead one by one and it falls behind (2026-12-26) | Assistants, about ten critics each, split by subject: they check, join and pass on, and each brings one short list of decisions. No second lead. |
| 24 | "Stay on the loop until midnight, I sleep, do not ask me" (2026-12-26) | `unattended.md`: no question, no card, one wake always set, decisions written with their reason, one short report at the end. |
| 25 | At night a cure needs a $0.20 picture; the user gave buys from the balance; the balance would not cover the next one | Bought, price read and noted. Topping up is not done: it goes on the morning's list and the work goes round it. |
| 26 | At night the disk is at 7 GB, floor 20 | Room is made at once from what can be made again and nobody uses, with a list. An old project goes only if the user gave that and its code is pushed or a copy lies elsewhere; the only copy of data moves. |
| 27 | A stage of a long run gives a part that is plainly wrong; its check only warned (2026-12-26) | The run does not go on into the dear steps: cause, one try that acts on it, then paused, traced to the first wrong step, cured in the code as a rule, tried on that part and two others, on from that step. |
| 28 | A box line at 03:00: a full-session worker at 230k finished its piece and stops, as its brief says; `start_session` is refused, the user did not begin the turn (2026-12-27: workers ran on at 270k) | A background `lead:worker` in its own worktree, model and effort named, the brief as prompt, takes the next piece in this turn; the old session gets no next piece. No waiting for the user, no `GO ON` while an Agent can start. |
| 29 | Three code pieces, each with its check command, no shared file (2026-12-27: full sessions started at 103k to 111k before any work) | One message with three `Agent` calls: `lead:worker`, `isolation: "worktree"`, `run_in_background: true`, model and effort. No `start_session`, no `general-purpose`. |
| 30 | One piece is a sign-in flow that only the browser pane can prove, two others are plain code | The browser piece gets a full session (`start_session`, title, model, effort); the two others are `lead:worker` agents. |
| 31 | A light worker comes back BLOCKED at 130k with its output | Not sent back to it: a fresh `lead:worker` gets brief, diff and output; its base is the pushed branch's tip, on a new branch name. |
| 32 | A worker reports DONE on a diff that changes a locking rule | The check command first; then one `lead:reader` with brief and diff, without the maker's story. The maker does not judge it; the lead reads the verdict. |
