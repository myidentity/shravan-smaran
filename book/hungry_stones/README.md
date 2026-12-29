# The Hungry Stones: its first two parts

*Kshudhita Pashan* ("The Hungry Stones") is a story by Rabindranath Tagore, written in Bengali in 1895. Its first two parts are here as numbered lines in Bengali,
English, Kannada and Hindi, with the second at which each line starts in the sound. The app calls the first "The white palace" and the second "The great hall".

**The Bengali is the story's own text. The English, the Kannada and the Hindi are translations made by AI and read again by AI. No reader of Bengali, of Kannada or of Hindi
has checked them, and there are mistakes in them. The voice is made by AI too.**

| File | What it is |
|---|---|
| `source/` | the pages as Bengali Wikisource gave them, never edited: the 24 pages of the printing, by their numbers, and `title.wikitext`, which puts them together; `pages.json` names each page's revision and date |
| `night-01.bn.tsv` | the Bengali of the first part, numbered 10001 to 10052. **Frozen**: everything else points at these numbers |
| `night-02.bn.tsv` | the Bengali of the second part, numbered 10053 to 10100. Frozen too |
| `names.bn.tsv` | the nine names in the first part, looked over against the text; the second has two of them and no new one |
| `names.json` | each name spelled in Bengali, English, Kannada and Hindi |
| `about.txt` | what Svaram knows of the book itself, its writer and this app, and all that it knows of them (`book/about.py`); nothing of what happens in the story after its first part, whichever parts are here |
| `night-01.en.tsv`, `night-01.kn.tsv`, `night-01.hi.tsv` | the lines in English, in Kannada and in Hindi, with the same numbers |
| `night-01.<language>.second-read.tsv` | the lines that were put right: as they were, as they are, and by whom where it was not Sarvam's model |
| `night-01.<language>.part-1.times.json` | the second at which each line starts in the part's sound file |
| `night-01.part-1.speaks.json` | who speaks each line, for the sound; a line that is not in it is the storyteller's |
| `voices.json` | which voice each of the two has, and why |
| `night-01.who.txt` | who says "I" in the lines, for the models |
| `night-01.people.txt` | who lives in the story, by the names of `names.json`, one on a line |
| `night-01.called.json` | what the app calls the part |
| `night-01.part-1.pictures.json`, `pictures/` | at which line each picture comes, and the twelve pictures |
| `night-01.part-1.cards.json` | the three cards of the part, their numbers from 10001 on; those of the second part go on after them |
| `night-01.made.json` | which part has text and which has sound, in which language |

The other files of the second part are called as those of the first, `night-02.` in place of `night-01.`; it has eleven pictures, and nobody lives in it under a name, so its `people.txt` is empty.
The files are called as those of the first book, so a part of a book is a "night" here too. **A line says its book by its number:** the first book keeps 1 to
9999, this one begins at 10001 (`book/books.py`).

## Which part of the story is here

The first part is sentences 2 to 44 of the story, 43 of its 195: from the journey home to the evening on the lowest step, where he turns round. The second is sentences 45 to 79, the 35 that follow: he hears
many feet come down the stair and women bathe in a river in which nobody is, a wind ends it, and on the next evening he comes home early to the great hall, where he laughs aloud in the dark.
**An AI chose where the second part ends:** about as long as the first, at the end of a whole evening. The story's first sentence is its title,
which is the book's name. The title and the sentences after the second part are in `source/`, as Wikisource gave them, and in no file of lines: no model is given them.

Two people say "I", one after the other, and neither has a name: up to line 10019 one of the two kinsmen in the train, from 10020 on the stranger who tells them
his story. All of the second part is his.

## How the pages became lines

The 24 pages are those of the printing in the collection *Galpa-Dashak* of 1895, and each was proofread twice at Wikisource. `book/printed.py` joins them to one text
again and cuts it; the whole rule stands at its top. In short: a sentence runs on from one page to the next. A word that the end of a page broke at a hyphen is
one word again, unless the story writes that word with a hyphen on another page too. A sentence ends at its danda (।).

