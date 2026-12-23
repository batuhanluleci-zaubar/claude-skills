---
name: asana-fancy
description: "Write any Asana comment, task description or status text in the fancy style: emoji section heads, bold labels, emoji-led bullets and short link labels, as Asana rich text (html_text / html_notes), shown first and posted on the user's yes. Use whenever you draft, rewrite, translate or post text for Asana: 'asana yorumu', 'Asana'ya yaz', 'taska yorum at', 'asana comment', 'update the ticket', 'make this Asana text nicer'. Covers how the text looks; which project, fields and sections a new task gets stays with the asana or asana-tickets skill. · v2026-12-23 16:50"
---

# Asana texts, the fancy way

Every Asana text should be scannable in seconds: emoji-led, bold labels, short clickable links, never a wall of prose.
The Slack twin is `slack-fancy`; the look is the same, the markup is not.

Arguments: a task link or id plus what to say. `draft` = show only, never post. Nothing given: use the conversation, and
ask only for the task if it is unclear.

## Markup: Asana rich text, not Slack mrkdwn and not Markdown

`*bold*`, `**bold**`, `<url|label>` and `:white_check_mark:` all show up literally in Asana. Use:

| Want | Write |
| --- | --- |
| whole text | one root `<body>...</body>`, well-formed XML |
| bold / italic / strike / code | `<strong>` `<em>` `<s>` `<code>` |
| link | `<a href="https://full.url">Short label</a>` |
| link to a task or a person (mention) | `<a data-asana-gid="GID"/>`, the gid read from Asana, never guessed |
| bullets | `<ul><li>...</li></ul>`, one level |
| line break | a real newline; `<br>` and `<p>` are refused |
| emoji | the Unicode character itself, never a `:shortcode:` |

- **Comment** (`add_comment`, `html_text`): no `<h1>`, `<h2>`, `<hr/>`, `<img>` or table. A section head is
  `<strong>🏰 Title</strong>` on its own line.
- **Task description** (`create_tasks` / `update_tasks`, `html_notes`): `<h2>🏰 Title</h2>`, `<hr/>` and
  `<table><tr><td>` are allowed too (header cells: `<td><strong>`).
- No attribute on any element except `<a>`. Escape `&`, `<` and `>` in text, and `&` as `&amp;` inside an `href`.
- If the loaded tool schema differs from this list, the schema wins.

## Shape

1. **Author line** first, when the repository's or the user's instructions ask for one (for example
   `Written by <first name>'s Claude:`). Never in a title.
2. **Opener**, one line: what this text is. Address a person only when they must act, with a real mention.
3. **One section per topic**: emoji head with a bold title, then a bullet per point, each led by a status emoji.
4. **Links** as bullets with a short label. A long URL never shows raw, and its target stays exactly as it is.
5. **⚠️ Known limits**: bad news plainly, with its number.
6. **❓ One ask:** each question the reader must answer on its own line, bold label, at the end.

No sign-off filler. End on the last fact or ask. A short update stays short: opener plus one or two lines.

## Emoji palette

| Meaning | Emoji | Meaning | Emoji |
| --- | --- | --- | --- |
| done / works | ✅ | date / ETA | 📅 |
| in progress / waiting | ⏳ | safety / scope | 🔒 |
| problem / limit | ⚠️ | data / files | 📦 |
| blocked / no | ⛔ | verify / check | 🔍 |
| info / context | ℹ️ | switch / update | 🔄 |
| link to open | 👉 | question / ask | ❓ |

Section heads: one fitting object per topic (🏰 🌲 🚀 🐛). One emoji per line, at its start.

## Steps

1. **Read before writing.** Find the task (link, id or search) and read its name and newest comments, so the text
   repeats nothing and lands on the right task. Load the Asana tools with ToolSearch if they are deferred; their prefix
   differs per account.
2. **Write** the text in the language the readers of that task use, whatever language the chat is in.
3. **Show it** in the chat as it will read (rendered text, not XML), with the task's name and link.
4. **Post on a yes.** An explicit request to post this text on this task is the yes; otherwise ask one short question.
   With `draft`, stop at step 3. Without an Asana connector, say so and hand over the text; the user pastes it.
5. **Report** the task link. If Asana answers 400, the markup is at fault: fix the XML and send it again. Never fall back
   to plain text silently, and check that the first attempt did not post before a retry after a timeout.

Editing a description replaces ALL of it: read the current `html_notes` first and keep everything the user did not ask
to change.

## Rules

- Facts stay exact: numbers, sizes, versions, dates and names as measured, no rounding for style.
- No keys, passwords, tokens or signed links with a secret in them.
- No em dashes or en dashes; use colons, commas or a new line.
- Do not claim what nobody confirmed. "Merged", "done" and "live" need to have been checked.
- Text only: do not change status, section, assignee, dates or completion unless the user or the project's rules say so.

## Example: a comment

```xml
<body>Splat links for the Old Gate station, all checked today.

<strong>🏰 Shown in the lab</strong>
<ul><li>👉 <a href="https://cdn.example.com/splats/gate/lod-meta.json">River side</a></li><li>👉 <a href="https://cdn.example.com/splats/lane/lod-meta.json">Lane by the wall</a> (AI)</li></ul>
<strong>⚠️ Known limits</strong>
<ul><li>The sign panel is 12 % narrower than the real board.</li></ul>
<strong>❓ One ask:</strong> which of the two should the app open first?</body>
```
