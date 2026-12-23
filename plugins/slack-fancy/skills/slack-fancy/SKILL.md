---
name: slack-fancy
description: "Write any Slack message the user will send (a reply to a colleague or client, a status update, a channel post, a DM, a question to someone) in Slack's 'fancy' style - mrkdwn with emoji section heads, bold labels, emoji-led lines and short link labels - handed over as one paste-ready block. Use whenever you draft, rewrite or translate a Slack message, a 'mesaj taslağı', 'Slack'e yaz', 'Slack cevabı', or the user pastes a Slack text and asks for it nicer. Never posts anything. · v2026-12-23 16:52"
---

# Slack messages, the fancy way

The user wants every Slack message they send to look "fancy": scannable, emoji-led, with bold labels and short
clickable links, never plain prose with dash bullets. You draft; the user posts. Never send or post a message yourself.

## Format (Slack mrkdwn, not Markdown)

- Bold is `*text*` (one asterisk), italic `_text_`, strike `~text~`, inline code `` `x` ``. Never `**`, never `#` headings
  (Slack shows them literally).
- Link: `<https://full.url|*Short label*>`. A long URL (viewer links, signed links) always gets a label, so it never
  shows raw. Leave the URL exactly as it is: no re-encoding, no shortening services.
- Bullets: `•` or an emoji at the line start. No nested lists deeper than one level.
- Emoji as `:shortcode:` (Slack renders them): see the palette below.
- A blank line between sections; no horizontal rules (Slack has none in mrkdwn).

## Shape

1. **Opener** (one line): `:wave: Hi <name>, <what this message is>.`
2. **One section per topic**: an emoji head with a bold title (`:church: *Cathedral courtyard*`), then one short line
   per point, each led by a status emoji, then a `:point_right: <url|*Open ...*>` line if there is a link.
3. **Limits / risks**: `:warning: *Known limits*` with `•` lines. Say bad news plainly, with its number.
4. **Asks**: each question the reader must answer gets its own line with `:straight_ruler:` / `:question:` and a
   bold `*One ask:*`, so it cannot be missed.
5. **Status block** for process updates: one emoji-led line per item, with a bold label (`*Status:*`, `*ETA:*`,
   `*Scope:*`).
6. No sign-off filler ("Let me know if you have any questions"). End on the last fact or ask.

## Emoji palette

| Meaning | Emoji |
| --- | --- |
| done / works | `:white_check_mark:` |
| in progress / waiting | `:hourglass_flowing_sand:` |
| problem / limit | `:warning:` |
| blocked / no | `:no_entry:` |
| info / context | `:information_source:` |
| link to open | `:point_right:` |
| question / ask | `:question:` or a fitting object (`:straight_ruler:` for a measurement) |
| date / ETA | `:calendar:` |
| safety / scope | `:lock:` |
| data / files | `:package:` |
| verify / check | `:mag:` |
| switch / update | `:arrows_counterclockwise:` |
| section heads | pick one fitting object per topic (`:church:`, `:evergreen_tree:`, `:ladder:`, `:rocket:`, `:bug:`) |

## Rules

- Language: the language the recipient uses (English for colleagues and clients unless the user says otherwise),
  whatever language the chat is in.
- Facts stay exact: numbers, sizes, versions, dates and names exactly as measured; no rounding for style.
- No secrets in a message: no API keys, passwords or tokens; ask for keys to go through a password manager or a 1:1
  handover, never Slack.
- No em dashes or en dashes; use colons, commas or a new line.
- Do not claim what nobody confirmed ("approved host" only if someone said so in writing).
- Hand the message to the user in ONE fenced code block (```), ready to paste, with one line before it naming who it is
  for. A second, separate block only for a second recipient.
- Short messages stay short: a one-question DM is an opener plus one emoji line, not a full layout.

## Example (excerpt)

```
:wave: Hi Alex, here's the next Old Town round. All four scenes are updated; the links open straight in the viewer.

:church: *Cathedral courtyard*
:white_check_mark: Floaters and the grey video sky are out
:white_check_mark: Your sign photo on a flat panel where the sign stands
:point_right: <https://staging.example.com/viewer?scene=courtyard|*Open the courtyard*>

:warning: *Known limits*
• The ladder sign panel is about 10-15 % narrower than the real board.
:straight_ruler: *One ask:* could you send the real width of one sign board (e.g. Station 17)?

:package: *Hosting*
:hourglass_flowing_sand: *Target host:* waiting on a key; who else can issue one while Sam is away?
:calendar: *ETA:* one working day after we have a host and a key, before 31 Dec.
```