**Tagore's sentences are long, so one of more than 160 letters is cut in two:** at the semicolon, dash or comma nearest its middle, and where it has none, before
"এবং" (and) or "তখন" (then). In one sentence the printing has lost a stop, and it is cut there; the stop is not put in. So 43 sentences are 52 lines, and the 35 of the second part 48. Five have no
place to cut them at and stay longer: 10023 with 182 letters, 10028 with 238, 10058 with 199, 10071 with 205 and 10083 with 189.

Nothing is put right in the Bengali. The printing also has no stop after "সে গান নাই" in line 10029, and no "না" (not) at the end of line 10032, where the old
clerk forbids him to spend the night: the translations say "never", as the sense wants it. In line 10068 it has run the river's name together with a word before it, and in 10071 it has one letter of it wrong:
the lines stand as they are printed, and the translations say Shusta.

## How it is made

```bash
.venv/bin/python -m book.fetch --book hungry_stones                      # free: the pages from Wikisource, in one request
.venv/bin/python -m book.cut --book hungry_stones                        # free: the numbered lines
.venv/bin/python -m book.find_names --book hungry_stones --find          # the names a model sees, to look over
.venv/bin/python -m book.find_names --book hungry_stones --spell         # the names of names.bn.tsv in each language that they lack
.venv/bin/python -m book.text --book hungry_stones --lang en --part 1    # English first; the others lean on it
.venv/bin/python -m book.text --book hungry_stones --lang kn --part 1    # and with --lang hi the Hindi
.venv/bin/python -m book.record --book hungry_stones --lang kn --part 1  # one recording a line, joined into one .m4a in data/
.venv/bin/python -m book.ear --book hungry_stones --lang kn --part 1     # hears every other line at the second it should start
```

With `--night 2` each does the same for the second part. The last six cost, and send nothing until you add `--yes`. `sarvam-105b` finds and spells the names and makes and reads the texts, `bulbul:v4-flash` speaks them,
`saaras:v4` listens. The sound is in `data/sound/hungry_stones/night-01/` and `night-02/`, outside git.

## Who speaks, and in which voice

