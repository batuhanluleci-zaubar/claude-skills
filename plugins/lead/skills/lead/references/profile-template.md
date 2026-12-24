# Project profile: `.claude/lead-profile.md`

One file per repo, committed, read by the lead before planning. It holds what this skill cannot know about the
repo. Keep it short; point to the repo's own docs instead of copying them. Copy the block below, delete what does
not apply, fill the rest.

```markdown
# Lead profile: <repo name>

## Commands
- Build: `<command>`
- Test: `<command>`
- Definition of done (local check): `<command>`, success marker `<text>`
- CI gate on a branch or commit: `<command>`, slowest job about <minutes> min
- Worktree setup inside a new worktree: `<command>` (or "none")
- Worktree removal: `<command>` (or `git worktree remove`)
- Repo scanners the review must see clean: `<commands>`

- Other machines for `scripts/preflight.sh --hosts`: `<host1,host2>` (or none)
- Token budget default: `<USD per day, API-list price>` (`lead.py init --budget-usd`); risk globs for BIG: `<*.usf,*.cu,...>`
- Models: `strongest=<id>` (default the Opus id); the lead may switch its own model: yes/no

## Places
- Default branch: `main`; lead branch: `main` (or `lead/<date>`)
- Branch prefixes: `feature/`, `fix/`, `spike/`, `docs/`
- Worktrees directory: `<path>`
- Briefs directory: `<path>` (TASKS files, handoffs); lead state: `.lead/` (default, git-excluded) or `<path>`
- Decision records: `<path>`; learnings file: `<path>`
- Doc ownership table: `<README section>`

## Permissions (as granted by the user, with the date)
- Lead may merge into the default branch: yes/no (<date>)
- Lead may push the default branch / worker branches: yes/no (<date>)
- Pull requests: never / lead opens / user opens
- Workers may push their own branch: yes/no

## Machines
- <name>: how to reach it (local, `ssh <host>`, start target / preset, Remote Control), OS, toolchain and version,
  repo clone path, GPU, attached devices, what else runs there (shared GPU, another lead)
- Artifact route: where builds made on one machine are copied to reach the device machine

## Capacity
- Max building workers at once: <n> (why: cores, RAM, per-worktree disk <GB>, licences)
- Global locks: <one app window, one device, one simulator, a port>
- Disk floor: below <GB> free, delete regenerable output first: <paths>; never: <paths>
- Shared quotas: <CI API, paid APIs, rate limits>

## Hot spots (always conflict)
- <lockfiles, generated code, central registries, migrations, CI config>

## Worker rules to put in every common preface
- <background only, no windows; language rules; measurement rules; simulated items>

## Skills for this project
| Kind of work | Load first | Machine | Do not |
| --- | --- | --- | --- |
| <a run that failed> | `/<project skill>` (`skills/<name>/SKILL.md`), then <the tool or MCP server> | <where> | <the trap, one clause> |
| <editor work> | <our own tool>; `/<plugin>:<skill>` only for <what ours cannot do> | <where> | <...> |

- Built in, no file to check: `/code-review`, `/dataviz`
- Not used here: `/<skill>`, `/<plugin>:*` (<why, when it is not plain>)
```

## The skill map ("Skills for this project")

The lead takes each brief's "Load first" line from it. One row per kind of work the project has.

- Facts only: read each `SKILL.md` before its row is written, never guess from the name. The project's own skill or tool stands first; an
  installed one comes with the case in which it is the right one. A skill the worker's session does not list is given as a file path.
- Written `` `/name` `` or `` `/plugin:name` ``: `scripts/lead.py skills` finds names by that form. `` `/plugin:*` `` names all of a plugin: only for
  plugins the project does not use. MCP servers and command-line tools stand as plain words.
- Every installed skill is in a row, in "Built in" (no file on disk) or in "Not used here", so a new one shows.
- The file is in git, the check looks at the machine it runs on: a plugin missing there is told but not counted.

Without a profile, the lead derives these from `CLAUDE.md`, CI config and build files, states the guesses in the
state (`lead.py note`), and offers to save them here.
