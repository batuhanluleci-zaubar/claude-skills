# tripo-studio-mcp - vendor skill, not ours

- **Source:** Tripo's official skill, repository `Tripo-Developer/Tripo-Studio-MCP`, folder `skills/tripo-studio-mcp`, commit `72576b1`.
- **Version:** `0.1.12` (the `metadata.version` in `SKILL.md` and its "Skill release" line). The Tripo Studio MCP server checks the
  skill version it is used with and asks for an update when it is older than the server expects.
- **Vendored:** AachenUnreal `b48db4114` (2026-12-10); moved into `aachen-character` 2026-12-11 (AachenUnreal docs/chargen/19 s3).
- **Our only change:** the `description:` line is wrapped in double quotes, because `publish.sh` refuses an unquoted one. The body and
  `references/` are Tripo's text, unedited. Do not edit them here: update by copying a newer release over this folder, re-quote the
  description, and change the version in this file, `plugin/pipeline.json` (`vendored`) and the README.
- **Licence caveat (AachenUnreal docs/chargen/14 s6, 2026-12-09):** the vendor repository had no LICENSE file then, and that doc
  advised referencing the skill rather than vendoring it. Check the repository's licence before this plugin is shared outside Zaubar.
