# Project profile: `.claude/lead-profile.md`

One committed file per repo: what this skill cannot know. Short; point to the repo's docs. Copy the block, delete what does not
apply. Without a profile, derive these from `CLAUDE.md`, CI config and build files, state the guesses and offer to save them.

```markdown
# Lead profile: <repo name>

## Commands
- Build: `<command>`; test: `<command>`
- Definition of done (local check): `<command>`, success marker `<text>`
- CI gate on a branch or commit: `<command>`, about <minutes> min
- Worktree setup / removal: `<command>` (or "none") / `<command>` (or `git worktree remove`)
- Repo scanners the review must see clean: `<commands>`

## Places
- Default branch: `main`; lead branch: `main` (or `lead/<date>`); prefixes: `feature/`, `fix/`, `spike/`, `docs/`
- Worktrees: `<path>`; briefs (TASKS files, handoffs): `<path>`
- Decision records: `<path>`; learnings file: `<path>`; doc ownership table: `<README section>`

## Permissions (as granted by the user, with the date)
- Lead may merge into the default branch / push it / push worker branches: yes/no each (<date>)
- Pull requests: never / lead opens / user opens; workers may push their own branch: yes/no

## Machines
- <name>: reach (local, `ssh <host>`, start target, Remote Control), OS, toolchain, clone path, GPU, memory, attached devices and how
  builds get there, what else runs there (shared GPU, another lead)

## Capacity
- Max building workers at once: <n> (why: cores, RAM, per-worktree disk <GB>, licences)
- Global locks: <one app window, one device, one simulator, a port>
- Disk: may be deleted when a job lacks room: <regenerable paths>; never: <paths>; reserve: <GB, or none>
- Models: <one model for all, or none>
- Shared quotas: <CI, paid APIs>

## Hot spots (always conflict)
- <lockfiles, generated code, registries, migrations, CI config>

## Worker rules for every common preface
- <background only, no windows; language; measurement; simulated items>

## Skills for this project
| Kind of work | Load first | Machine | Do not |
| --- | --- | --- | --- |
| <a run that failed> | `/<project skill>` (`skills/<name>/SKILL.md`), then <the tool or MCP server> | <where> | <the trap, one clause> |
| <editor work> | <our own tool>; `/<plugin>:<skill>` only for <what ours cannot do> | <where> | <...> |

- Built in, no file to check: `/code-review`, `/dataviz`
- Not used here: `/<skill>`, `/<plugin>:*` (<why, when it is not plain>)
```

## The skill map ("Skills for this project")

It gives each brief's "Load first" line. One row per kind of work.

- Read each `SKILL.md` before writing its row. The project's own skill or tool stands first; an installed one comes with the case
  where it is right. One the worker's session does not list is given as a file path.
- Names are written `` `/name` `` or `` `/plugin:name` ``: `` `/plugin:*` `` names all of a plugin: only for
  plugins the project does not use. MCP servers and command-line tools stand as plain words.
