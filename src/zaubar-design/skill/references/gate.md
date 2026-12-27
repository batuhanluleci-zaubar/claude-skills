# The gate

A yes needs all twelve, each with its proof (a picture, a number, a line). "Partly" and "later" are no.

`node scripts/check.mjs <url or file.html> <folder>` answers what a machine can decide and prints this list with **NO**, **ok** or **look** for each number.
"NO" is a fault until you show why not. "ok" means only: the machine's part is clean, the part under "By eye" is still yours. "look" is all yours, and a line "look:" under a number names a place to look at. The same fault on forty words is one line with a count; every single one is in `findings.txt`.
"A view" is what stands on the screen at once, not the whole page.

| # | Question | The command decides | By eye |
|---|---|---|---|
| 1 | One hero, one deed; with the text covered a stranger still says what it is for | two filled buttons; the main deed below the first screen of a phone | the hero, the covered text |
| 2 | Every colour, size, corner and time from the tokens; every word from the word file | colours, small sizes and corners that are not ours; gradients, shadows | words, times |
| 3 | Built with our skill; reviewed by somebody who did not make it | nothing | who, when |
| 4 | Empty, loading, error, stopped are drawn, each with a sentence and a way on | only the state you open: run it once for each | each state |
| 5 | The main task works by keyboard, focus visible, every control named | focus that cannot be seen, controls without a name (the first 40 stops) | the task itself, without the mouse |
| 6 | Contrast 4.5 to 1 (large text and signs 3 to 1), light and dark; nothing by colour alone | contrast of text; dark that does nothing | signs; text on pictures; colour alone |
| 7 | With reduced motion nothing moves by itself and nothing is lost | endless loops, also with reduced motion on | what is drawn on a canvas; whether something is lost |
| 8 | At 390, 768, 1024 and 1440 nothing is cut, covered or scrolled sideways; targets 44 | all but "covered" | what lies under a fixed bar |
| 9 | No engineering word, path, code or file name in what is seen first; no text under 13 px | small text; common engineering words, paths, codes | the rest of the words |
| 10 | Every picture is a real result of ours, its known fault beside it. (A prototype: drawn stand-ins, and it says so.) | pictures that did not load | whether they are real, and like the photo |
| 11 | At least as calm as ZaubarDisk's map; every value two clicks away | nothing | side by side |
| 12 | Two fresh readers, ours beside the best rival, unlabelled: both find ours at least as good | nothing | their words |

**A report or an artifact that is only read** has no deed and no run. Then 1 asks: does the first screen hold the finding, its number and the picture that proves it? 4 asks only
for loading and no net; 12 needs no rival, but the two readers must say the finding in one sentence after one minute. Everything else stays. Longer than about
six screens: the finding and what is still wrong stand first, the rest one press away. One report of ours had 36 screens, with "what is still wrong" on the 31st.

A small change to a page that has a yes: the numbers it touches again, and 8 always.

**Did you look at the page you think?** Three traps we fell into:
- Signed out, a page behind a sign-in leads elsewhere, and a clean list is the sign-in's. The command says "another page"; then measure a copy with played data, and say that the signed-in page was not seen.
- A copy is not the published page. Compare: is the commit the same, and does the page still stand when the site's own published CSS lies over it?
- Played data must be as large as the real one. Pictures of 3 MB where the page asks for 480 px gave "pictures missing", a fault that did not exist.

## Faults that pages of ours really had

Go through it with the pictures open. The first group is wrong on the page, the second is missing from it; the second is overlooked more often.

**There, and wrong**
- a green tick or "done" on something nobody checked; a fault that is not named ("not yet right")
- two filled things: the chosen place in the menu and the button
- facts in cards with shadows; a gradient or tinted ground behind the figure; the figure in a frame
- the large number and the figure at war for the first look: the number stays 96, the figure gets the height of the window
- the engine's sentence, a machine's name, "6/11", a code; an exact clock
- a loop that claims progress; a promise nobody tried ("keeps everything exactly")
- Delete beside or as strong as the harmless deed, without a question, without saying what it cost
- pale small text (under 4.5 to 1, under 13 px), targets under 44, a focus one cannot see
- a dash as punctuation, umlauts written as ae, the same word twice close together, a word that changes between button and result
- something moves when the server answers; a dialog as high as the window; pictures that lie over each other
- a state that its own text denies: "works, with faults" over a paragraph that says it never ran. Read each state against its text, each number against the other places where it stands
- a flattering number in the first sentence, with what it leaves out in small print further down
- a menu that is cut and does not show it; words in another language inside a picture; "readers" or "judges" who were an AI and are not called so
- a place where the page contradicts itself: "next in line" and "third", another price after the press

**Missing**
- the photo beside the result
- spent so far, the most it can be, minutes and price **at** the button that costs them
- "You can close this page" and "Tell me when it is ready"
- the other runs, and whose they are
- what is kept after a stop; the way on; the way back; where the old version is
- the page in dark, in German, on a phone (main deed in the first screen), without net, empty
- words that say the state to somebody who cannot see colour or picture

## The answer

`May the owner see it? No.` Then at most 20 lines of faults, worst first: **what**, where, the cure with its value ("Hair: empty ring, 'not checked yet'"). Worst = it
deceives, then it costs money or work, then it blocks, then it reads badly, then it looks wrong. Below, outside the 20: what must stay, and what was not checked.
