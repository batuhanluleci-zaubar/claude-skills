# claude-skills

Zaubar's Claude plugin marketplace and, since 2026-11-25, the source of its skills. One repository; every install
updates from here.

| Path | What |
| --- | --- |
| `src/<name>/skill/` | **the source** of a one-skill plugin (`lead`, `aura-video`, `summary`): `SKILL.md`, `references/`, `scripts/`, `evals/`. Edit here. |
| `src/<name>/skills/<skill>/` + `src/<name>/plugin.json` | **the source** of a several-skill plugin (`aachen-*`) and its manifest (name, description) |
| `src/<name>/plugin/` | plugin-level source files (hooks) that sit beside the skill in the published plugin |
| `plugins/<name>/` | **the published plugin** Claude Code and claude.ai install: a stamped copy. Never edit by hand. |
| `.claude-plugin/marketplace.json` | the marketplace `zaubar-skills` |
| `publish.sh` | copies `src/` into `plugins/`, stamps the version, lands everything through one pull request |
| `tests/publish_test.sh` | publish.sh end to end on a scratch repository with stub `gh` / `claude`: from a worktree and from the main clone |

## Changing a skill

```bash
git checkout -b change/<topic>          # from an up-to-date main
# edit src/lead/skill/...
git add -- src && git commit -m "lead: <what is true now>"
./publish.sh                            # stamps plugins/, opens the PR, squash-merges it, returns to main
                                        # (from a worktree while main is checked out elsewhere: parks on origin/main)
```

`publish.sh` publishes what is COMMITTED on the current branch, refuses a dirty tree, bumps `version` in `plugin.json`
(Claude Code updates only when it changes; claude.ai's organization sync triggers on a merged pull request with a version
bump) and checks that `SKILL.md`'s description is one double-quoted line (an unquoted `: ` hides the skill from the
model in Claude Code 2.1.330). `./publish.sh --vendor <dir>` also writes the unstamped source into another repository's
folder (zaubar-xr-engine keeps such a copy for its cloud sessions).

