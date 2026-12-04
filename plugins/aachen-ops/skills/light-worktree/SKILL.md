---
name: light-worktree
description: "Start a worker session on AachenUnreal without the app's 45 GB LFS checkout: make a GIT_LFS_SKIP_SMUDGE worktree under /Volumes/AachenAPFS/AachenUnreal-wt, then start_session with that cwd and use_worktree false; remove it only after its session is archived. Use whenever a lead or session starts a new AachenUnreal worker or worktree. · v2026-12-04 11:58"
---

# Light worktree for an AachenUnreal session

Why: the app's own worktree (`start_session` with `use_worktree: true`) runs `git lfs checkout` of every LFS file,
~45 GB per session; on 2026-12-01 two starts took the APFS image from 64 GB to 37 GB free, and stopping the checkout
failed both sessions (`lfs-restore-unverified`). Branch and merge rules: `docs/tooling/35` (shared branch
`development`, commit by path).

## Make it

If `Scripts/shared/light_worktree.sh` exists in the checkout (written by the repo-cleanup work, 2026-12-04), use it: it
skips the LFS smudge, leaves `webxr-lab/media/hls` out of a sparse checkout and runs `git lfs dedup`. Read its usage
line first (`sed -n 1,30p Scripts/shared/light_worktree.sh`); the planned form is

```bash
cd /Volumes/AachenAPFS/AachenUnreal
git fetch -q origin development
bash Scripts/shared/light_worktree.sh claude/<name> /Volumes/AachenAPFS/AachenUnreal-wt/<name> [--lfs "<glob>,<glob>"]
```

`--lfs` names the only LFS paths the task needs real content for. If the script is not there yet, or it fails, make the
worktree by hand:

```bash
cd /Volumes/AachenAPFS/AachenUnreal
git fetch -q origin development
GIT_LFS_SKIP_SMUDGE=1 git worktree add -B claude/<name> /Volumes/AachenAPFS/AachenUnreal-wt/<name> origin/development
git -C /Volumes/AachenAPFS/AachenUnreal-wt/<name> config core.trustctime false
```

- Check free space first (`df -h /Volumes/AachenAPFS`). If `/Volumes/AachenAPFS` is missing while the T7 is mounted,
  run `bash ~/.claude/bin/remount-aachen-apfs.sh` from a directory on the internal disk, then go on.
- The worktree has LFS pointers, not content. A task that needs a binary asset pulls only that path (`--lfs` of the
  script, or by hand `git lfs pull --include="<path>"`). A task that opens the editor on this tree is not a light-worktree task.

## Start the session

`start_session` with `cwd: "/Volumes/AachenAPFS/AachenUnreal-wt/<name>"` and `use_worktree: false`. The brief names the
branch `claude/<name>`, the lead's address for questions, and "commit by path, push the branch".

If session starts are refused, a background Agent with its own worktree made the same way is the fallback; never the
app's worktree for this repo.

## Remove it

1. The worker's session is archived first (`list_sessions {"linked": true}`: its folder is no live session's cwd).
2. `git worktree remove /Volumes/AachenAPFS/AachenUnreal-wt/<name>`; it leaves `.DS_Store` behind: remove the
   remainder by its literal path. Never a glob, never a live session's cwd.
