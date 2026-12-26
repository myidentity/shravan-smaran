# Shyamchi Aai: Night One, and a part of Night Two

The first of the 42 nights of *Shyamchi Aai* ("Shyam's Mother") by Sane Guruji (Pandurang Sadashiv Sane), as
numbered lines in eight languages, and a part of the second in Marathi, English and Kannada, with the second at which
each line starts in the sound.

**The Marathi is the book's own text. Every other language here is a translation made by AI and read again by AI. No
reader of the language has checked it, and there are mistakes in it. The voice is made by AI too.**

| File | What it is |
|---|---|
| `source/` | the pages as Marathi Wikibooks gave them, never edited; `pages.json` names each page's revision and date |
| `nights.json` | the titles of all 42 nights |
| `night-01.mr.tsv` | the Marathi of Night One, one sentence a line, numbered 1 to 354. **Frozen**: everything else points at these numbers |
| `night-02.mr.tsv` | the Marathi of the part of Night Two, numbered 355 to 463: one row of numbers for the whole book. Frozen too |
| `names.mr.tsv` | the names in both nights, looked over against the text |
| `names.json` | each name spelled in the eight scripts, one spelling for all nights |
| `about.txt` | what Svaram knows of the book itself, its writer and this app, and all that it knows of them (`book/about.py`); nothing of what happens after Night One |
| `night-01.<language>.tsv` | the lines in that language, with the same numbers |
| `night-01.<language>.second-read.tsv` | the lines the second read put right: as they were, as they are |
| `night-01.<language>.part-<n>.times.json` | the second at which each line starts in that part's sound file |
| `night-01.part-2.cards.json` | the cards of part two: every one that stood, also those that were dropped in the reading. The first three that were not dropped are given |
| `night-01.part-2.pictures.json` | at which line each picture of part two comes |
| `night-02.called.json` | what the app calls the part of Night Two |
| `night-01.who.txt`, `night-02.who.txt` | who is who in the lines of the night, for the models |
| `night-01.people.txt`, `night-02.people.txt` | who lives in the story, by the names of `names.json` |
| `sample.m4a` | lines 268 to 274, in English and then in Kannada, to be heard |
| `night-01.made.json`, `night-02.made.json` | which part of the night has text and which has sound, in which language |

The other files of Night Two are called as those of Night One, `night-02.` in place of `night-01.`, and its part is `part-1`.

Night One has two parts. Part one is lines 1 to 251; part two begins at line 252, "I am going to tell a memory about
that", and is a story by itself.

**Of Night Two only a part is here:** sentences 112 to 220 of its page, from Ram's question about the wedding to the
page's end. It is one part, number 1, lines 355 to 463. The 111 sentences before it, the page's title among them, are in
`source/night-02.wikitext` as Wikibooks gave them, and in no file of lines: no model is given them. Which sentences are
taken stands in one place, `TAKEN` in `book/cut.py`; the parts of each night stand in `NIGHTS` in `book/night.py`.

Part two of Night One has pictures, in `pictures/night-01/`, and one table for all languages says where they come. `by_ear` holds
sixteen rows of a line and a picture: each picture stands from its line until the next row's. `plates` holds the nine
that stand in the text for whoever reads by eye, each once, right after its line. `book/pictures.py` reads the table and
refuses one that is wrong, the server hands it to the page with the lines, and no model is told of it. Part one has no
table, and so no pictures.

The book speaks the caste words of its time aloud, some of them insults that it condemns. They are translated as the
book has them.

## How it is made

These are the commands for Night One. With `--night 2` each does the same for Night Two, whose only part is `--part 1`.

```bash
.venv/bin/python -m book.fetch                              # free: the pages from Wikibooks
.venv/bin/python -m book.cut                                # free: the numbered lines
.venv/bin/python -m book.find_names --find                  # the names a model sees, to look over
.venv/bin/python -m book.find_names --spell                 # the names of names.mr.tsv that names.json lacks, in every script
.venv/bin/python -m book.text --lang en --part 2            # English first; every other language leans on it
.venv/bin/python -m book.text --lang kn --part 2
.venv/bin/python -m book.record --lang kn --part 2          # one recording a line, joined into one .m4a in data/
.venv/bin/python -m book.ear --lang kn --part 2             # hears every other line at the second it should start
```

The last six cost, and send nothing until you add `--yes`. One ledger in `data/` counts every rupee; a command stops
before the sum passes its `--limit`. The sound stays in `data/`, outside git.

A line that says something else than the Marathi goes back to the model: `--doubt 300` has it read once more, `--anew 300`
has it made from the start. No line is written by hand.

**What was chosen by hand.** One spelling: the model wrote the port of Night Two as Harne, and it was changed to Harnai, as
it is called in English. The meanings of some old or rare words, which the model is told for the English
(`WORDS_FOR_ENGLISH` in `book/prompts.py`). And five words that Kannada writes the same in every line of Night Two
(`FIXED_WORDS` in `book/names.py`), because the model had four words for one aunt. The AI that wrote this code
chose them from its own reading of the Marathi; no reader of Marathi or of Kannada did.

## What the machine's ear found

Every odd-numbered line, of Night One and of the part of Night Two, was listened to for four seconds from the second where it should start, by Sarvam's
`saaras:v4`. A start matches when 0.7 or more of the words heard are words said there.

| | Night One, part one | Night One, part two | Night Two | Lines that did not match |
|---|---|---|---|---|
| English | 126 of 126 | 51 of 51 | 54 of 55 | 377 |
| Kannada | 121 of 126 | 50 of 51 | 54 of 55 | 27, 43, 129, 153, 167; 301; 419 |
| Telugu | 126 of 126 | 51 of 51 | | |
| Marathi | | 50 of 51 | | 331 |
| Tamil | | 49 of 51 | | 293, 317 |
| Hindi, Bengali, Gujarati | | 51 of 51 each | | |

In each of the eleven the words heard are the right line's, heard or spelled a little differently. With English part two
of Night One cut one line late on purpose, 16 of 20 starts failed, so the check does see a wrong start. For Night Two nothing
was cut again: what was heard at each start was held against the line before it, and 49 of 54 failed in English, 50 of 54
in Kannada. The check says nothing about whether a translation is right, and no person has listened from beginning to end.

## What is known to be wrong in Night Two

The part lasts 8 minutes 57 seconds in English and 10 minutes 11 in Kannada. Six lines of the Kannada are wrong, were not
put right, and are read aloud so:

| Line | What is wrong |
|---|---|
| 379 | the palms do something to their heads "like their heads", where they sway them again and again |
| 400 | a word that is none, where the sea brings ornaments |
| 406 | a word that is none, where somebody's luggage is left behind |
| 415 | the aunt is counted as a thing is, not as a person |
| 452 | the mother gives her child "near the cart", where she gives it to the servant |
| 460 | the mother calls Shyam "love", not as a mother calls her child |

There will be others that nobody has seen: no reader of Kannada has read it.

## Licence

The text comes from [Marathi Wikibooks](https://mr.wikibooks.org/wiki/श्यामची_आई) under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The translations here are offered under the same
licence.