`./publish.sh --vendor-skills <plugin>[,<plugin>...] <dir>` writes each skill of those plugins, unstamped, into
`<dir>/<skill>/` and leaves other folders in `<dir>` alone (AachenUnreal's `.claude/skills/`).

Until 2026-11-25 the source lived in zaubar/zaubar-xr-engine under `tools/claude-home/skills/lead/` and was published by
`tools/claude-home/publish-skills.sh` there. That script is retired: running an old copy of it would publish an old skill
over this one.

## Installing

- Claude Code (any machine): `claude plugin marketplace add batuhanluleci-zaubar/claude-skills`, then
  `claude plugin install lead@zaubar-skills`; turn auto-update on for this marketplace (`/plugin` > Marketplaces).
  By hand: `claude plugin marketplace update zaubar-skills && claude plugin update lead@zaubar-skills`.
- claude.ai (any plan): Customize > Plugins > Add > Add marketplace, enter `batuhanluleci-zaubar/claude-skills`, keep
  "Sync automatically" on, then install `lead`.

Details and the cloud-session route: `src/lead/skill/INSTALL.md`.

## AachenUnreal skills (2026-12-04)

The operator wants our skills together (2026-12-04). The AachenUnreal project skills now have their source here, in four
domain plugins; the project repository keeps a vendored copy so its sessions, its Codex mirror and its cloud sessions
work unchanged.

| Plugin | Skills |
| --- | --- |
| `aachen-splat` | `gaussian-splat-pipeline`, `splat-gate`, `splat-compare-link`, `splat-experiment` |
| `aachen-metahuman` | `metahuman-mocap`, `mocap-take-intake`, `metahuman-ai-pipeline`, `asset-review` |
| `aachen-video` | `spatial180-video`, `talking-head-video` |
| `aachen-ops` | `aura-ship` (new), `mini-ops` (new), `light-worktree` (new) |
| `aachen-character` | every character skill (2026-12-11, AachenUnreal docs/chargen/19 s3): `character-from-zero` (entry), `character-from-image`, `tripo-studio-mcp`, `metahuman-character`, `metahuman-from-mesh`, `metahuman-groom`, `metahuman-garment`, `character-garment-handoff`, `metahuman-outfit`, `character-cloth-check`, `metahuman-jewellery`, `metahuman-voice`, `metahuman-android-parity`, `character-motion-takes`, `character-to-splat-handoff`, `character-4d-splat`; the order in `plugin/pipeline.json` |

**Moved 2026-12-11 (lead: one home per skill).** If you have only `aachen-metahuman` or `aachen-splat` installed, these skills now come from `aachen-character` - install it: `metahuman-character`, `metahuman-from-mesh`, `metahuman-groom`, `metahuman-garment`, `metahuman-outfit`, `metahuman-jewellery`, `metahuman-android-parity` (from `aachen-metahuman`) and `character-4d-splat` (from `aachen-splat`). Skill names did not change. `character-head-source` is retired: use `character-from-image`.

**Vendor skill inside `aachen-character`:** `tripo-studio-mcp` is Tripo's own skill (`Tripo-Developer/Tripo-Studio-MCP`, commit `72576b1`, version **0.1.12**; the Tripo server checks the version). Only its description is quoted; never edit its body. Source, update steps and a licence caveat: `src/aachen-character/skills/tripo-studio-mcp/SOURCE.md`; the version is also in `plugin/pipeline.json` (`vendored`).

### Decision and reasons

- **Source here, copy vendored back** (the zaubar-xr-engine route). AachenUnreal's `CLAUDE.md` links
  `.claude/skills/<name>/`, `Scripts/shared/sync_codex_mirror.py` generates `.agents/skills/` + `AGENTS.md` from
  `.claude/skills/`, and cloud sessions see only what is in the repository. A vendored copy keeps all three working
  with no change in AachenUnreal; a plugin-only route would break the links, the mirror and cloud sessions.
- **Four domain plugins, not one `aachen` plugin and not one plugin per skill.** A domain is what a machine or a person
  installs together (a splat worker does not need the 11 MetaHuman skills); one plugin per skill would be 20 entries
  and 20 installs; one big plugin would load ~20 descriptions into every session. Skill names stay as they were, so
  every link and every habit keeps working.
- **Content unchanged.** The 15 moved skills are byte-identical to AachenUnreal `origin/development` 7f190ca87 except
  one line each: `description:` is now one double-quoted line (publish.sh refuses an unquoted one; three of them held
  `": "`, which hides a skill in Claude Code 2.1.330).
- **Where a session gets them.** In AachenUnreal, from the vendored `.claude/skills/` (do not also install the
  `aachen-*` plugins on a machine that opens AachenUnreal, or each skill appears twice). Elsewhere (claude.ai, another
  repository, a fresh machine), from the plugins.
- **Editing.** Edit here only, on a `change/<topic>` branch, publish one branch at a time, then vendor. A hand edit in
  AachenUnreal's `.claude/skills/` is overwritten by the next vendor run; `.agents/skills/` is generated and never edited.

### Vendor into AachenUnreal (after `publish.sh` merged the change)

```bash
cd ~/claude-skills-wt && git checkout main && git pull --ff-only    # the main checkout on this MacBook
./publish.sh --vendor-skills aachen-splat,aachen-metahuman,aachen-video,aachen-ops,aachen-character /Volumes/AachenAPFS/AachenUnreal/.claude/skills
cd /Volumes/AachenAPFS/AachenUnreal
python3 Scripts/shared/sync_codex_mirror.py           # shows what would change
python3 Scripts/shared/sync_codex_mirror.py --write
git add -- .claude/skills .agents/skills AGENTS.md
git commit -m "skills: vendor aachen-* from claude-skills <commit>" -- .claude/skills .agents/skills AGENTS.md
git push origin development
```

On `main` with nothing to publish, `publish.sh` vendors and stops at "already up to date".

### Inventory (2026-12-04)

Project skills, AachenUnreal `.claude/skills/` (refs = files under `docs/` naming the skill; mem = project memory files):

| Skill | Size | Last change | Refs / CLAUDE.md / mem | Kind | Note |
| --- | --- | --- | --- | --- | --- |
| character-4d-splat | 40 KB | 2026-12-03 | 11 / yes / 0 | project | the live strand |
| gaussian-splat-pipeline | 44 KB | 2026-11-01 | 5 / yes / 0 | project | static scenes (hall); overlaps the user-level `atlas-splats` only in name |
| metahuman-character | 20 KB | 2026-11-03 | 6 / yes / 12 | project | |
| metahuman-from-mesh | 24 KB | 2026-11-02 | 16 / yes / 5 | project | |
| metahuman-groom | 8 KB | 2026-11-02 | 4 / yes / 6 | project | |
| metahuman-garment | 32 KB | 2026-11-02 | 5 / no / 0 | project | Blender stage before `metahuman-outfit` (not a duplicate) |
| metahuman-outfit | 20 KB | 2026-11-02 | 4 / yes / 1 | project | |
| metahuman-jewellery | 8 KB | 2026-11-03 | 2 / yes / 4 | project | |
| metahuman-mocap | 12 KB | 2026-11-02 | 6 / yes / 1 | project | solve; `mocap-take-intake` is the step before it |
| mocap-take-intake | 8 KB | 2026-11-02 | 9 / yes / 0 | project | |
| metahuman-android-parity | 56 KB | 2026-11-02 | 7 / no / 1 | project | 22 commits in 90 days, the most edited |
| metahuman-ai-pipeline | 16 KB | 2026-09-12 | 4 / no / 0 | project | **likely dead**: oldest, unlinked, superseded by `metahuman-from-mesh` + `metahuman-mocap`; retire after the operator agrees |
| asset-review | 88 KB | 2026-11-02 | 11 / no / 1 | project, general-ish | UE garment review with scripts; could serve other UE projects |
| spatial180-video | 40 KB | 2026-11-02 | 7 / yes / 0 | project | |
| talking-head-video | 16 KB | 2026-10-12 | 4 / yes / 2 | project | Rotrud-only; videos only on request (memory), rarely used |

User-level `~/.claude/skills/` (not moved in this change):

| Skill | Size | Last change | Kind | Proposal |
| --- | --- | --- | --- | --- |
| report | 52 KB | 2026-10-20 | ours, general (all repos) | move here as its own plugin |
| asana | 36 KB | 2026-11-21 | ours, general | move here as its own plugin |
| blend-turnaround | 152 KB | 2026-11-26 | ours, general | move here as its own plugin |
| vehicleforge | 32 KB | 2026-08-29 | ours, other project | move here, or retire if that project is closed |
| atlas-blender, atlas-flythrough, atlas-splats, worldlabs-cli | 12-740 KB | 2026-12-02 | World Labs', Apache-2.0 | leave: upstream owns them |
| unity-mcp-skill | 156 KB | 2026-11-05 | third party (MCP for Unity sync) | leave |
| synced | 16.7 MB | - | claude.ai's synced copies, app-managed | leave; never edit |

Already here: `lead` (general), `aura-video` (Aura, general enough for any Aura repo), `summary` (general: one-screen status of the tracker tasks and running work), `critic` (general: a standing critic that attacks a result's measurement and returns ranked findings with settling tests), `asana-fancy` (general: how Asana comments and descriptions look, as valid Asana rich text), `slack-fancy` (general: the same look for Slack messages, paste-ready), `zaubar-design` (general for our own pages, panels and artifacts: tokens, patterns, the measuring script `check.mjs` and the gate before the owner sees a page), `one-at-a-time` (general: one topic in one short sentence, then ask whether to go on; a skill only holds once it is loaded, so the same rule must stand in `~/.claude/CLAUDE.md` of every computer to hold in every talk; keep the two in step).
