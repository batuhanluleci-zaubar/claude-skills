---
name: zaubar-design
description: "Zaubar's own designer: how a page, panel, app window or artifact of ours has to look, read and move, and the gate it passes before the owner sees it. Use it before you draw, build, restyle, review or approve any interface of ours (Face Lab / Face Generation Lab, its Mac app and Blender panel, ZaubarDisk, machine monitors, Glassworks pages of our own, reports and artifact pages), also when the request only says 'make a page', 'does this look right', 'may the owner see it', 'tasarım', 'sayfayı güzelleştir', 'gate'. It brings the tokens, the page patterns, the words, the order in which the other design skills are asked, a measuring script and the owner's taste as he said it."
---

# Zaubar design: the result is the hero, everything else is quiet

Our tools do heavy work for people who are not engineers. A page of ours answers one question with one large thing, says what happens next, and gets out
of the way. Most drafts fail in the same few places, and general design skills do not know them because they are ours: this skill carries those.

**Two jobs.** *Making* a page: sections 1 to 4, then the gate on your own work. *Judging* a page: section 5; read `references/gate.md` first.

## 1. Before anything is drawn

Write down four lines; if one stays empty, find out before you draw.

1. **Who comes here, with what question?** One question a page. "How long still?" "What went wrong and what do I do?" "Which one is good?"
2. **The hero:** the one large thing that answers it. Our own result (a figure, a head, a film) or one number, never both at the same size.
3. **The one deed:** the one filled button. Its verb names what happens and to what ("Go on with the clothes", not "Continue").
4. **What is known, what is not.** For each fact the page will claim: who checked it? Nobody = it is shown as not checked.

Then the states, now and not later: empty, loading, running, waiting, stopped, failed, no connection, not allowed, done, and none left after a filter.
Each has one sentence and a way on. Most of the time a page of ours is *not* in its beautiful state.

## 2. The look

Values: `references/tokens.md`. Copy the block; nobody types a colour or size by hand.
**Site, Mac app and Blender are one design:** the app shows the page itself, Blender takes its order, names, signs and states. Whatever you change, say what the other two get:
`references/one-design.md`.

- **The figure stands on the page itself**, cut out, on white or on the dark ground. No frame, card, gradient, glow or shadow around it. A frame says
  "picture of a thing"; without one it is the thing. This is the first sign that a page is ours.
- **The photo stays beside the result**, always, small. Everybody's first question is "is it like the photo?".
- **One filled button a view**, and none where there is nothing to do (a run that goes on well); everything else is plain text in `blue`, or in `quiet` when it is not for now. Nothing else is filled blue, not even
  the chosen place in the menu, or the eye has two targets.
- **No boxes around facts.** A card is only for something one can open. Space groups; if you want a border, try 16 px more space first.
- Text is 14 px or more, 13 only for labels. One size jump should be visible from two metres: 16 beside 96, not 16 beside 20.
- One accent. Green, amber and red only for a state, always with a sign and a word as well.
- Light is white (`#ffffff`), dark follows the system until the person chooses.

Shells, heroes and the shape of each kind of page: `references/patterns.md`. Read it when you make a page; take the nearest one before you invent.

## 3. The words

- Plain, short, present: "The hair grows", "about 39 min left". Say it to a colleague at the door; if they ask "what does that mean?", rewrite.
- No name of a machine, engine, file, stage number or error code in what is seen first. The engine's own sentence is one click away, whole, for the
  person who repairs it.
- **A stop or fault answers four things in this order:** what went wrong in the thing itself ("The left sleeve cuts into itself"), what is kept, what
  going on costs in minutes **and** at most in money, and the button. A person who reads only the first line and the button must decide correctly.
- **Never say more than was checked.** Not checked = an empty ring and "not checked yet", never green, never a tick. A wrong green costs more trust
  than ten honest gaps. The same for promises: "Pause keeps everything" only when it has been tried.
- Money: spent so far, and the most it can be. Time: "about", in whole minutes; a clock to the second is a false claim.
- While something runs: "You can close this page. The figure goes on." and a way to be told. Otherwise people sit and watch for an hour.
- German, English (and Turkish) together, room for 30 % longer; real umlauts; no dashes as punctuation; the reader's own way of writing money
  (`$1.60`, `1,60 $`). Buttons are verb and noun and keep their name to the end: "Stop figure" leads to "Figure stopped".

## 4. Motion

It shows a change or follows the hand; otherwise nothing moves. No loop, scan line, pulse or shimmer that runs by itself: it claims progress that
nobody measured. Only `transform` and `opacity`; times in the tokens; with reduced motion the end state is there at once.
A film of our own result may play by itself as the hero, with a pause button, and stands still with reduced motion.
One moment may be large: the figure gathering out of points from the photo. That one is our sign; do not add a second.

## 5. The gate: may the owner see it?

`references/gate.md` has the twelve questions, who decides which part of each, and the list of faults that pages of ours really had. The order:

1. **Measure:** `node scripts/check.mjs <url or file.html> <folder for pictures>` (Chrome, Node 22 or newer, under a minute). It opens the page at 1440, 1024, 768 and 390,
   light and dark, and prints the twelve questions with NO, ok or look, the faults under each. "ok" covers the machine's part only: `gate.md` says what is left for the eye.
   Ends with 0 when no number says NO, 1 when one does, 2 when it could not look (or landed on another page, such as a sign-in).
2. **Look** at the pictures, not at the code. Cover the text: is it still clear what it is and what to press? Take one thing away: is it missed?
3. **Read every word** as a stranger. Ask of each claim "who checked it?", of each number "from where?", of each promise "tried?".
4. **Walk it:** the main deed, then the way back, then the bad way (it stops, the net goes, the wrong button). Count clicks and waits.
   Destroying something is never beside the main deed, never filled, and asks once, saying what is lost and what it cost.
5. **Ask for what is missing.** Reviewers see what is there; our worst faults were absent things: the photo, the highest price, the other runs, "you can
   close this page", dark, German, the phone.
6. **Strangers:** before the owner sees a new page, two or three readers who did not make it do three tasks without help. Cure what stopped them.

The answer is yes or no, then the faults, worst first, one line each: what, where, the cure. "Partly" is a no. What you did not check is named.
Say what is good too when it must stay, so that it is not cured away.

## 6. The other design skills

`references/skills-order.md`: which installed skill is asked for what, and in which order. They know design; they do not know us. Where one of them
disagrees with this skill or with the owner's words (`references/taste.md`), ours holds. Typical: they shrink the one large number, add cards, propose
an own typeface or colour world for each page.

## 7. Files

| Read | When |
|---|---|
| `references/tokens.md` | before the first line of CSS: values, the block to copy, Blender's part |
| `references/one-design.md` | anything that exists on the site, in the app or in Blender; replacing an old view |
| `references/patterns.md` | making a page: shell, start, running, stopped, gallery, one thing, compare, take away, settings |
| `references/gate.md` | judging a page, also your own |
| `references/taste.md` | when two ways are open, or somebody asks "why like this?" |
| `references/examples.md` | good and bad side by side, from our own pages |
| `references/skills-order.md` | when you want the help of another design skill |

Newer truth wins: where the project has its own tokens or word file (Face Lab: where they are stands in `one-design.md`), use those and tell the lead when this skill is behind.
