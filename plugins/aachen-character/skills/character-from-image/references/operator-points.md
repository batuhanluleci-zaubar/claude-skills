# Operator points: the only places the skill stops for a person

Show the line below, wait, and record the answer word for word with its date. Never write the words yourself.

| Point | When | What the skill shows | What it records | What it unlocks |
|---|---|---|---|---|
| Keys | `doctor` says `absent` for a needed provider | "The Tripo key is missing. Set `TRIPO_API_KEY` or run `security add-generic-password -s chargen-tripo -a $USER -w` yourself." | nothing (the key is never recorded) | live calls |
| Spend | CG1 stops before the first paid call | the printed estimate: views, ~calls, ~USD, worst case, budget | the operator's yes, in the commit or report | `run --live` |
| H1a part list | CG0 done | board link + the part table | `sign --item partlist --verdict approve\|redo --words "<date> operator: ..."` | CG1 |
| H1b canvas | CG1 done | board link (sheets, gate rows, spend) | `sign --item canvas ...` | CG2 (not built yet) |
| Waiver | a FAIL where the picture is right and the number is not | the gate row + the picture | `waive --gate --scope --words "<date> operator: ..."` | that view / sheet |
| go words (CG5, CG6) | later milestones | the tool's own line (mho / mhg) | the tool's record | cloth / groom |
| groom bind click (CG6) | later | "Click Bind in the editor for <groom>, tell me when it is done" | the tool's record | the groom |
| H3 review (CG8) | later | the shot set | `sign --item review ...` | done |

A sign covers the stage's fingerprint at the moment of signing. If the brief or the canvas changes after that, the sign
is void by itself and the operator is asked again.
