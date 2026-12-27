# The Hungry Stones: its first part

*Kshudhita Pashan* ("The Hungry Stones") is a story by Rabindranath Tagore, written in Bengali in 1895. Its first part is here as numbered lines in Bengali,
English and Kannada, with the second at which each line starts in the sound. The app calls the part "The white palace".

**The Bengali is the story's own text. The English and the Kannada are translations made by AI and read again by AI. No reader of Bengali or of Kannada has
checked them, and there are mistakes in them. The voice is made by AI too.**

| File | What it is |
|---|---|
| `source/` | the pages as Bengali Wikisource gave them, never edited: the 24 pages of the printing, by their numbers, and `title.wikitext`, which puts them together; `pages.json` names each page's revision and date |
| `night-01.bn.tsv` | the Bengali of the part, numbered 10001 to 10052. **Frozen**: everything else points at these numbers |
| `names.bn.tsv` | the nine names in the part, looked over against the text |
| `names.json` | each name spelled in Bengali, English and Kannada |
| `about.txt` | what Svaram knows of the book itself, its writer and this app, and all that it knows of them (`book/about.py`); nothing of what happens in the story after its first part |
| `night-01.en.tsv`, `night-01.kn.tsv` | the lines in English and in Kannada, with the same numbers |
| `night-01.<language>.second-read.tsv` | the lines that were put right: as they were, as they are, and by whom where it was not Sarvam's model |
| `night-01.<language>.part-1.times.json` | the second at which each line starts in the part's sound file |
| `night-01.part-1.speaks.json` | who speaks each line, for the sound; a line that is not in it is the storyteller's |
| `voices.json` | which voice each of the two has, and why |
| `night-01.who.txt` | who says "I" in the lines, for the models |
| `night-01.people.txt` | who lives in the story, by the names of `names.json`, one on a line |
| `night-01.called.json` | what the app calls the part |
| `night-01.part-1.pictures.json`, `pictures/` | at which line each picture comes, and the twelve pictures |
| `night-01.part-1.cards.json` | the three cards of the part, their numbers from 10001 on |
| `night-01.made.json` | which part has text and which has sound, in which language |

The files are called as those of the first book, so a part of a book is a "night" here too. **A line says its book by its number:** the first book keeps 1 to
9999, this one begins at 10001 (`book/books.py`).

## Which part of the story is here

Sentences 2 to 44 of the story, 43 of its 195: from the journey home to the evening on the lowest step, where he turns round. Its first sentence is its title,
which is the book's name. The title and the sentences after the part are in `source/`, as Wikisource gave them, and in no file of lines: no model is given them.

Two people say "I", one after the other, and neither has a name: up to line 10019 one of the two kinsmen in the train, from 10020 on the stranger who tells them
his story.

## How the pages became lines

The 24 pages are those of the printing in the collection *Galpa-Dashak* of 1895, and each was proofread twice at Wikisource. `book/printed.py` joins them to one text
again and cuts it; the whole rule stands at its top. In short: a sentence runs on from one page to the next. A word that the end of a page broke at a hyphen is
one word again, unless the story writes that word with a hyphen on another page too. A sentence ends at its danda (।).

**Tagore's sentences are long, so one of more than 160 letters is cut in two:** at the semicolon, dash or comma nearest its middle, and where it has none, before
"এবং" (and) or "তখন" (then). In one sentence the printing has lost a stop, and it is cut there; the stop is not put in. So 43 sentences are 52 lines. Two have no
place to cut them at and stay longer: 10023 with 182 letters and 10028 with 238.

Nothing is put right in the Bengali. The printing also has no stop after "সে গান নাই" in line 10029, and no "না" (not) at the end of line 10032, where the old
clerk forbids him to spend the night: the translations say "never", as the sense wants it.

## How it is made

```bash
.venv/bin/python -m book.fetch --book hungry_stones                      # free: the pages from Wikisource, in one request
.venv/bin/python -m book.cut --book hungry_stones                        # free: the numbered lines
.venv/bin/python -m book.find_names --book hungry_stones --find          # the names a model sees, to look over
.venv/bin/python -m book.find_names --book hungry_stones --spell         # the names of names.bn.tsv in English and Kannada
.venv/bin/python -m book.text --book hungry_stones --lang en --part 1    # English first; the Kannada leans on it
.venv/bin/python -m book.text --book hungry_stones --lang kn --part 1
.venv/bin/python -m book.record --book hungry_stones --lang kn --part 1  # one recording a line, joined into one .m4a in data/
.venv/bin/python -m book.ear --book hungry_stones --lang kn --part 1     # hears every other line at the second it should start
```

The last six cost, and send nothing until you add `--yes`. `sarvam-105b` finds and spells the names and makes and reads the texts, `bulbul:v4-flash` speaks them,
`saaras:v4` listens. The sound is in `data/sound/hungry_stones/night-01/`, outside git.

## Who speaks, and in which voice

