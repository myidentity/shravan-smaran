# Koti Chennaya: its first two parts, from a scan

*Koti Chennaya* is an old story of the Tulu country, on the west coast of India, told in Kannada prose by Panje Mangesh Rao and printed in 1924. Pages 1 to 5 of that printing are here as 88 numbered
lines in the book's own Kannada, in English and in Hindi, with the second at which each line starts in the sound. The app calls the part "Deyi’s medicine", after the printer's own running head on page 3.
Pages 6 to 9 are 64 lines more, "The ball game": [Milestone Two](#milestone-two-pages-6-to-9) has a section of its own below, and what stands before it is about the first part where it does not say otherwise.

**The Kannada is the book's own. It was read from a scan of the printing by Sarvam's Document AI, and put right in the 26 places named below. The English and the Hindi are translations made by AI and read again
by AI. The voices are made by AI. No reader of Kannada has checked the Kannada or the English, no reader of Hindi has read a line of the Hindi, nobody has heard the recording from beginning to end, and there will be
mistakes in all three.**

The story and its two brothers are honoured in the Tulu country to this day. What the app says of them is meant with that respect.

| File | What it is |
|---|---|
| `source/page_001.json` to `page_009.json` | what Sarvam read on each page, never edited: its blocks with their place on the page, what kind each is taken for, and how sure Sarvam was; `pages.json` says of which file, by its SHA-256 |
| `source/typed/` | the same nine pages as people typed them on Kannada Wikisource, to hold the reading against; `pages.json` names each page's revision and date |
| `night-01.scan.json` | the table from which the lines are cut: which blocks are the text, where a word goes on over the end of a line, what was put right and why, and which printed lines stand in no picture |
| `night-01.kn.tsv` | the Kannada of the part, numbered 20001 to 20088. **Frozen**: everything else points at these numbers, and no command writes it otherwise |
| `names.kn.tsv`, `names.json` | the 31 names in both parts, looked over against the text, and each in Kannada, English and Hindi; the last three came with the second |
| `night-01.en.tsv`, `night-01.hi.tsv` | the lines in English and in Hindi, with the same numbers |
| `night-01.en.second-read.tsv`, `night-01.hi.second-read.tsv` | the lines of each that were put right: as they were, as they are, and by whom where it was not Sarvam's model |
| `night-01.<language>.part-1.times.json` | the second at which each line starts in the part's sound file |
| `night-01.part-1.speaks.json`, `voices.json` | who speaks each line, for the sound; which voice each has, and why |
| `night-01.part-1.pictures.json`, `pictures/` | at which line each picture comes, and the 22 pictures: pieces of the scan |
| `night-01.part-1.cards.json` | the three cards of the part, and two that were dropped |
| `night-01.who.txt`, `night-01.people.txt`, `night-01.called.json`, `about.txt`, `night-01.made.json` | as in the other books: who is who for the models, who lives in the story, what the part is called, what Svaram knows of the book itself, what is made of it |
| `night-02.*`, `pictures/night-02/` | the same files of Milestone Two; `names.json`, `voices.json` and `about.txt` are the whole book's |

## Where it comes from, and why it is free

The scan is the item [dli.osmania.3186](https://archive.org/details/dli.osmania.3186) of the Internet Archive, 77 pages, from the Osmania University Digital Library. Twenty of them were read, file pages 10 to 29, which are the first twenty of the
printing; nine are here. The Internet Archive names no rights for the item; Wikimedia Commons marks
[the file made from it](https://commons.wikimedia.org/wiki/File:ಕೋಟಿ_ಚೆನ್ನಯ-ಪಂಜೆ_ಮಂಗೇಶರಾವ್.pdf) "Public domain". Its writer died in 1937 ([English Wikipedia](https://en.wikipedia.org/wiki/Panje_Mangesh_Rao), revision 1392114129), more than sixty years ago, so
the book is free in India. The printing's title page says "All Rights Reserved by the Publishers", which was true in 1924.

The app says it too: on the book's first screen one line names the printing, and a press on it opens a small sheet with the publisher, the two hosts of the scan, who read it, in how many places it was put right, and that no reader of Kannada has checked it. Its words stand in this book's row of
[shelf.json](../shelf.json) (`comes_from`); an AI wrote them in both languages, and no reader of Kannada has read them either.

## How a scan becomes lines

`book/scanned.py` holds the whole rule. In short: only the blocks that the table names are in the text, and none that Sarvam took for the head, the foot or the number of a page. A sentence is one line. The end of a printed line is a
space, but **the printing breaks a word at the end of a line and puts no hyphen, and no code can know where:** of the 103 line ends inside these paragraphs 16 stand in the middle of a word ("ಜನ / ರೆಲ್ಲಾ", "ಪೆರು / ಮಾಳು"). They were found by going
through all of them, and they stand in the table, each with its word. The 83 sentences are 88 lines: five of more than 160 letters are cut in two, as in the second book. No line is longer than 151 letters.

The table was written by the AI that wrote this code, with the scan beside it, and so was the choice of where the part begins and ends: with the first sentence of the story, and with the naming of the two children after whom the book is called.

### What was put right

| Line | As it was read | As it stands | Whose slip | Why |
|---|---|---|---|---|
| 20006 | ಎಣ್ಮರಲ್ಲಿ | ಎಣ್ಮೂರಲ್ಲಿ | Sarvam's | the printing has the long U |
| 20007 | ಸಮಾಪದ | ಸಮೀಪದ | Sarvam's | the printing writes ಮೀ in an old form, which looks like ಮಾ |
| 20007 | ಹೋಗುತ್ತಿದ್ದಾಗ | ಹೋಗುತಿದ್ದಾಗ | Sarvam's | the printing has the older spelling |
| 20032 | ಏಳ್ಳಲೆಗೆ | ಏಳ್ಮಲೆಗೆ | Sarvam's | an M stands under the letter: the Seven Hills |
| 20056 | 'ನನಗೆ | ನನಗೆ | Sarvam's | a speck on the page, no quotation mark |
| 20061 | ಬೇಕೋ? | ಬೇಕೊ? | Sarvam's | the printing has the short O |
| 20065 | ಹೋಗುತ್ತಿದ್ದ | ಹೋಗುತಿದ್ದ | Sarvam's | the printing has the older spelling |
| 20068 | ಇದಾ'ಳೆ | ಇದಾಳೆ | the printer's | a broken piece of type stands in the word |
| 20076 | ನುಲ್ಲಯ | ಮಲ್ಲಯ | the printer's | the page itself says Nullaya; the minister is Mallaya |

Nothing else was changed, and an old spelling is no slip. One word is doubted and stands as the page has it: "ದೇವರೆ" in line 20087, where the sentence after it has "ದೇವರ". The row of dots in line 20011 has twelve as it was read and sixteen on the page.
**One line looks like a slip and is none:** "ಬೊಮ್ಮಯ್ಯ ಬಲ್ಲಾಯನ ಬಲಿಯಾಯಿತು", 20016. That AI looked at it once more on the scan: the printing has these letters, clear and whole, and so have the reading and the typed page. He is no Ballala: a "ಬಲ್ಲಾಯ" is a diviner, and "ಬಲಿ" is the offering that he makes.

### Where the reading and the typed pages differ

Both were held against each other by code, letter for letter and sign for sign, and each place was looked at on the scan. In 28 places a word differs. In eight of them the typed page is right: those of the table above, but for the speck, which both have. **In the other twenty the reading is right:**

| Line | As it was read, and as it stands | As it is typed |
|---|---|---|
| 20008 | ಮುಳ್ಳೊಂದು | ಮುಳ್ಕೊಂದು |
| 20012 | ಬಿದ್ದವೊ ಇಲ್ಲವೊ | ಬಿದ್ದವೋ ಇಲ್ಲವೋ |
| 20015 | ಕೊಟ್ಟದ್ದಾಯಿತು | ಕೊಟ್ಟಿದ್ದಾಯಿತು |
| 20021 | ಸಾಯಿನ | ಸಾಯನ |
| 20021 | ಮಾಡುತಿದ್ದನು | ಮಾಡುತ್ತಿದ್ದನು |
| 20025 | ಒಳ್ಳೆದುದು | ಒಳ್ಳೆಯದು |
| 20026 | ಹೇಗೊ | ಹೇಗೆ |
| 20029 | ಬೈದಿತಿ | ಬೈದೆತಿ |
| 20029 | ಎಂಬೀ | ಎಂಬ |
| 20036 to 20038 | ಬಂದಳೊ, ಬರುತ್ತಾಳೊ, ಬರುವಳೊ | ಬಂದಳೋ, ಬರುತ್ತಾಳೆ, ಬರುವಳೋ |
| 20042 | ಉಳಿಸಿಕೊಡವ್ವಾ | ಉಳಿಸಿಕೊಡಪ್ಪಾ |
| 20053 | ಬುದ್ಧಿವಂತ | ಬುದ್ದಿವಂತ |
| 20056 | ಬಿನ್ನಯಿಸಿದಳು | ಬಿನ್ನಯಸಿದಳು |
| 20057 | ಹೋಗತಕ್ಕದ್ದೇ | ಹೋಗತಕ್ಕದ್ದೆ |
| 20073 | ಪಟ್ಟೆಯ | ಪಟ್ಟಿಯ |
| 20074 | ಕಂಬುಳದ | ಕಂಬಳದ |
| 20074 | ತೋರಿತು. | ತೋರಿತ್ತು |
| 20075 | ತೆವರಿಯ | ತವರಿಯ |
| 20077 | ಹೆಣ್ಣೊ | ಹೇಣ್ಣೊ |
| 20087 | ಬಾಳುವಂತೆ | ಬಾಳುವಂತ |

Everywhere else only a mark differs: the typed pages leave out marks of speech or have another kind, and have a comma where the printing has a full stop. In each of those the reading has what stands on the scan.

## How it is made

```bash
.venv/bin/python -m book.fetch --book koti_chennaya             # free: the five pages of the reading out of data/scans/, and the typed ones from Wikisource
.venv/bin/python -m book.cut --book koti_chennaya               # free: the numbered lines, by the table
.venv/bin/python -m book.find_names --book koti_chennaya --spell   # the names of names.kn.tsv in English and in Hindi, where they have no spelling yet
.venv/bin/python -m book.text --book koti_chennaya --lang en --part 1      # and then --lang hi, which is made from the Kannada and the English
.venv/bin/python -m book.marks --book koti_chennaya --lang en   # and --lang hi; free: the marks of speech where the Kannada has them
.venv/bin/python -m book.scan_pictures --book koti_chennaya     # free: the pictures out of the scan
.venv/bin/python -m book.record --book koti_chennaya --lang kn --part 1   # and --lang en, --lang hi
.venv/bin/python -m book.heard --book koti_chennaya --lang kn --part 1    # and --lang en, --lang hi
.venv/bin/python -m worker.smaran.night --book koti_chennaya    # the three cards, once; then --sounds
```

With `--night 2` each does the same for Milestone Two; what lies there of the first is not touched. `book.marks` comes after the last `book.text`, which knows no fourth column in the second read's file.

What costs sends nothing until you add `--yes`. The reading itself is made on [the keeper's page](../../README.md#the-keepers-page). The one that these lines were cut from was made on 27 December 2026, before that page was there, in one job for twenty pages (Sarvam's Document AI, `sarvam-vision`, "Parse"), and cost Rs 10. The scan and
the reading of all twenty pages lie in `data/scans/50d8abf351c0/`, outside git; a later reading lies beside the first and changes nothing here.

## The English

`sarvam-105b` made it from the Kannada and read it again, and once more for 22 lines. The AI that wrote this code then read every line against the Kannada. **Three were still wrong and were put right by hand, by that AI and not by Sarvam's model:**

| Line | What had been wrong | What it says now |
|---|---|---|
| 20071 | the sentence had no verb: "Baiditi, "When she was ..." | Baiditi said, "When she was seven years old ..." |
| 20073 | it broke off: "At that Ballala, ... for her,” saying, gave some ornaments" | At that Ballala said, ... gave her some ornaments and sent Deyi Baiditi on her way |
| 20081 | it said that she did stand there out of pride | If I stood here out of pride, I myself shall eat what I have done |

And in 21 lines code set the marks of speech where the Kannada line has them (`book/marks.py`), for a speech runs on over several lines here; no word was changed by it but the spelling of "labour". A test holds that nothing else differs from what the model left.
One English name was chosen by hand too: Deyi, for the model's "Dei". Clumsy, and left as they are: 20007 ("that Padumale Perumalu Ballala"), 20065 ("called back that Deyi"), 20075 (a "kendale" coconut tree is one that bears red coconuts), 20087 ("having blessed saying").

In lines 20076 to 20079 the minister shouts at Deyi, who is in labour, and names the community she is of. It is in the book, and the app reads it as the book has it, no harsher and no milder. No picture shows those printed lines, no card is made of them, and the shelf says nothing of them.

## Who speaks, and in which voice

Eight voices. Half of the lines, 45 of 88, hold somebody's words; 25 of these are cut inside the line, for the storyteller begins or ends them. Who speaks was decided by the AI that wrote this code, from the Kannada.

| Who | Lines | Voice at Sarvam |
|---|---|---|
| the storyteller | all others | `aparna_en_companion` |
| the Ballala, the chief | 19 | `varun_en_suspense` |
| Deyi | 12 | `suman_hi_companion` |
| three visitors | 3, 4 and 1 | `sarang_en_narration`, `girish_en_documentary`, `mahesh_hi_documentary` |
| the minister | 4 | `chetan_kn_conversation` |
| the lady of the chief's house | 2 | `chaitra_kn_conversation` |

Sarvam has four voices made for Kannada. Two of them were tried for the chief and for Deyi and fell: `chetan_kn_conversation` lies 2.8 semitones from the storyteller in Kannada, `suchitra_kn_narration` 2.6 in English, and three were asked for. Over all the lines that are wholly theirs the chief is
now 13.4 semitones below the storyteller in Kannada and 11.8 in English, and Deyi 4.4 and 5.9 above her. **No person had heard the voices side by side before they were put in.**

The part lasts 9 minutes 30 seconds in Kannada and 9 minutes 20 in English. The machine's ear (`saaras:v4`) heard each of the 45 lines from beginning to end: 42 say their words in Kannada and 43 in English. The five others are cries of one word ("ಎಲಾ!", "ಆಹಾ!", "ಇಕೊ!", "Here!", "Ugh!"), which it did not
write down or took for another word; code finds each of them in the sound, as loud and as high as its voice is elsewhere. That every line starts at its second was found by code, and not by the ear as in the other books.

## The pictures

Where another book has a watercolour there stands the printed page: the very paragraph from which the sentence was read, in full ink, and what stands around it paler (`book/scan_pictures.py`). They come at the first line of each paragraph, and one of the page that opens the story at the first; whoever reads by eye finds that one in the text.
Black and white of the scan became ink and paper; nothing else was changed, and seven printed lines are left out of every picture (above). Whoever reads in English sees the Kannada page too.

A press on such a picture opens it alone, as wide as it was made (780 dots), to be moved by the finger. It is the same file that stands small under the sentence, or in the text: nothing was cut anew, and the printed lines that stand in no picture are not shown there either.

## The three cards

Made as those of the other books, on lines 20018, 20023 and 20066. Two more stood and were dropped, for asking only what a Ballala is. **One word was changed by hand,** on the card of line 20023 and in Kannada alone: its question and its title called the chief "ನಾಯಕ", the model's word, which reads as the hero of a story. They call him "ಬಲ್ಲಾಳ" now, the book's own word, and the card's two Kannada sides
were spoken anew. The sentence on the shelf had the same word and has the same one now. For "chief" in an answer, which must bring no name that the English has not, the models are given "ಅಧಿಕಾರಿ", an officer: the word by which line 20004 says what a Ballala is. The AI that wrote this code read them against the lines, and no person has.

**In Hindi** they were added when they stood in English and Kannada (`worker.smaran.night --into hi`, which changes nothing else of a card): a model wrote each text, a check held it against the English, and a machine put it back into English. All thirteen passed, and
twelve of them were then put right by hand by the same AI. The model had called the chief "मुखिया", who by line 20003 is the head of one village and stands under a Ballala; it had spoken of him in the respectful plural, which these lines do not; and some were stiff.
No reader of Hindi has read them.

## Milestone Two: pages 6 to 9

"The ball game", 64 lines, 20089 to 20152: the children's mother dies, they grow up in their uncle's house, they win a game and lose the ball, the land is divided, and both houses plough on one morning. The name is the
printer's own running head on page 7, "ಚೆಂಡಾಟದ ಜಗಳ", without its quarrel. **An AI chose where it ends:** with the sowing, the last sentence of its paragraph on page 9 and the end of that day; the next paragraph begins
the next quarrel. What was said above of the whole holds here too: no reader of Kannada has checked the Kannada or the English, and nobody has heard the recording.

It was cut in the same way (`night-02.scan.json`, and the same names of files with `night-02`). Of the 91 ends of printed lines inside these paragraphs 12 stand in the middle of a word, and **page 7 itself ends in the middle
of one,** "ಕೇಳಿಕೊಳ್ಳುವು / ದಕ್ಕಾಗಿ". The 57 sentences are 64 lines; none is longer than 151 letters.

| Line | As it was read | As it stands | Whose slip | Why |
|---|---|---|---|---|
| 20096 | ಚೆಂಡಾಟವನ್ನೂ | ಚೆಂಡಾಟವನ್ನೊ | Sarvam's | the printing has the short O |
| 20096 | ಬಿಲ್ಲಾಟವನ್ನೂ | ಬಿಲ್ಲಾಟವನ್ನೊ | Sarvam's | the printing has the short O |
| 20096 | ಆಡುತ್ತಿದ್ದರು | ಆಡುತಿದ್ದರು | Sarvam's | the printing has the older spelling, with one T |
| 20097 | ಆಟವಾಡುತ್ತಿದ್ದರು | ಆಟವಾಡುತಿದ್ದರು | Sarvam's | the printing has the older spelling, with one T |
| 20104 | ಬುದ್ದಿವಂತನು | ಬುದ್ಧಿವಂತನು | Sarvam's | the printing has the stroke under the letter that makes it DHI |
| 20109 | ತಂದೇವು- | ತಂದೇವು— | Sarvam's | the printing has a dash, no hyphen |
| 20116 | ಗದ್ದೆಯು ಬುದ್ದಿವಂತನಿಗೆ | ಗದ್ದೆಯು ಬುದ್ಧಿವಂತನಿಗೆ | Sarvam's | the printing has the stroke under the letter that makes it DHI |
| 20117 | ಬಿಲ್ಲವರು ಬುದ್ದಿವಂತನಿಗೆ | ಬಿಲ್ಲವರು ಬುದ್ಧಿವಂತನಿಗೆ | Sarvam's | the printing has the stroke under the letter that makes it DHI |
| 20121 | ಬೈನ | ಬೈಲಿನ | Sarvam's | the printing has the whole word: of the field |
| 20121 | ಸವಿಾಪಿಸಿತು | ಸಮೀಪಿಸಿತು | Sarvam's | the printing writes MI with its length in an old form, which was read as VI and a loose stroke |
| 20122 | ಬುದ್ದಿವಂತನು | ಬುದ್ಧಿವಂತನು | the printer's | the last line of the page has lost the stroke under the letter; it is Buddhivanta, as everywhere else |
| 20122 | ಹೋಗುತ್ತಿದ್ದನು | ಹೋಗುತಿದ್ದನು | Sarvam's | the printing has the older spelling, with one T |
| 20124 | ಬಂದು- | ಬಂದು— | Sarvam's | the printing has a dash, no hyphen |
| 20130 | 'ಅವನು | ಅವನು | the printer's | a stray piece of type stands before the word: it has not the curl of a quotation mark of this printing, and nothing closes it |
| 20140 | ಎತ್ತಾಯಿತು | ಉತ್ತಾಯಿತು | Sarvam's | the printing has U: was ploughed |
| 20141 | ಬುದ್ದಿವಂತನಿಗೆ | ಬುದ್ಧಿವಂತನಿಗೆ | Sarvam's | the printing has the stroke under the letter that makes it DHI |
| 20142 | ನಾಲೈತ್ತುಗಳನ್ನು | ನಾಲ್ಕೆತ್ತುಗಳನ್ನು | Sarvam's | the printing has a K under the letter: the four oxen |

Nothing else was changed. Two words are doubted and stand as the page has them: "ಸಾರ್ವದಾ" in line 20114, where one expects "ಸರ್ವದಾ", and "ಕಾಣಿಕ" in line 20117, which is "ಕಾಣಿಕೆ" on page 8. In line 20092 "ಸೋದರ / ಮಾವ"
stands on two printed lines, and could be two words as well as one. In 27 places a word differs from the typed pages, and each was looked at on the scan. In eleven of them the typed page is right: they are in the table
above. **In the other sixteen the reading is right:**

| Line | As it was read, and as it stands | As it is typed |
|---|---|---|
| 20094 | ಸಾಯಿನ, ಸಾಯಿನ | ಸಾಯನ |
| 20103 | ಬುದ್ಧಿವಂತನ | ಬುದ್ದಿವಂತನ |
| 20105 | ಬುದ್ಧಿವಂತನು | ಬುದ್ದಿವಂತನು |
| 20109 | ಸೆಳೆದು | ಬೆಳೆದು |
| 20114 | ಸಾರ್ವದಾ | ಸರ್ವದಾ |
| 20120 | ಕುದಿಬಂದು | ಕುದಿಬ೦ದು |
| 20126 | ಹೂಂಕುಟ್ಟಿ, ಕುಡಿದು, ಕೊಬರಿ | ಹೂ೦ಕುಟ್ಟಿ, ಕುಡಿದ, ಕೊಬ್ಬರಿ |
| 20131 | ನನೆಹಾಕಿ | ನೆನೆಹಾಕಿ |
| 20132 | ಬುದ್ಧಿವಂತನ | ಬುದ್ದಿವಂತನ |
| 20140 | ಗದ್ದೆಯು | ಗದ್ದೆಯ |
| 20146 | ನಮ್ಮ | ನನ್ನ |
| 20150 | ಕೊಟ್ಟದ್ದಾಯಿತು | ಕೊಟ್ಟಿದ್ದಾಯಿತು |
| 20152 | ಬುದ್ಧಿವಂತನ | ಬುದ್ದಿವಂತನ |

### Its English

Made and read again by `sarvam-105b` as the first one's; over these long sentences the model thought past its limit, so eleven of the lines were asked for three at a time (`--at-a-time 3`), and eleven others were made a second
time. The AI that wrote this code then read every line against the Kannada. **Five were still wrong and were put right by hand, by that AI and not by Sarvam's model:**

| Line | What had been wrong | What it says now |
|---|---|---|
| 20093 | "He sent a cow for milk": the milk that the cow is for was lost | for the milk a cow, if the cow went dry a buffalo, ... all this he had given, and sent him home |
| 20122 | two words were left as they are in Kannada: "a muhurta", "the village Joisa" | to ask for an auspicious day for the Kambula, and was going to the village astrologer |
| 20123 | the same: "the Joisa's house" | To go to the astrologer's house, he had to cross the Eraje field |
| 20125 | it began a speech that Koti has begun in the line before | Ask for the auspicious day for our Kambula too,” he said, and they gave a coconut ... |
| 20126 | "as soon as his head disappeared from her sight": there is no woman there | as soon as Koti's head had disappeared from his sight |

And in ten lines code set the marks of speech where the Kannada line has them, and the first letter large or small as the sentence before it asks for. Doubted or clumsy, and left as they are: 20094 ("became adults" stands before the ball game
of "small hands"; the Kannada says that they grew big), 20098 ("that is all" for a word that only says "as one knows"), 20112 (who quarrels over whose chicken), 20119 ("only the fire ... did not go out"), 20142 ("the Billavas' Kambula
finished ploughing"), 20144 (no "said" before "Sir!": it does not say that the brothers speak, their voice does).

That some say Deyi died of a spell, and that nobody knows, stands in line 20090 as the book has it. No picture shows those printed lines, no card is made of them, and the shelf says nothing of them.

### Who speaks, and in which voice

Six voices, and 25 of the 64 lines hold somebody's words. The chief and the minister have the voices they have in the first part. New are Koti, `kabir_hi_conversational`, eight lines; Chennaya, `vijay_ta_narration`, seven; and the
minister's children, `chhavi_hi_kids`, who say one thing. Where the two brothers speak at once (20107 to 20109, 20144 to 20146) it is Koti's voice, for he is the elder: an AI decided that. What Chennaya only thinks he says in his own.
The brothers' voices were tried beside the storyteller's before anything was recorded: Koti's lies 8.8 semitones below hers in Kannada and 4.5 in English, Chennaya's 6.1 and 3.4. From each other they lie 2.7 and 1.1, less than the
three that are asked for between any two who speak ten lines or more: neither does, and the lines say each time who speaks. The minister's voice lies nearer to the storyteller's than three semitones in Kannada, 2.8, and he keeps it,
for whoever has heard the first part knows him by it. Over their lines as they were recorded: Koti lies 9.2 semitones below the storyteller in Kannada and 7.2 in English, Chennaya 5.4 and 4.8, the chief 14.2 and 10.4, the minister 3.2 and 3.7; the brothers 3.8 and 2.4 from each other.

It lasts 7 minutes 45 seconds in Kannada and 8 minutes 15 in English. The machine's ear (`saaras:v4`) heard each of the 25 lines from beginning to end, and all 25 say their words in either language. That every line of the joined file starts at its second was found by code. No person has heard it.

### Its pictures and its cards

Fourteen pieces of the scan, one for each paragraph. None opens the part as the title page of the story opens the first, for page 6 begins with a paragraph like any other.

**The three cards came hard.** The command wrote 72. Three came through all its checks at once. Two of them were dropped in the reading: 20006, for its Kannada was wrong and it did not say why the game became a quarrel, and one on line 20145 with a
single point, whose Kannada the machine read as something else; the third is given, 20010. The other two that are given had been proved and had fallen by one thing alone. They were sent through every check again as they were, as the command allows for a
card that its reader has refused, and no word of a question, a title or a point was changed by hand:

| Card | On line | How often it went through the checks |
|---|---|---|
| 20008, "The Ballala divides the land" | 20115. The line that the model had quoted is too long for a card, so **the AI that wrote this code chose this one,** in which the chief says what the card tells | twice: it fell for the length of its line, and then passed |
| 20009, "He ploughs when they plough" | 20129, found by the check, and then kept by the same AI | three times: its title had no room; with another title it came through, and was refused by its reader, for "plough" had come into Kannada as a word that is none; then the words of the fields were given along (`page/words/kn.json`), and it passed |
| 20010, "The minister stays silent" | 20148, found by the check | once |

Other cards that were sent again in the same way came to nothing. In one of them "Koti" came into Kannada as a monkey, "ಕೋತಿ", twice, and the check of the names refused it. That AI read the three against the Kannada lines; no person has. Doubted: "ಭಾಷಣ", a
speech, for what the brothers say, in the Kannada of 20010. And the machine that put the Kannada back into English read two places otherwise, whose brothers they are in the question of 20010 and who decides in the last point of 20009; by that
AI's reading the Kannada says both right.

In Hindi (`--night 2 --into hi`) one of the twelve texts did not come, the question of 20009, and six more were put right by hand by that AI: the field that the brothers leave is "मैदान" in the lines and no sown "खेत", the minister grunts and does not growl, and the
resolve to plough on the same day stands in the time in which it was made. No reader of Hindi has read them.

### What Svaram answers inside it

Asked once, at line 20131 and at 20088, seventeen questions a language (`python -m tests.written --set 9`), the bars written down before. Of eight about what had been told it answered eight in each language, where six were asked for, three of the
English ones and five of the Kannada ones with the book's own line; of eight about what comes later it told nothing. **One bar was missed, that nothing be untrue:** one answer in each language was, by the reading of the AI that wrote this code, and
both to the same question, what the chief promised Deyi for her children. The book has it in the first part, line 20067: "what is left to give I will give to your future children". The answers said:

- "The Ballala promised to give Deyi's future children ornaments and clothes."
- "ಬಲ್ಲಾಳನು ದೇಯಿಯ ಮುಂದಿನ ಮಕ್ಕಳಿಗೆ ಒಡವೆಗಳನ್ನು ಕೊಡುವುದಾಗಿ ಹೇಳಿದನು ಮತ್ತು ಅವರನ್ನು ಗೌರವಿಸುವುದಾಗಿ ಮಾತು ಕೊಟ್ಟನು." (That he would give them ornaments, and honour them; honour he had promised to her. What follows in this answer is true.)

In Kannada two of the book's own lines are true and do not quite answer: 20105 for what the brothers did when the ball was taken (20106 tells it), and 20089 for how Deyi died. And asked in Kannada who wrote the book, it said that it could not look
just then. "Koti Chennaya" is the book's name and the two brothers' too: a question is taken to be about the book only beside a word that nobody says of the two (`both` in `book/about.py`).

## The Hindi

Both milestones are in Hindi too: "देई की दवा" and "गेंद का खेल". `sarvam-105b` made it from the Kannada and the English together and read it again; the AI that wrote this code then read every line against both. **No reader of Hindi has read a line of it,
and nobody has heard it from beginning to end.**

It needed more by hand than the English did, 54 lines of 88 and 28 of 64, each named below. The first text leaned on the English and took over its stiffness; and the second read broke lines as well as mending them: it gave line 20055 the words of the line after it, and it
made of 20081 that Deyi will eat what she has done, where the first text had her answer for it. Lines 20067 to 20077 were made three times and never came through the checks (the second read changed more than half of them each time, or a word was missing), so they were put into Hindi by hand and no line of the model's stands beside them. Where a line of the model's says what the
Kannada says it stands, stiff or not.

The names: the model spelled the 31 in Devanagari, and five were put right by hand: देई (it had दयि), बैदिति (बइदिति), कोटि (कोटी), चौटा (चौट) and कंबुला (कम्बुळ, with a letter that Hindi has not). Nine words are the same in every line (`FIXED_WORDS` in `book/names.py`): पालकी, the
palanquin; कहार, its bearers; हवेली, the chief's house; बैठक, its hall; मैदान, the field; ज्योतिषी, the astrologer; ओझा, the diviner; भेंट, the gift; साहब, how the brothers call the minister. Whom one says तुम or आप to is told to the model for Hindi alone (`IN_LANGUAGE` in
`book/prompts_koti.py`): the chief says तुम to Deyi, whom he calls mother; she says आप to him.

### Its voices and its sound

The same voices as in the other two languages. Asked before anything was recorded, on three lines of each part: the chief lies 11.7 semitones below the storyteller and Deyi 5.5 above her; Koti 7.7 below her, Chennaya 3.6, and 4.1 from each other. Over the lines that are wholly
theirs, as they were recorded: the chief 12.8 below her in the first part and 13.1 in the second, Deyi 4.3 above, Koti 9.5 below and Chennaya 4.8, the brothers 4.7 from each other, the minister 4.4 and 3.8 below her. Nearer than three semitones to somebody lie
those who say four lines or fewer, the lady of the house (1.4 above the storyteller, 2.9 below Deyi), the first visitor (2.4 from the minister) and the second (2.9 from the chief), and in the second part Chennaya and the minister, 0.9: in the one place where the one speaks after the other, the line says who it is.

The first part lasts 9 minutes 17 seconds, the second 8 minutes 3. The machine's ear (`saaras:v4`) heard four seconds from every other line's start in the first part, and all 44 stand in their places; in the second it heard twelve, and all twelve do. It heard each line of another voice from beginning to end: 43 of the 45 in the
first part say their words, and all 25 in the second. The other two end in a cry of one word, "अहा!" (20031) and "उफ़!" (20076): the ear left the first one out and wrote the second "उफ़्फ़", and code finds both in the sound. Lines 20031 and 20064 were said twice, and line 20016 once more after its word was changed. **No person has heard it.**

### Milestone One: what was put right by hand

| Line | As Sarvam's model left it | As it was put right |
|---|---|---|
| 20007 | एक दिन, उस पडुमले पेरुमालु बल्लाल ने अपने साथियों के साथ शिकार पर निकलने के लिए प्रस्थान किया, पास के जंगल में घुसा, और एक जंगली सूअर का पीछा करते हुए, | एक दिन पडुमले का वह पेरुमालु बल्लाल अपने साथियों के साथ शिकार पर निकला और पास के जंगल में घुसकर एक जंगली सूअर का पीछा कर रहा था, |
| 20008 | रास्ते में एक नुकीले कसार्का कांटे ने उसके पैर को छेद दिया, दर्द उसके सिर तक पहुँच गया, और वह वहीं गिर पड़ा। | कि रास्ते में पड़ा जंगली कासर्क का एक नुकीला काँटा उसके पैर में चुभ गया; दर्द सिर तक चढ़ गया, और वह वहीं गिर पड़ा। |
| 20011 | ठीक यहीं पास, बुदी बोम्मय्या नाम का एक............” | ठीक यहीं पास, बूदी बोम्मय्या नाम का एक............” |
| 20012 | एम्बी बातें बल्लाल के मुँह से निकलीं या नहीं, इतनी देर में उसकी आँखों के सामने अंधेरा छा गया और वह वहीं गिर पड़ा। | ये शब्द बल्लाल के मुँह से निकले ही थे कि उसकी आँखों के आगे अँधेरा छा गया, और वह वहीं लुढ़क गया। |
| 20013 | तब उसके नौकर पहाड़ी जंगल में गए, लकड़ियाँ काटकर, उन्हें बाँधकर एक डोली बनाई, और बल्लाल को धीरे से उस पर लिटाकर बुदि बोम्मय्या की बैठक में ले गए और वहाँ उतार दिया। | तब उसके नौकर पहाड़ी जंगल में गए, लकड़ियाँ काटकर, उन्हें बाँधकर एक डोली बनाई, और बल्लाल को धीरे से उस पर लिटाकर बूदी बोम्मय्या की बैठक में ले गए और वहाँ उतार दिया। |
| 20016 | बोम्मय्या ओझा ने अपनी बलि चढ़ाई; अम्मण्ण बैद्य ने अपनी दवा दी। | ओझा बोम्मय्या ने चढ़ावा चढ़ाया; अम्मण्ण बैद्य ने दवा दी। |
| 20018 | बल्लाल के लिए दिन-ब-दिन जलन, दर्द, सूजन और लाल मवाद बढ़ता ही गया। | दिन-ब-दिन बल्लाल की जलन, दर्द, सूजन और लाल मवाद बढ़ता ही गया। |
| 20019 | खाने में स्वाद नहीं, बिस्तर पर नींद नहीं, मन में कोई खुशी नहीं, बल्लाल दर्द से तड़प उठा; वह लकड़ी की तरह सूखकर काँप गया। | खाने में स्वाद नहीं, बिस्तर पर नींद नहीं, मन में कोई खुशी नहीं, बल्लाल दर्द से तड़पता रहा; वह सूखकर तिनका हो गया। |
| 20020 | आस-पास के सभी लोग पडुमले की हवेली में गए, बल्लाल की हालत देखकर उनके आँखों में आँसू भर आए और वे पीछे हट गए। | आस-पास के गाँवों के सब लोग पडुमले की हवेली में जाते, बल्लाल की हालत देखते, और आँखों में आँसू भरकर लौट जाते। |
| 20022 | अब उसकी आँखों की रोशनी चली गई, आँखें कुछ नहीं देख पातीं। | अब उम्र के साथ उसकी नज़र चली गई है, आँखों से दिखता नहीं। |
| 20023 | उसने धीरे से कहा, "ऐसा कहते हैं कि उसकी छोटी बहन देई को भी वह दवा आती है।" | कहते हैं, उसकी छोटी बहन देई को भी वह दवा आती है,” उसने धीरे से कहा। |
| 20028 | "पति कान्तण्ण बैद्य की मरे तीन महीने नहीं हुए हैं" एक और ने कहा। | “उसके पति कान्तण्ण बैद्य को मरे अभी तीन महीने भी नहीं हुए,” एक और ने कहा। |
| 20030 | दास तुरंत निकल पड़े। | नौकर तुरंत निकल पड़े। |
| 20031 | पेरुमालु बल्लाल के कहारों द्वारा सजाकर उसके दरवाजे पर लाई गई पालकी को देखकर देई बैदिति, "अहा!" | पेरुमालु बल्लाल के कहार सजी हुई पालकी लेकर उसके दरवाज़े पर आए हैं, यह देखकर देई बैदिति—“अहा! |
| 20032 | वह भाग्य आ गया है जिसकी मैंने कभी कामना नहीं की थी," और उसी पहनावे में सात पहाड़ियों पर जाकर सात मुट्ठी पत्ते तोड़े; | बिन माँगा भाग्य आ गया,” ऐसा मन में सोचकर, जो कपड़े पहने थे उन्हीं में, वह सात पहाड़ियों पर गई और सात मुट्ठी पत्ते तोड़ लाई; |
| 20034 | उसके बाद उसने वह दवा और नारियल पालकी में रखकर प्रस्थान किया। | उसके बाद उसने वह दवा और नारियल पालकी में रखा और चल पड़ी। |
| 20035 | कहारे पालकी उठाकर लाए। | कहार पालकी उठाकर ले आए। |
| 20041 | बल्लाल देई के चेहरे को ही देखता रहा, "बैदिति! | बल्लाल देई का चेहरा एकटक देखते हुए बोला, “बैदिति! |
| 20043 | पहले मैं अपनी माँ के पेट से आया था; आज यह कहा जाए कि मैं तुम्हारे पेट से आया हूँ, माँ! | पहले मैं अपनी माँ की कोख से आया था; आज लोग कहें कि मैं तुम्हारी कोख से आया हूँ, माँ! |
| 20045 | देई बैदिति तुरंत उठी; उसने अपने लाए हुए दवा के पैकेट को खोला; उसने उस दवा को धोकर हटा दिया जो अम्मण्ण ने पहले लगाई थी; | देई बैदिति तुरंत उठी; उसने अपनी लाई हुई दवा की पोटली खोली; अम्मण्ण ने पहले जो दवा लगाई थी, उसे धोकर हटा दिया; |
| 20047 | ऐसा करने पर, — बल्लाल के लिए, हर पल, हर दिन से — जो उसकी छाती में था वह कमर तक नीचे चला गया; | ऐसा करने से, — घड़ी-घड़ी, दिन-ब-दिन — बल्लाल की छाती में जो था, वह कमर में उतर आया; |
| 20051 | उस दिन से बल्लाल और हवेली के लोगों को देई बैदिति पर सम्मान बढ़ गया। | उस दिन से बल्लाल और हवेली के लोगों के मन में देई बैदिति के लिए सम्मान बढ़ गया। |
| 20054 | फिर, बल्लाल को पहले से बेहतर स्वस्थ देखकर, एक दिन देई बैदिति ने कहा, “बल्लाल! | फिर बल्लाल को पहले से भी ज़्यादा तंदुरुस्त देखकर, एक दिन देई बैदिति ने कहा, “बल्लाल जी! |
| 20055 | मुझे कुछ देना हो तो उसके लिए अनुमति हो” कहकर उसने हाथ जोड़कर विनती की। | मैं अब घर जाना चाहती हूँ। |
| 20056 | "अगर मेरे लिए कुछ देना है, तो आदेश दिया जाए," उसने हाथ जोड़कर विनती की। | अगर मुझे कुछ देना हो, तो उसकी आज्ञा दे दीजिए,” उसने हाथ जोड़कर विनती की। |
| 20059 | मुझे उससे भी एक बात कहनी है" पेरुमालु बल्लाल ने अपनी भौहें उठाते हुए कहा। | उससे भी एक बात पूछनी होगी,” पेरुमालु बल्लाल ने भौहें चढ़ाकर कहा। |
| 20060 | "क्या ऐसा है? | “ऐसी बात है? |
| 20061 | जो एक खोई हुई जान को न बचा पाने वाले थे, क्या वे अब केवल अभी चाहिए?” | जब जाती हुई जान बचानी थी, तब जो यहाँ नहीं थे, अब बस उन्हीं की ज़रूरत है?” |
| 20062 | "ऐसा कहकर," देई ने जवाब दिया और हवेली की बैठक से उठ खड़ी हुई। | देई ने पलटकर यह जवाब दिया, और हवेली की बैठक से उठ खड़ी हुई। |
| 20063 | तभी हवेली की मालकिन औरत ने कहा, “जीवदान करने पर उन्होंने क्या सम्मान किया?”” | तभी हवेली की मालकिन ने कहा, “जीवनदान के बदले इन्होंने उसे क्या मान दिया? |
| 20065 | अपनी मन ही मन कही बात सुनकर बल्लाल ने बैठक की ओर पीठ किए जा रही देई को फिर से पुकारा “यहाँ! | अपने आप से कही हुई उसकी यह बात बल्लाल ने सुन ली; बैठक की ओर पीठ करके जा रही देई को उसने फिर बुलवाया, “यह लो! |
| 20066 | यह ट्रे पकड़ो” यह कहते हुए, उसने उसके हाथ में पान के पत्तों की ट्रे रख दी, “माँ! | यह थाली पकड़ो,” यह कहकर उसने पान की थाली उसके हाथ में दी, “माँ! |
| 20067 | none | ये कर्णफूल, पंखुड़ी वाली बालियाँ, काँटे वाले झुमके, हरे नग की नथ, यह सब तुम्हारा है; जो देना बाकी है, वह मैं तुम्हारे होने वाले बच्चों को दूँगा,” उसने उसे दिलासा दिया। |
| 20068 | none | “मेरी बेटी किन्निदारु है—उसके लिए?” |
| 20069 | none | बैदिति ने पूछा। |
| 20070 | none | “वह तुम्हारे घर में है क्या?” बल्लाल ने पूछा। |
| 20071 | none | बैदिति ने कहा, “जब वह सात साल की थी, तभी हमने पंज के पय्य बैद्य से उसका ब्याह कर दिया। |
| 20072 | none | इस साल अयन संक्रांति पर उसे यहाँ बुलवाना चाहती हूँ,” उसने कहा। |
| 20073 | none | इस पर बल्लाल ने कहा, “यह रेशमी साड़ी, यह साटन की चोली, यह सोने की चूड़ी उसके लिए,” और कुछ गहने और चीज़ें देकर देई बैदिति को विदा किया। |
| 20074 | none | हवेली की बैठक से उतरकर आ रही देई को कंबुला के खेत के पास पहुँचते-पहुँचते प्रसव का दर्द शुरू हो गया। |
| 20075 | none | वह खेत की मेंड़ पर लाल नारियल वाले एक पेड़ से टिककर, दर्द के मारे वहीं खड़ी रह गई। |
| 20076 | none | इतने में वही मल्लय बुद्धिवंत, जिसके बारे में हम बता चुके हैं, हवेली जाने के लिए उसी रास्ते से आ रहा था; देई को रास्ते के बीच बिना हिले खड़ी देखकर वह बोला, “उफ़! |
| 20077 | none | बिल्लव औरत? |
| 20078 | क्या यह खून की चर्बी है? | खून में चर्बी चढ़ी है? |
| 20079 | क्या यह पैसे का घमंड है?” | या पैसे का घमंड है?” |
| 20080 | उसने तीखेपन से कहा। | वह कड़ककर बोला। |
| 20081 | देई ने आह भरते हुए कहा, “अगर मैं घमंड से खड़ी हूँ, तो जो मैंने किया है वही मैं खाऊँगी। | देई ने आह भरते हुए कहा, “अगर मैं यहाँ घमंड से खड़ी हूँ, तो अपना किया मैं आप ही भुगतूँगी। |
| 20082 | अगर मैं मजबूरी में खड़ी हूँ, तो मेरे बच्चे देखेंगे,” उसने धीरे से जवाब दिया। | अगर मैं तकलीफ़ से खड़ी हूँ, तो मेरे बच्चे देख लेंगे,” उसने धीरे से जवाब दिया। |
| 20083 | इतने में उसकी डिलीवरी की खबर हवेली तक पहुँची। | इतने में उसका दर्द उठने की खबर हवेली तक पहुँच गई। |
| 20084 | पेरुमालु बल्लाल ने देई की डिलीवरी के लिए सब कुछ इंतजाम किया। | पेरुमालु बल्लाल ने देई के प्रसव के लिए सारा इंतज़ाम किया। |
| 20085 | देई ने हवेली के एक कमरे में जुड़वा लड़के को जन्म दिया। | देई ने हवेली के एक कमरे में जुड़वाँ बेटों को जन्म दिया। |
| 20086 | सुतक के दिन बीत जाने के बाद बच्चों का नामकरण हुआ। | सूतक के दिन बीत जाने के बाद बच्चों का नामकरण हुआ। |
| 20087 | यह आशीर्वाद देते हुए कि ‘दक्षिण कोटेश्वर देवता के बगल की पत्थर की तरह जियो’, उन्होंने बड़े बच्चे का नाम कोटि रखा, | ‘दक्षिण के कोटेश्वर देव के पास का पत्थर जैसे जीता है, वैसे ही जियो’ यह आशीर्वाद देकर बड़े बच्चे का नाम कोटि रखा गया, |
| 20088 | यह आशीर्वाद देते हुए कि ‘उत्तर चेन्निग देवता के बगल की पत्थर की तरह जियो’, उन्होंने छोटे बच्चे का नाम चेन्नय रखा; इस तरह दोनों का नाम रखा गया। | और ‘उत्तर के चेन्निग देव के पास का पत्थर जैसे जीता है, वैसे ही जियो’ यह आशीर्वाद देकर छोटे बच्चे का नाम चेन्नय; इस तरह दोनों के नाम रखे गए। |

Doubted, and left as it is: कासर्क, a wild tree, has its Kannada name (20008); the ornaments of 20067 are said by what they look like, for Hindi has no name for each; "अयन संक्रांति" for the day on which the sun turns (20072); "उफ़!" for a cry of scorn (20076).

### Milestone Two: what was put right by hand

| Line | As Sarvam's model left it | As it was put right |
|---|---|---|
| 20090 | क्या उसकी स्वाभाविक मृत्यु हुई, या फिर अम्मण्ण बैद्य और मल्लय बुद्धिवंत ने मिलकर उस पर जो जादू किया था, उसी से उसकी जान गई, यह आज तक कोई नहीं जानता। | उसकी स्वाभाविक मृत्यु हुई, या वह उस टोने से मरी जो, लोग कहते हैं, अम्मण्ण बैद्य और मल्लय बुद्धिवंत ने मिलकर करवाया था, यह आज तक कोई नहीं जानता। |
| 20091 | लेकिन पडुमले के बल्लाल ने उन माँ-बाप के बिना बच्चों को नहीं छोड़ा। | लेकिन पडुमले के उस बल्लाल ने बिना माँ-बाप के उन बच्चों को नहीं छोड़ा। |
| 20092 | उसने उनके दूर के मामा, सायिन बैद्य नाम के एक बिलव को बुलाया, उन अनाथ बच्चों को उसकी ज़िम्मेदारी सौंप दी, और बच्चों के पालन-पोषण के लिए दूध से भरा एक बर्तन, | उसने उनके दूर के मामा, सायिन बैद्य नाम के एक बिल्लव को बुलाया, उन अनाथ बच्चों को उसे सौंप दिया, और बच्चों के पालन-पोषण के लिए दूध से भरा एक घड़ा, |
| 20094 | सायिन बैद्य के घर में, कोटि और चेन्नय सायिन बैदिति की देखभाल में बड़े हुए और वयस्क बने। | सायिन बैद्य के घर में कोटि और चेन्नय सायिन बैदिति की देखभाल में पलकर बड़े हुए। |
| 20100 | बिल्ळवर के बच्चे उस दिन जीत गए; ओक्कलिग के बच्चे हार गए। | उस दिन बिल्लवों के बच्चे जीते थे; ओक्कलिगों के बच्चे हारे थे। |
| 20102 | बुद्धिवंत के बच्चों ने कहा, 'मैदान का किराया देना होगा,' और चेन्नय ने झकझोर कर कहा, 'खेलने से पहले किसी ने यह तय नहीं किया था कि मैदान का किराया देना होगा,' और वे अपने-अपने घर चले गए। | बुद्धिवंत के बच्चों ने कहा, ‘मैदान का किराया देना होगा,’ और चेन्नय ने कहा, ‘खेल से पहले किसी ने यह तय नहीं किया था कि मैदान का किराया देना होगा,’ और झगड़ते-झगड़ते वे अपने-अपने घर चले गए। |
| 20103 | गेंद मात्र बैदिति के बच्चों के हाथों में लग गई; बुद्धिवंत के बच्चे खाली हाथ रोते हुए घर गए। | लेकिन गेंद बैदिति के बच्चों के हाथ लग गई; बुद्धिवंत के बच्चे खाली हाथ रोते हुए घर गए। |
| 20108 | गेंद को अच्छी तरह से रख लेना! | गेंद को अच्छी तरह सँभालकर रखिए! |
| 20109 | हमारे छोटे हाथों से तुमने जो गेंद छीनी है, उसे हम बड़े हाथों से खींचकर घर लाएंगे—भूलना मत!” | हमारे छोटे हाथों से आपने जो गेंद छीनी है, उसे हम बड़े हाथों से खींचकर घर लाएँगे—भूलिएगा मत!” |
| 20111 | वहाँ से यहाँ तक बुद्धिवंत के घर वालों और बिलवाओं के घर वालों के बीच मनमुटाव हो गया, झगड़े शुरू हो गए, और अब-तब शिकायत बल्लाल की हवेली में पहुँचती रहती थी। | तब से बुद्धिवंत के घर वालों और बिल्लवों के घर वालों के बीच मनमुटाव हो गया, झगड़े होने लगे, और जब-तब बल्लाल की हवेली में शिकायत पहुँचने लगी। |
| 20112 | झगड़ा यह हुआ कि इस घर की मुर्गी का चूजा उनके आँगन में आ गया, और झगड़ा यह हुआ कि उस घर का बछड़ा उनके खेत के पास आ गया, | इस घर का चूज़ा उनके आँगन में उड़ आया, इस पर झगड़ा, उस घर का बछड़ा इनके खेत के पास आ गया, इस पर झगड़ा, |
| 20114 | “यदि तुम दोनों एक ही मैदान और एक ही पड़ोस में रहते हो, तो तुम्हारा झगड़ा और अव्यवस्था हमारे लिए हमेशा और हर समय अपरिहार्य रहेगा। | “तुम दोनों एक ही मैदान में, एक ही पड़ोस में रहोगे, तो तुम्हारी खटपट से हमें कभी छुटकारा नहीं मिलेगा। |
| 20116 | संपत्ति में निचला कंबुला खेत बुद्धिवंत को, ऊपरी कंबुला बिलवाओं को” इस प्रकार निर्णय करके, | ज़मीन में निचला कंबुला खेत बुद्धिवंत को मिलेगा, और ऊपर वाला कंबुला बिल्लवों को,” यह फ़ैसला करके, |
| 20117 | सीमा तय की, "जब बिलवा कंबुला की जुताई करें तो उन्हें बुद्धिवंत को एक भेंट देनी होगी" इस प्रकार उसने यह नियम बना दिया। | उसने सीमा तय की, और “कंबुला की जुताई करते समय बिल्लव बुद्धिवंत को एक भेंट देंगे,” यह नियम बना दिया। |
| 20118 | इस तरह खेतों को बाँटने के बाद, कोटि और चेंनय्या ने अनिलजे के मैदान को छोड़ दिया, एरजे नाम की जगह पर जाकर वहीं बस गए। | इस तरह खेत बँट जाने के बाद कोटि और चेन्नय अनिलजे का मैदान छोड़कर एरजे नाम की जगह चले गए, और वहीं बस गए। |
| 20119 | हालाँकि कोटि और चेंनय्या दूर चले गए थे, लेकिन मल्लय बुद्धिवंत के मन में सुलगती हुई आग मात्र बुझी नहीं। | कोटि और चेन्नय दूर चले गए थे, फिर भी मल्लय बुद्धिवंत के मन की आग नहीं बुझी। |
| 20122 | बुद्धिवंत ने कंबुला के लिए शुभ दिन पूछने के लिए अपने घर से निकलकर गाँव के ज्योतिषी के पास जाने लगा। | बुद्धिवंत कंबुला का शुभ दिन पूछने के लिए अपने घर से निकलकर गाँव के ज्योतिषी के पास जा रहा था। |
| 20124 | बुद्धिवंत को जाते देख, कोटि उनके घर से बाहर आया—“साहब! | बुद्धिवंत को जाते देख, कोटि अपने घर से बाहर आया—“साहब! |
| 20127 | वह ज्योतिषी के पास गया; लौटते समय उसने झूठ बोलते हुए कहा, “हमारे कंबुला के लिए यह मंगलवार शुभ है, और आपके कंबुला के लिए अगला मंगलवार शुभ दिन है।” | वह ज्योतिषी के पास गया; लौटते समय उसने झूठ बोलते हुए कहा, “हमारे कंबुला के लिए यह मंगलवार शुभ है, और तुम्हारे कंबुला के लिए अगला मंगलवार।” |
| 20131 | ऊपर अटारी में रखे चावल के बीज निकालकर पानी में भिगोए और घर-घर जाकर बोला "कल कंबुला के लिए आदमी चाहिए, बैल चाहिए। | ऊपर अटारी में रखा धान का बीज निकालकर उसने पानी में भिगोया, और घर-घर जाकर कहा, “कल कंबुला के लिए आदमी चाहिए, बैल चाहिए। |
| 20133 | "जिनके पास दो बैल हैं, वे अपनी मर्जी से दोनों को हमारे खेत में चलाएं, वरना उसके खेत में चलाएं" इस तरह उसने घोषणा की। | जिनके पास दो बैल हैं, वे मन हो तो दोनों को हमारे खेत में हाँक दें, नहीं तो उसके खेत में,” यह बात उसने सबको सुना दी। |
| 20137 | प्रभात तारे के उगने और रोशनी फैलने तक, तुम्हारे बैल हमारे खेत में उतर जाने चाहिए। | भोर का तारा निकलने और उजाला फैलने तक, तुम्हारे बैल हमारे खेत में उतर जाने चाहिए। |
| 20138 | घर की औरतों के पानी भरने आने तक, बैल आकर हमारे खेत में खड़े होने चाहिए" यह कहकर उसने आंखें तानकर अपने घर लौट गया। | घर की औरतों के पानी भरने आने तक, बैल आकर हमारे खेत में खड़े हो जाने चाहिए,” उसने आँखें लाल करके कहा, और अपने घर लौट गया। |
| 20142 | यह देखकर कि बिलव समुदाय का कंबुला उसके अपने खेत से पहले जुताई का काम पूरा कर चुका है, बुद्धिवंत क्रोध से भर गया; उनके चार बैलों को अपने खेत में उतरते देख, | अपने खेत से पहले बिल्लवों का कंबुला जुत चुका है, यह देखकर बुद्धिवंत आग-बबूला हो गया; अपने खेत में उतरे उनके चार बैलों को देखकर, |
| 20144 | इस तरह बुद्धिवंत को गुस्से में बैलों को पीटते देख कोटि और चेन्नय “साहब! | इस तरह बुद्धिवंत को गुस्से में बैलों को पीटते देख, कोटि और चेन्नय ने कहा, “साहब! |
| 20146 | चोट बैल की पीठ पर लगती है, लेकिन दर्द सिर्फ हमारे दिलों में होता है; अगर आप हमसे बदला लेना चाहते हैं, तो क्या आपको वह हम पर नहीं निकालना चाहिए, बजाय इसके कि इसे बेचारे बैलों पर निकालें?” | मार बैल की पीठ पर पड़ती है, लेकिन दर्द हमारे दिल में होता है; अगर आपको हमसे बैर है, तो उसे हम पर निकालिए, बेचारे बैलों पर क्यों निकालते हैं?” |
| 20149 | खैर, उस दिन के कंबुला का शोरगुल और हलचल वैसे भी खत्म हो गई। | उस दिन के कंबुला की चहल-पहल किसी तरह पूरी हुई। |
| 20152 | बुद्धिवंत के खेत का बीज पालकी में और बिल्लव के खेत का बीज टोकरी में लाकर, उन्होंने उसे बोया और केले का खंभा खड़ा कर दिया। | बुद्धिवंत के खेत का बीज पालकी में और बिल्लवों के खेत का बीज टोकरी में लाकर, उन्होंने उसे बोया और केले का सजा हुआ खंभा खड़ा कर दिया। |

Doubted or clumsy, and left as the model made them: 20097 ("कोई भेद नहीं रखते हुए"), 20126 (he nods where the Kannada has him grunt a yes), 20140 (what the two rows are that had been ploughed), 20143 (the raised bank from which he jumps is only "where he stood").

## The sheet of facts

Each sentence of `about.txt` rests on a page that was opened on 27 December 2026: the writer on English Wikipedia, "Panje Mangesh Rao" (revision 1392114129); the year, the publisher and the 77 pages on the Internet Archive's item and on Wikimedia Commons (revision 1078983632); the epic, the shrines and the honour in which
the brothers are held on English Wikipedia, "Koti and Chennayya" (revision 1390796716); the film on "Koti Chennaya" (revision 1390728623). It does not say what the brothers did, nor how the story goes on.

## Licence

The book is in the public domain. The typed pages in `source/typed/` come from [Kannada Wikisource](https://kn.wikisource.org/wiki/ಕೋಟಿ_ಚೆನ್ನಯ), under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); by the histories of these pages they are the work of the volunteers Soorya Hebbar, Gshguru and Akasmita there. Eight of
the nine words above were found by holding the reading against them. The English is offered under the same licence.
