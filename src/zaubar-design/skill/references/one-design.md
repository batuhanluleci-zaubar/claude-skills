# One design, three places: site, Mac app, Blender

A tool of ours that has a page has one design. The page is where it is drawn; the other two take it over. The person who learned it in one place must find the same thing in the
others with closed eyes, and whatever can be done on the local page can be done on the published one: same functions, same figures, same runs, same progress.

| | Site | Mac app | Blender panel |
|---|---|---|---|
| Is | the page itself, the only place where it is drawn | a window that shows **that same page**, nothing drawn a second time | our order, names, signs and states inside Blender's own look |
| May differ in | nothing | what the system gives: window, menu, Dock, notifications, choosing a file | colours, type, pictures: Blender's theme. 220 to 360 pt wide |
| Must not | have a second, local version with other words | copy a view "natively", have an own button that the page does not have | show our CSS as a screenshot, use a new word, number its steps |
| Way to the others | "Open in the app", a finished figure for Blender | a link opens the same address on the page | a button back to this figure on the page |

## The same in all three

1. **Names.** One thing, one word: figure, photo, version, fault, computer. A button keeps its verb. Words come from the one word file, in all languages at once.
   (One exception, chosen: the page's part "Face" is Head and Skin in Blender, because there they are made one after the other.)
2. **Order.** Places: Make, In progress, Figures, Download, Computers. Parts of a figure: Photo, Face, Hair, Clothes, Movement. (Blender: Photo, Head, Skin, Hair, Clothes, Unreal.)
3. **States and their words.** Page and app are the same page, so only Blender has its own signs:

| State | Page and app | Blender | Words |
|---|---|---|---|
| like the photo, by a check that ran | ring with a tick, `ok` | tick | Like the photo / Wie im Foto / Fotoğraftaki gibi |
| differs | triangle, `warn` | exclamation mark | the fault in at most six words: "Hair too thin at the back" |
| not checked | empty ring, `quiet` | eye | Not checked / Nicht geprüft / Bakılmadı |
| at work | the line fills, `blue` | three dots, bar on the button | At work / In Arbeit / Yapılıyor |
| stopped by you | word only | cross | You stopped it / Von dir angehalten / Sen durdurdun |
| broken | word and one way on, `warn` | bar and one way on | {Part} stopped / {Teil} blieb stehen / {Parça} durdu |
| not made | loose points | grey picture and dash | Not made yet / Fehlt noch / Henüz yok |

4. **One blue button**, by the same rule: something runs = none; a fault or something not made = the button that cures it; all good = the next open part, at the end "Send to Unreal".
5. **Price and minutes** above the button that costs them. **Never a tick** without a check that ran.
6. **Keys:** hold `C` for the photo, let go for the figure.

## Renaming a word

1. In `words.json`, all three languages at once; keep the key (addresses, tests and saved links hang on it). German and Turkish: read by somebody who speaks it as a first language, or marked as not read.
2. Look for every sentence that is built with it. A word that becomes plural breaks them: "Haare und Bart **blieb** stehen". Give that sentence its own line instead of bending it.
3. Site: run the build, measure at 390 in German. App: nothing to do, look once. Blender: the tab at 220 pt; if it does not fit, shorten the word **in all places**, never in one only.
4. Guides and tests that name the button. For Blender's panel: `docs/chargen/48-facelab-user-guide.md` with its `test_guide.py`.

## When you change something

- Where the source is (in `zaubar-tools`): `docs/plans/design-1226/tokens.json` and `words.json` (one line a word: English, Turkish, German; each place takes its own from it), Blender's
  extra words in `words.blender.json`, all still on the branches of the page and of the Blender panel. `python3 docs/plans/design-1226/build.py --site <site's folder>` writes the site's two files.
- Change the source, never one of the places. A value typed into one place by hand is the beginning of a second design.
- Name in the hand-over what the other two get from it: "app: by itself; Blender: new word on the Hair tab". "Nothing" is an answer, silence is not.
- A new view replaces the old one when it does **everything** the old one did. Write that table first: each function of the old view, "yes", "no" or "replaced by, because". No line drops out silently;
  a "no" stays visible until it is built. For a while the old view stays reachable, and old links still arrive.
- The new page changes nothing on pages of others: every rule stands under its own class.

Proof for all three: the page measured (`check.mjs`), the app photographed beside it at the same width, Blender's tabs photographed at 220 and 360 pt, in light and dark,
and somebody who knows the page finds "change the hair" in Blender without help.
