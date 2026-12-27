# Tokens

The source is `docs/plans/design-1226/tokens.json` in `zaubar-tools` (until it is merged: on the branch of the page). Its `build.py` makes the site's CSS and Blender's part; `build.py --site` writes the
page's token file. Work on the site or the app: use that made file, change the source, never the made file. A page of its own (report, artifact): copy this block.

```css
:root{color-scheme:light;
 --bg:#ffffff;--mist:#f2f4f8;--line:#dfe4ec;--ink:#141d2b;--quiet:#586476;--blue:#2459d6;--on:#ffffff;--ok:#1d7a4d;--warn:#8a5200;--bad:#b3261e;
 --stage:#1b1b1c;--stage-line:#38383a;--stage-ink:#f1f1f2;--stage-quiet:#b3b3b8;                                  /* films and pictures of machines only */
 --out:cubic-bezier(.16,1,.3,1);--edge:max(32px,4vw);--rail:200px;
 font:400 16px/1.5 Inter,system-ui,-apple-system,"Segoe UI",sans-serif}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark;
 --bg:#0b1018;--mist:#151c28;--line:#273142;--ink:#eef2f8;--quiet:#9aa7ba;--blue:#8fb0ff;--on:#0b1018;--ok:#6fd3a0;--warn:#f0b863;--bad:#ff968b}}
:root[data-theme=dark]{color-scheme:dark;
 --bg:#0b1018;--mist:#151c28;--line:#273142;--ink:#eef2f8;--quiet:#9aa7ba;--blue:#8fb0ff;--on:#0b1018;--ok:#6fd3a0;--warn:#f0b863;--bad:#ff968b}
html{background:var(--bg);color:var(--ink)}
:focus-visible{outline:3px solid var(--blue);outline-offset:3px}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}}
```

| | Values |
|---|---|
| Type | giant 96 (phone 64), display 64 (phone 40), figure 44, page 28, title 20, body 16, small 14, meta 13 (labels only). On the site the largest grow with the window: head 40 to 84, count 76 to 168. Weights 400, 500, 600. Large type -0.03em, line height 1.05; text 1.5. Changing digits `tabular-nums`. Lines end before 70 characters |
| Space | 4 8 12 16 24 32 48 inside a view, 64 96 128 between scenes |
| Corners | control 8, panel 12, picture 28, pill 999 |
| Heights | finger 44, everywhere on site and app (with a mouse 36 is the lowest, only in a tool that is never touched), the one main button 56 |
| Shell | bar at the left 200, only signs with small words 96 (821 to 1100 px wide), tabs at the bottom 68 (820 and less) |
| Motion | press 100, open 150, list 200, picture 300, large change 700 ms, out faster than in; rows 40 ms apart, 400 in all |
| Signs | 22 px, one line weight, never emoji |

Colour rules: `quiet` still reads 4.5 to 1 on `bg` and `mist`; nothing paler carries text. `blue` is for the one filled button, links and the focus. A chosen
place in the menu is `line` on `mist` with `ink` 600; only its sign is `blue`.
No fonts from outside in a single-file page: the list above falls back to the system's face.

**Blender** draws in its own theme and type: `one-design.md`. One tab, one open part at a time, one tall button.