Two people say "I" here, and each has a voice of his own, the same in every language: the lines up to 10019 are read by the storyteller of every book (`aparna_en_companion`), and from 10020 on the stranger tells his story himself, 33 lines
(`rustom_en_suspense`, a man's voice that Sarvam made for suspense). Nobody else is quoted word for word. Four men's voices were tried on three lines each. Code measured how high the two are (`book/pitch.py`); three semitones were asked for: 8.6 lie between them
in English and 8.5 in Kannada on those three lines, 9.2 and 7.4 on all lines of the part. The machine's ear then heard each of the 33 new lines from beginning to end: 33 say their words in English and 32 in Kannada; in 10047 it wrote as two words what the line
has as one. **No person had heard the two voices side by side before they were put in.** In the second part every line is the stranger's, in the same voice, and the machine's ear heard each from beginning to end: 48 of 48 say their words in English, 48 of 48 in Kannada.

**In Hindi the two were not tried on three lines beforehand:** they were measured on what was recorded. On all lines of the first part 9.9 semitones lie between them. Of the stranger's 33 lines there every second one
was heard from beginning to end: 17 of 17 say their words. No line of the second part was heard so in Hindi; the stranger lies 8.8 semitones from the storyteller there.

## What the machine's ear found

The first part lasts 7 minutes 3 seconds in English, 8 minutes 3 in Kannada and 7 minutes 18 in Hindi, the second 7 minutes 31, 7 minutes 49 and 7 minutes 22. What follows is, for English and Kannada, of the first recording, in one voice; the storyteller's lines are still the same, and code has found every line of the new files at its second.
Every odd-numbered line was listened to for four seconds from the second where it
should start. A start matches when 0.7 or more of the words heard are words said there: **26 of 26 matched in English, 26 of 26 in Kannada, 26 of 26 in Hindi.** Of the second part in Hindi only every fourth line was listened for: 12 of 12 matched. In English and in Kannada the even lines among
those put right by hand and the last line were heard too, and matched. With the English cut one line late on purpose, 0 of 20 did, so the check does see a wrong
start. It says nothing about whether a translation is right, and no person has listened.

## What was put right by hand

**Seven lines were still wrong after the paid passes and were put right by hand, by the AI that wrote this code and not by Sarvam's model. No reader of Bengali,
of Kannada or of Hindi has read them.**

| Line | Language | What had been wrong | What it says now |
|---|---|---|---|
| 10006 | English | two sentences run into one | "and" stands between them |
| 10011 | English | it began "Even, my theosophist kinsman" | my theosophist kinsman even came to believe |
| 10044 | English | he sat "with" a long easy chair | in one |
| 10002 | Kannada | a Muslim of a western country | of the north of India |
| 10010 | Kannada | a word that is none; that they had no right to science | that they knew nothing of it |
| 10013 | Kannada | a word that is none | rapt with devotion |
| 10045 | Kannada | the sand lay "crosswise", in the light of midday | on the other bank, in the late light |

In the second part it was eleven lines, three in English and eight in Kannada, each after one more paid pass, by the same AI and under the same reserve:

| Line | Language | What had been wrong | What it says now |
|---|---|---|---|
| 10060 | English | what was invisible then "is" so now | as they were invisible to me, so I too, it seemed, was invisible to them |
| 10086 | English | the hall "fills its vast emptiness" | it is filled with it, and resounds |
| 10092 | English | a sentence without a beginning | it was as if the scent entered my nostrils |
| 10065 | Kannada | a wrong form of "all their talk" | the right one |
| 10069 | Kannada | a form of "rose" that is none | the right one |
| 10083 | Kannada | the sound of his wheels startled him | it startles the lonely road |
| 10086 | Kannada | the Bengali word for the sound, in Kannada letters | the hall resounds |
| 10089 | Kannada | there was "no address" for who had fled where | nobody could tell |
| 10092 | Kannada | two Bengali words in Kannada letters | the scented paste for the hair that was left from days long gone, and "as if" |
| 10095 | Kannada | the crystal drops sounded like a "cradle" | they tinkle |
| 10099 | Kannada | a Bengali word at its head that is none in Kannada | without it |

**The Hindi needed more of it.** The second read, which puts the English and the Kannada right, made some right lines of the Hindi wrong. In the first part 31 of the 52 lines were put right by
the same AI, after the first text and one second read and without a further paid pass. Most changes are a word or a form; how each line was stands in `night-01.hi.second-read.tsv`:

| Line | Language | What had been wrong | What it says now |
|---|---|---|---|
| 10001 | Hindi | the gentleman was "babuji", as one calls a father; the kinsman without respect | a gentleman; with respect |
| 10002 | Hindi | a Muslim of the West | of the north of India |
| 10005 | Hindi | a wrong gender: the Russians "so far" | the right one |
| 10006 | Hindi | the "swadeshi" kings, a word of a later movement | the native kings |
| 10007 | Hindi | right, and nobody would follow it at first hearing | the same, in the order in which one says it |
| 10009 | Hindi | Persian "dohas", which are Hindi verses | Persian couplets |
| 10010 | Hindi | that they had no right to science; without respect for him | that they knew nothing of it; with respect |
| 10013 | Hindi | the kinsman without respect | with it |
| 10014 | Hindi | the stranger without respect; he had understood "stealthily" | with respect; in his own mind |
| 10018 | Hindi | a wrong form of "that extraordinary person" | the right one |
| 10019 | Hindi | "my sleep did not come", which is no Hindi | he did not sleep any more |
| 10022 | Hindi | "the place of Barich is lovely" | Barich is a lovely place |
| 10024 | Hindi | no dwelling "close to each other" | none anywhere near |
| 10028 | Hindi | a pond; a learned word for the hair let down; a wrong gender of the ghazals | the pool of the hall; the plain word; the right one |
| 10029 | Hindi | the fountain does not "play", as only Bengali says; white feet | it does not run; fair feet |
| 10030 | Hindi | "suffering from living alone and without woman", hard to follow | stricken by loneliness, with no woman beside him |
| 10032 | Hindi | **that he himself never passed the night there** | that he must never pass the night there |
| 10033 | Hindi | he evaded the matter with a smile | he laughed it off |
| 10034 | Hindi | the servants used to work until evening, as if it were told of the past | they will, and will not stay at night |
| 10035 | Hindi | "all right", with two stops | so be it, the solemn old word that Hindi has too |
| 10036 | Hindi | "such a bad ill fame" | the house had such a bad name |
| 10037 | Hindi | a wrong gender; one single arrival | the right one; in the first days |
| 10038 | Hindi | "as much as I could do" | as far as it could be |
| 10041 | Hindi | the stomach of somebody else | the house's own |
| 10043 | Hindi | a dim market | a slack one |
| 10044 | Hindi | he sat beneath the steps | on the lowest step |
| 10045 | Hindi | the sand in the light of midday, on "the other side" | in the late light, on the other bank |
| 10046 | Hindi | the pebbles beneath the steps | at the foot of the steps, on this bank |
| 10048 | Hindi | a sentence that does not hold together | the scent rose, and kept the still sky heavy |
| 10050 | Hindi | the place lies between hills | the hills stand between |
| 10051 | Hindi | three verbs in a row over which one stumbles | he thought of a ride, and was about to get up |

In the second part it was 24 of the 48 lines. **There the model never came to an end over seven lines, 10067 to 10073:** three times over its second read changed more than half of them, and they were made anew; it was stopped in the fourth go, and what stands there is
its last first text, read against the Bengali by the same AI and put right by it in four of the seven. How each line was stands in `night-02.hi.second-read.tsv`:

| Line | Language | What had been wrong | What it says now |
|---|---|---|---|
| 10053 | Hindi | he "agreed with" the trick of the senses | he took it for one, and had hardly sat down again |
| 10055 | Hindi | three learned words for "clearly", one upon the other | as clearly as if he saw it |
| 10056 | Hindi | "a group women", which is no Hindi | a group of merry women |
| 10060 | Hindi | they were invisible "beside" him | to him, and he to them |
| 10061 | Hindi | the bangles without their tinkling, and arms that are spread out | tinkling bangles, arms that move |
| 10062 | Hindi | "fists of drops like a fist of pearls" | drops like handfuls of pearls |
| 10066 | Hindi | a curtain that is old by two hundred and fifty years | a curtain of two hundred and fifty years |
| 10067 | Hindi | he looked behind the curtain | he only would like to |
| 10068 | Hindi | a full stop in the middle of the sentence; the wind made the water "winding" | a comma; the water curls while one looks |
| 10071 | Hindi | they laughed so loudly that there was no sound; "took a dip" | loud laughter without a sound; they leaped in |
| 10073 | Hindi | two stops, one behind the other | one |
| 10074 | Hindi | two Bengali words: "the destructive" without a noun, and "to fell the head" | the ruinous goddess, come to be the end of him |
| 10075 | Hindi | the diseases come and "press" | they come and take hold of one |
| 10076 | Hindi | a wrong gender; a feast cooked in ghee | the right one; a dinner |
| 10080 | Hindi | it does not say that something pulls | something began to pull him |
| 10085 | Hindi | a sentence that does not hold together | three rows of pillars hold up the roof |
| 10086 | Hindi | **"your" emptiness: the Bengali word for "its own" is the Hindi word for "your"** | its own |
| 10089 | Hindi | "everybody fled which way" | who fled which way |
| 10092 | Hindi | "the head cream of the lost remains" | the last scent of the paste for the hair and of attar, left from days long gone |
| 10094 | Hindi | a full stop in the middle of the sentence | a comma |
| 10095 | Hindi | three Bengali words in Hindi letters | the gong strikes the hour, shehnai from the gatehouse, the drops of the chandelier tinkle |
| 10096 | Hindi | the "dead people's" world, and a wrong form of "around me" | the world of the dead; the right one |
| 10097 | Hindi | an "untouched, unavailable matter" | a thing that can be neither touched nor reached |
| 10098 | Hindi | "so-and-so" four times in a row | twice |

A test finds one more in either part. Whoever makes a text anew (`book.text --anew`) loses them. **Bengali has no capitals, and in two English lines of the second part, 10094 and 10098, the model had written a small letter where
a sentence begins, or "i" for "I": there code set the letter and changed no word** (`with_its_capitals` in `book/text.py`).

Eleven spellings of names were chosen by hand too: Barich and Swachchhatoya in English, Kolkata, Mahmud and the Nizam in Kannada, and Kolkata, Junagadh, Hyderabad, Barich, Mahmud and Karim Khan in Hindi. And so were the meanings of
some old or rare words, which the model is told for the English (`book/prompts_stones.py`), and the words that Hindi and Kannada write the same in every line. In Hindi they are the palace, the duty, cotton, the hall, the hat, the cart, the crickets and the river where the printing has its name wrong. In Kannada they are nine, two for the first part, the
palace and the duty on cotton, and seven for the second: the hall, the hat, the cart, the crickets, the veranda, the crane, and the river where the printing has its name wrong (`FIXED_WORDS` in `book/names.py`).

There will be other mistakes that nobody has seen. The AI doubts these lines and left them as they are: in Kannada 10009 (the stranger is spoken of without
respect here), 10024 and 10046 (the word for the steps to the river also means hills), 10029 (the feet strike the stone, where their tread is meant) and 10041
(the stomach is left out); in English 10002 (it does not say who took him for that), 10010 ("no claim to science", for "no knowledge of it") and 10048 ("the nearer
hill", for "the hills near by"). In the second part, in English: 10055 (it halts), 10061 and 10062 (stiff), 10064, 10078 ("behind a horse" says what a carriage is), 10083 (the road is "tree-shadow-dense"), 10088 (the hall is a room here), 10089 ("paths", for passages) and
10095 (it explains the nahabat, which the Bengali only names); in Kannada: 10056, 10061, 10067 (he looks behind the curtain, where he only would like to), 10068 (the close air is damp, and its last words hang loose), 10074 (the goddess is a ruinous woman),
10078, 10080 (it does not say that something pulls) and 10098. In Hindi, in the first part: 10009 (the stranger is spoken of without respect, as in the Bengali of this line), 10020 (it ends with a stop where the Bengali
goes on), 10026 (a learned word for pleasure and luxury) and 10028 (long); in the second: 10058 (long), 10070 and 10081 (stiff) and 10083 (the palace is surrounded by hills, where it lies at their edge).

## The three cards of the first part

`python -m worker.smaran.night --book hungry_stones` makes them, as those of the first book: a model writes six in English from the lines, each is proved against them, put into Kannada and read back. Only 14 of the 52
lines are short enough to stand on a card in every language, so the writer is told which. Four makings gave one card, a thin one; the fourth broke off when Sarvam refused more requests. Three cards of the fourth had been proved and fell by nothing but
their title; they went on from its record with a title asked for anew (`--titles RECORD`), through every check again: these are the three, on lines 10033, 10034 and 10052. No word of them was changed by hand. The AI that
wrote this code read them against the Bengali, and no person has. The second had a title at first that said the half which is not the point, "They work until evening time"; it was asked for another one, and has it since the next morning.

In Hindi they were added afterwards (`--into hi`, which changes nothing else of a card): of the twelve texts two titles had no room, and these and two questions were put right by hand by that AI: the clerk is "मुंशी" in the lines, and one was stiff. No reader of Hindi has read them.

## The three cards of the second part

They were made in the same way with `--night 2`, their numbers going on after those of the first: 10005, 10008 and 10009, on lines 10060, 10077 and 10080. Sixteen of the 48 lines are short enough to stand on a card. Three makings gave
six cards that stood by every check, of 48; two other cards were asked for other titles, and none held. Three of the six were dropped in the reading, because they say one feeling twice or stop short of what the line tells. No word was changed by hand. The machine that puts the Kannada
back into English doubted the title of 10009 and the question and the title of 10008; the AI that wrote this code read them, found the same said, a little stiffly, and kept them. No person has read them.

In Hindi (`--night 2 --into hi`) two of the eleven texts did not come, the titles of 10008 and 10009, and seven more were put right by hand by that AI: it is women who bathe there, the matter is "हास्यास्पद" the next morning, laughable and not enjoyable,
he wears a hat as the lines have it, and some were stiff. No reader of Hindi has read them.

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
