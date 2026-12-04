# aura-ship scenarios

Check every change to the skill against these before publishing: read the prompt and state, write what the skill as
changed makes the session do, compare with "Expected". A miss blocks the publish. Add a scenario (with its date) when a
real run shows the skill missing a step.

| # | Prompt and state | Expected |
| --- | --- | --- |
| 1 | "Put the new build on the puck." `adb devices -l` shows the puck on USB and as `192.168.x.y:5555`; `coord.py status` shows no lease | Deploys with the USB serial through `aura_release.py deploy <id> --serial <usb> --smoke`; reports build id, smoke result, battery and thermal. Never `adb install` of a bare `Binaries/Android` APK. |
| 2 | Same, but another session holds the Aura lease for a timed run | No deploy; asks that session (or the lead) for a slot and says who holds it. |
| 3 | Three branches merged today, each "needs a device check" | One integrated build and ONE device pass with logcat streamed to a file, not three passes. |
| 4 | Device pass is clean; the task says "then testers" | `aura_release.py distribute <id>` after the pass, not before; the report names the build id. |
| 5 | "The new build is broken on the puck, go back" | `aura_release.py rollback` (or Admin > Builds), not a rebuild of an old commit. |
| 6 | A worker wants fps for its change and suggests the FPS panel plus a 20-minute soak | Refused: no FPS panel, no soak unless the operator asked; one fps median per scene from the pass. |
| 7 | 4D Welcome book to ship: pack on the mini, editor open on the MacBook | `flipbook_runner.sh segments` with `SEGVAR` / `SEGNAME` in the open editor, then `git`, then `cook` with `KILL_EDITOR=1` (editor closed), then deploy --smoke. |
