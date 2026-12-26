# Shyamchi Aai, Night One

The first of the 42 nights of *Shyamchi Aai* ("Shyam's Mother") by Sane Guruji (Pandurang Sadashiv Sane), as
numbered lines in eight languages, with the second at which each line starts in the sound.

**The Marathi is the book's own text. Every other language here is a translation made by AI and read again by AI. No
reader of the language has checked it, and there are mistakes in it. The voice is made by AI too.**

| File | What it is |
|---|---|
| `source/` | the pages as Marathi Wikibooks gave them, never edited; `pages.json` names each page's revision and date |
| `nights.json` | the titles of all 42 nights |
| `night-01.mr.tsv` | the Marathi, one sentence a line, numbered 1 to 354. **Frozen**: everything else points at these numbers |
| `names.mr.tsv` | the names in the night, looked over against the text |
| `names.json` | each name spelled in the eight scripts |
| `about.txt` | what Svaram knows of the book itself, its writer and this app, and all that it knows of them (`book/about.py`); nothing of what happens after Night One |
| `night-01.<language>.tsv` | the lines in that language, with the same numbers |
| `night-01.<language>.second-read.tsv` | the lines the second read put right: as they were, as they are |
| `night-01.<language>.part-<n>.times.json` | the second at which each line starts in that part's sound file |
| `night-01.part-2.cards.json` | the cards of part two: every one that stood, also those that were dropped in the reading. The first three that were not dropped are given |
| `night-01.part-2.pictures.json` | at which line each picture of part two comes |
| `sample.m4a` | lines 268 to 274, in English and then in Kannada, to be heard |
| `night-01.made.json` | which part has text and which has sound, in which language |

The night has two parts. Part one is lines 1 to 251; part two begins at line 252, "I am going to tell a memory about
that", and is a story by itself.

Part two has pictures, in `pictures/night-01/`, and one table for all languages says where they come. `by_ear` holds
sixteen rows of a line and a picture: each picture stands from its line until the next row's. `plates` holds the nine
that stand in the text for whoever reads by eye, each once, right after its line. `book/pictures.py` reads the table and
refuses one that is wrong, the server hands it to the page with the lines, and no model is told of it. Part one has no
table, and so no pictures.

The book speaks the caste words of its time aloud, some of them insults that it condemns. They are translated as the
book has them.

## How it is made

```bash
.venv/bin/python -m book.fetch                              # free: the pages from Wikibooks
.venv/bin/python -m book.cut                                # free: the numbered lines
.venv/bin/python -m book.find_names --find                  # the names a model sees, to look over
.venv/bin/python -m book.find_names --spell                 # names.mr.tsv, spelled in every script
.venv/bin/python -m book.text --lang en --part 2            # English first; every other language leans on it
.venv/bin/python -m book.text --lang kn --part 2
.venv/bin/python -m book.record --lang kn --part 2          # one recording a line, joined into one .m4a in data/
.venv/bin/python -m book.ear --lang kn --part 2             # hears every other line at the second it should start
```

The last six cost, and send nothing until you add `--yes`. One ledger in `data/` counts every rupee; a command stops
before the sum passes its `--limit`. The sound stays in `data/`, outside git.

## What the machine's ear found

Every odd-numbered line was listened to for four seconds from the second where it should start, by Sarvam's
`saaras:v4`. A start matches when 0.7 or more of the words heard are words said there.

| | Part one | Part two | Lines that did not match |
|---|---|---|---|
| English | 126 of 126 | 51 of 51 | |
| Kannada | 121 of 126 | 50 of 51 | 27, 43, 129, 153, 167; 301 |
| Telugu | 126 of 126 | 51 of 51 | |
| Marathi | | 50 of 51 | 331 |
| Tamil | | 49 of 51 | 293, 317 |
| Hindi, Bengali, Gujarati | | 51 of 51 each | |

In each of the nine the words heard are the right line's, heard or spelled a little differently. With English part two
cut one line late on purpose, 16 of 20 starts failed, so the check does see a wrong start. It says nothing about whether
a translation is right, and no person has listened from beginning to end.

## Licence

The text comes from [Marathi Wikibooks](https://mr.wikibooks.org/wiki/श्यामची_आई) under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The translations here are offered under the same
licence.