Two people say "I" here, and each has a voice of his own, the same in both languages: the lines up to 10019 are read by the storyteller of every book (`aparna_en_companion`), and from 10020 on the stranger tells his story himself, 33 lines
(`rustom_en_suspense`, a man's voice that Sarvam made for suspense). Nobody else is quoted word for word. Four men's voices were tried on three lines each. Code measured how high the two are (`book/pitch.py`); three semitones were asked for: 8.6 lie between them
in English and 8.5 in Kannada on those three lines, 9.2 and 7.4 on all lines of the part. The machine's ear then heard each of the 33 new lines from beginning to end: 33 say their words in English and 32 in Kannada; in 10047 it wrote as two words what the line
has as one. **No person had heard the two voices side by side before they were put in.**

## What the machine's ear found

The part lasts 7 minutes 3 seconds in English and 8 minutes 3 in Kannada. What follows is of the first recording, in one voice; the storyteller's lines are still the same, and code has found every line of the new files at its second.
Every odd-numbered line was listened to for four seconds from the second where it
should start. A start matches when 0.7 or more of the words heard are words said there: **26 of 26 matched in English, 26 of 26 in Kannada.** The even lines among
those put right by hand and the last line were heard too, and matched. With the English cut one line late on purpose, 0 of 20 did, so the check does see a wrong
start. It says nothing about whether a translation is right, and no person has listened.

## What was put right by hand

**Seven lines were still wrong after the paid passes and were put right by hand, by the AI that wrote this code and not by Sarvam's model. No reader of Bengali
or of Kannada has read them.**

| Line | Language | What had been wrong | What it says now |
|---|---|---|---|
| 10006 | English | two sentences run into one | "and" stands between them |
| 10011 | English | it began "Even, my theosophist kinsman" | my theosophist kinsman even came to believe |
| 10044 | English | he sat "with" a long easy chair | in one |
| 10002 | Kannada | a Muslim of a western country | of the north of India |
| 10010 | Kannada | a word that is none; that they had no right to science | that they knew nothing of it |
| 10013 | Kannada | a word that is none | rapt with devotion |
| 10045 | Kannada | the sand lay "crosswise", in the light of midday | on the other bank, in the late light |

A test finds an eighth. Whoever makes this text anew (`book.text --anew`) loses them.

Five spellings of names were chosen by hand too: Barich and Swachchhatoya in English, Kolkata, Mahmud and the Nizam in Kannada. And so were the meanings of
some old or rare words, which the model is told for the English (`book/prompts_stones.py`), and two words that Kannada writes the same in every line, for the
palace and for the duty on cotton (`FIXED_WORDS` in `book/names.py`).

There will be other mistakes that nobody has seen. The AI doubts these lines and left them as they are: in Kannada 10009 (the stranger is spoken of without
respect here), 10024 and 10046 (the word for the steps to the river also means hills), 10029 (the feet strike the stone, where their tread is meant) and 10041
(the stomach is left out); in English 10002 (it does not say who took him for that), 10010 ("no claim to science", for "no knowledge of it") and 10048 ("the nearer
hill", for "the hills near by").

## The three cards

`python -m worker.smaran.night --book hungry_stones` makes them, as those of the first book: a model writes six in English from the lines, each is proved against them, put into Kannada and read back. Only 14 of the 52
lines are short enough to stand on a card in every language, so the writer is told which. Four makings gave one card, a thin one; the fourth broke off when Sarvam refused more requests. Three cards of the fourth had been proved and fell by nothing but
their title; they went on from its record with a title asked for anew (`--titles RECORD`), through every check again: these are the three, on lines 10033, 10034 and 10052. No word of them was changed by hand. The AI that
wrote this code read them against the Bengali, and no person has. The second had a title at first that said the half which is not the point, "They work until evening time"; it was asked for another one, and has it since the next morning.

## The sheet of facts

Each sentence of `about.txt` rests on a page that was opened on 26 December 2026, none on what a model remembers: the writer's dates and the prize on
nobelprize.org (the facts and the summary of the prize of 1913); his work, the anthems and the short story on English Wikipedia, "Rabindranath Tagore"
(revision 1392972625); the magazine Sadhana on English Wikisource's note to the translation in *The Modern Review* (revision 13261762) and on Bengali
Wikipedia's page of the story (revision 9187184); *Galpa-Dashak* on its own title page and contents at Bengali Wikisource; the palace at Shahibaug on
English Wikipedia, "The Hungry Stones" (revision 1380042283), and in the writer's own memoir at Bengali Wikisource (*Jibansmriti*, pages 164 and 165 of
the scan); the translation on English Wikisource (revision 16165314); the films on English Wikipedia, "Kshudhita Pashan" (revision 1376776740) and
"Lekin..." (revision 1392010741). **Nobody has looked at the magazine's issue of 1895 itself.** "A story that he made up" is this repo's own sentence for
what the pages call a short story. One page says that he wrote the story in that palace in 1878; the others date it to 1895, and the sheet says only that
he stayed there. The sheet does not say what kind of story it is: the pages' word for that would tell what the first part has not told.

## Licence

The text comes from [Bengali Wikisource](https://bn.wikisource.org/wiki/গল্প-দশক/ক্ষুধিত_পাষাণ), under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). By the histories of its pages it is the work of the volunteers Atudu, Shahriar Kabir Pavel,
Mohaguru and Bodhisattwa there, and of two bots. The translations here are offered under the same licence.
