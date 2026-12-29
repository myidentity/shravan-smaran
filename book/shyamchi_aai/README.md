# Shyamchi Aai: Night One, and a part of Night Two

The first of the 42 nights of *Shyamchi Aai* ("Shyam's Mother") by Sane Guruji (Pandurang Sadashiv Sane), as
numbered lines in eight languages, and a part of the second in Marathi, English, Kannada and Hindi, with the second at which
each line starts in the sound.

**The Marathi is the book's own text. Every other language here is a translation made by AI and read again by AI. No
reader of the language has checked it, and there are mistakes in it. The voices are made by AI too.**

| File | What it is |
|---|---|
| `source/` | the pages as Marathi Wikibooks gave them, never edited; `pages.json` names each page's revision and date |
| `nights.json` | the titles of all 42 nights |
| `night-01.mr.tsv` | the Marathi of Night One, one sentence a line, numbered 1 to 354. **Frozen**: everything else points at these numbers |
| `night-02.mr.tsv` | the Marathi of the part of Night Two, numbered 355 to 463: one row of numbers for the whole book. Frozen too |
| `names.mr.tsv` | the names in both nights, looked over against the text |
| `names.json` | each name spelled in the eight scripts, one spelling for all nights |
| `about.txt` | what Svaram knows of the book itself, its writer and this app, and all that it knows of them (`book/about.py`); nothing of what happens after Night One, whichever nights are here: one sentence on it says which are |
| `night-01.<language>.tsv` | the lines in that language, with the same numbers |
| `night-01.<language>.second-read.tsv` | the lines the second read put right: as they were, as they are, and by whom where it was not Sarvam's model |
| `night-01.<language>.part-<n>.times.json` | the second at which each line starts in that part's sound file |
| `night-01.part-2.cards.json`, `night-02.part-1.cards.json` | the cards of the part: every one that stood, also those that were dropped in the reading. The first three that were not dropped are given. The numbers of Night Two's go on after Night One's |
| `night-01.part-2.pictures.json`, `night-02.part-1.pictures.json` | at which line each picture of the part comes |
| `night-01.part-2.evening.json` | what the three say at the open evening (`python -m worker.open_evening`) |
| `night-02.called.json` | what the app calls the part of Night Two |
| `night-01.who.txt`, `night-02.who.txt` | who is who in the lines of the night, for the models |
| `night-01.part-2.speaks.json`, `night-02.part-1.speaks.json` | who speaks each line of the part, for its sound; a line that is not in it is the storyteller's |
| `voices.json` | which voice each of them has, and why |
| `night-01.people.txt`, `night-02.people.txt` | who lives in the story, by the names of `names.json` |
| `sample.m4a` | lines 268 to 274, in English and then in Kannada, to be heard |
| `night-01.made.json`, `night-02.made.json` | which part of the night has text and which has sound, in which language |

The other files of Night Two are called as those of Night One, `night-02.` in place of `night-01.`, and its part is `part-1`.

Night One has two parts. Part one is lines 1 to 251; part two begins at line 252, "I am going to tell you a memory of
my mother and the Savitri vow.", and is a story by itself.

**Of Night Two only a part is here:** sentences 112 to 220 of its page, from Ram's question about the wedding to the
page's end. It is one part, number 1, lines 355 to 463. The 111 sentences before it, the page's title among them, are in
`source/night-02.wikitext` as Wikibooks gave them, and in no file of lines: no model is given them. Which sentences are
taken stands in one place, the table of the books in `book/books.py`, and so do the parts of each night.

Part two of Night One has ten pictures, in `pictures/night-01/`, Night Two twelve, in `pictures/night-02/`, and one table a night, for all languages, says where they come. `by_ear` holds
rows of a line and a picture, sixteen and seventeen: each picture stands from its line until the next row's. `plates` holds those
that stand in the text for whoever reads by eye, nine and twelve, each once, right after its line. `book/pictures.py` reads the table and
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
.venv/bin/python -m book.apart --lang kn --part 2 --say 283 326 339   # can the voices be told apart? The same three lines, said by each
.venv/bin/python -m book.record --lang kn --part 2          # one recording a line, joined into one .m4a in data/
.venv/bin/python -m book.ear --lang kn --part 2             # hears every other line at the second it should start; --only 300 302: these
.venv/bin/python -m book.heard --lang kn --part 2           # hears each line of another voice than the storyteller's, whole
```

The last eight cost, and send nothing until you add `--yes`. One ledger in `data/` counts every rupee; a command stops
before the sum passes its `--limit`. The sound stays in `data/`, outside git.

A line that says something else than the Marathi goes back to the model: `--doubt 300` has it read once more, `--anew 300`
has it made from the start. No line is written by hand, but for [some of Night One](#lines-of-night-one-that-were-put-right-by-hand),
[six of Night Two](#six-lines-of-night-two-that-were-put-right-by-hand) and [92 of the Hindi](#the-hindi-of-the-two-parts).

**What was chosen by hand.** One spelling: the model wrote the port of Night Two as Harne, and it was changed to Harnai, as
it is called in English. The meanings of some old or rare words, which the model is told for the English
(`WORDS_FOR_ENGLISH` in `book/prompts.py`). And five words that Kannada writes the same in every line of Night Two
(`FIXED_WORDS` in `book/names.py`), because the model had four words for one aunt. For Hindi ten such words, three names of places that Hindi
writes otherwise than Marathi, and what the model is told for Hindi alone (`HINDI` in `book/prompts.py`): who says तू and who तुम, and that Shyam speaks of his mother with respect. The AI that wrote this code
chose them from its own reading of the Marathi; no reader of Marathi, of Kannada or of Hindi did.

## Who speaks, and in which voice

**Whatever is recorded for a book from now on has its `speaks` table and a voice for each character before its sound is made.** Both parts of this book that the app reads have it, in English, Kannada and Hindi; Part one of Night One and
the five other languages of part two are read by the storyteller alone, as they were recorded before.

| Who | Lines | Voice at Sarvam |
|---|---|---|
| the storyteller, who is the grown Shyam | all others | `aparna_en_companion` |
| his mother | 47 of Night One, 6 of Night Two | `shalini_enhi_companion` |
| Shyam as a boy | 24 of Night One | `advait_hi_character` |
| Ram, Namdev, a villager and a little boy, who are there when he tells it; the rowers | one each of Night Two: 355, 397, 386, 395, 413 | `sunny_en_social`, `ojas_en_social`, `mukul_mr_stories`, `nupur_en_kids`, `ashwin_en_sports_energetic` |
| his aunt | 430 and 431 | `neha_en_customer` |

Who speaks was decided by the AI that wrote this code, line by line from the Marathi: the quotation marks of the translations are wrong in many places. **No reader of Marathi has checked it.** What the grown Shyam says to his friends, and
his mother's words where he only remembers them (328, 354), are the storyteller's, and so is what people in general say of a crying child (447). Eleven lines that the storyteller begins or ends around somebody's words are cut inside the line, eight in
Night One (260, 261, 264, 270, 275, 305, 325, 335) and three in Night Two (413, 452, 460), in each language at its own place. `book/speaks.py` refuses a table whose pieces are not the line, letter for letter, and `book.record` a language that lacks the pieces of a line.

Each has the same voice in all three languages. The names say for which language Sarvam made a voice; none of these was made for Kannada, the boy's for Hindi and the mother's for English and Hindi. Before the recording the storyteller, the mother and the boy said the same three lines, and code measured how high each
voice is (`book/pitch.py`); three semitones between any two were asked for:

| | mother and storyteller | the boy and the storyteller | the boy and his mother |
|---|---|---|---|
| English: three lines, and all their whole lines in Night One | 3.9, and 4.2 | 9.1, and 10.6 | 5.2, and 6.4 |
| Kannada: the same | 3.5, and 4.0 | 9.1, and 8.6 | 5.6, and 4.5 |
| Hindi: the same | 4.5, and 4.9 | 8.9, and 10.2 | 4.4, and 5.3 |

The mother's voice is the higher one. A lower, older one was looked for, and none of the women's voices that were tried stood three semitones below the storyteller's. The voices of the others were chosen by their names and by Sarvam's own samples, and not measured
beforehand. The machine's ear then heard each of the 84 new lines in each language from beginning to end: 84 say their words in English and in Hindi, and 83 in Kannada at once and line 315 when it was made a second time. **No person had heard the voices side by side before they were put in.**

## What the machine's ear found

Every odd-numbered line, of Night One and of the part of Night Two, was listened to for four seconds from the second where it should start, by Sarvam's
`saaras:v4`. A start matches when 0.7 or more of the words heard are words said there. In part two of Night One and in Night Two, in English and Kannada, that was the recording in one voice. In Hindi it was the recording with all its voices, and every fourth line, with the last of Night One. Since the others have theirs the storyteller's lines in English and Kannada are the
same recordings at new seconds, but for five that were [put right by hand](#lines-of-night-one-that-were-put-right-by-hand) later, and code has found every line of the four at its second to within a thousandth.

| | Night One, part one | Night One, part two | Night Two | Lines that did not match |
|---|---|---|---|---|
| English | 126 of 126 | 51 of 51 | 54 of 55 | 377 |
| Kannada | 121 of 126 | 50 of 51 | 54 of 55 | 27, 43, 129, 153, 167; 301; 419 |
| Telugu | 126 of 126 | 51 of 51 | | |
| Marathi | | 50 of 51 | | 331 |
| Tamil | | 49 of 51 | | 293, 317 |
| Hindi, every fourth | | 27 of 27 | 28 of 28 | |
| Bengali, Gujarati | | 51 of 51 each | | |

In each of the eleven the words heard are the right line's, heard or spelled a little differently. With English part two
of Night One cut one line late on purpose, 16 of 20 starts failed, so the check does see a wrong start. For Night Two nothing
was cut again: what was heard at each start was held against the line before it, and 49 of 54 failed in English, 50 of 54
in Kannada. The check says nothing about whether a translation is right, and no person has listened from beginning to end.

## Lines of Night One that were put right by hand

An AI that was given the app to use as a stranger would, stopped at these lines of part two: it lost who speaks, or what is meant. **Seven English lines and eight Kannada ones were put right by the AI that wrote this code,
not by Sarvam's model, and recorded anew. No reader of Kannada has read them, and no person has listened to them.** `night-01.en.second-read.tsv` and `night-01.kn.second-read.tsv` hold each as it was and as it is, and a test finds one more.
Whoever makes this text anew (`book.text --anew`) loses them.

**Lines 252 and 253 say something else than the Marathi.** There they point back at the line before them, which the app reads to nobody:

| Line | The Marathi | As it was | As it is |
|---|---|---|---|
| 252 | मी त्यासंबंधीचीच एक आठवण सांगणार आहे. ("I am going to tell a memory about just that.") | I am going to tell a memory about that. | I am going to tell you a memory of my mother and the Savitri vow. |
| | | ಆ ಸಂಬಂಧದ ಒಂದು ನೆನಪನ್ನು ನಾನು ಹೇಳಲಿದ್ದೇನೆ. | ನನ್ನ ತಾಯಿ ಮತ್ತು ಸಾವಿತ್ರಿ ವ್ರತದ ಬಗ್ಗೆ ಒಂದು ನೆನಪನ್ನು ನಾನು ನಿಮಗೆ ಹೇಳುತ್ತೇನೆ. |
| 253 | आतापर्यंतची ही प्रस्तावनाच होती. ("All this so far was only the introduction.") | This was merely the introduction so far. | It happened like this. |
| | | ಇಲ್ಲಿಯವರೆಗೆ ಇದೊಂದು ಪೀಠಿಕೆಯಷ್ಟೇ ಆಗಿತ್ತು. | ಅದು ನಡೆದದ್ದು ಹೀಗೆ. |

The others were held against the Marathi:

| Line | What had been wrong | As it was | As it is |
|---|---|---|---|
| 261 | the boy calls his mother by the word for "a mother" | ನಾನು ತಾಯಿಯ ಬಳಿಗೆ ಹೋಗಿ, 'ಏನು ತಾಯಿ?' ಎಂದು ಕೇಳಿದೆ. | ನಾನು ತಾಯಿಯ ಬಳಿಗೆ ಹೋಗಿ, 'ಏನಮ್ಮಾ?' ಎಂದು ಕೇಳಿದೆ. |
| 263 | whose feet | Shall I press the feet? | Shall I press your feet? |
| 265 | the feet are wretched, not she or he, and she asks how much one can press them | Wretched, how many days must I press it daily still? | These wretched feet, how long can you go on pressing them, day after day? |
| | the same: "Poor thing, how many days" | ಪಾಪ, ಪ್ರತಿದಿನ ಎಷ್ಟು ದಿನ ಒತ್ತಬೇಕು? | ಈ ಹಾಳಾದ ಕಾಲುಗಳನ್ನು ದಿನಾ ಎಷ್ಟು ಅಂತ ಒತ್ತುವುದು? |
| 266 | a mother does not say "sir" to her small son | ನೀನು ಕೂಡ ಸುಸ್ತಾಗಿರಬೇಕು, ಅಯ್ಯಾ. | ನಿನಗೂ ಸುಸ್ತಾಗಿರಬೇಕು, ಕಂದಾ. |
| 270 | the same, and what she says sounded like a question | ಅಮ್ಮ ಮತ್ತೆ ಹೇಳಿದರು, "ಶ್ಯಾಮ್, ನೀನು ದಿನವಿಡೀ ಕೆಲಸ ಮಾಡಿ ಸುಸ್ತಾಗುತ್ತೀಯಾ, ಅಯ್ಯಾ. | ಅಮ್ಮ ಮತ್ತೆ ಹೇಳಿದರು, "ಶ್ಯಾಮ್, ನೀನು ದಿನವಿಡೀ ಕೆಲಸ ಮಾಡಿ ಸುಸ್ತಾಗುತ್ತೀಯ, ಕಂದಾ. |
| 273 | he asks whether he ever said no | "Mother, haven't I ever said no?" | "Mother, have I ever said no?" |
| 274 | the storyteller's words stood in quotation marks | "I said." | I said. |
| 275 | she is moved, and her answer goes on after "No" | Mother said with emotion, "No." | Mother was deeply moved. She said, 'No. |
| 276 | words that make no sentence. The new one says "no" with the word that he asks with in 273 | ನೀನು ಎಂದಿಗೂ ಇಲ್ಲೆ ಅಂತ ಹೇಳ್ತಾ ಇಲ್ಲೆ, ನೋಡು, ನಾಳೆಯಿಂದ ವಟಸಾವಿತ್ರಿ ವ್ರತ ಶುರುವಾಗ್ತದೆ. | ನೀನು ಎಂದೂ ಬೇಡ ಅನ್ನುವುದಿಲ್ಲ. ನೋಡು, ನಾಳೆಯಿಂದ ವಟಸಾವಿತ್ರಿ ವ್ರತ ಶುರುವಾಗುತ್ತದೆ. |
| 340 | God was arrested. The Marathi says that Pundalik bound him and brought him; "by his devotion" was added, for that is how the legend means it | ದೇವರನ್ನು ಬಂಧಿಸಿ ತರುವಂತಾದನು. | ಅವನು ತನ್ನ ಭಕ್ತಿಯಿಂದ ದೇವರನ್ನೇ ಕಟ್ಟಿ ಕರೆತಂದನು. |

The machine's ear heard the beginning of all fifteen where they should be, and each line of the mother's and the boy's among them, and Kannada line 252, from beginning to end. The other lines are the recordings that they were, at new seconds. Measured with the new ones, no two of the three voices stand nearer to each other than 3.9 semitones in either language. None of the three cards that are given
rests on a line of these tables.

## Six lines of Night Two that were put right by hand

The part lasts 8 minutes 51 seconds in English and 10 minutes 3 in Kannada. In six lines of the Kannada the paid passes left something that the Marathi does not say, or a
word that is none. **These six, and no others, were put right by hand, by the AI that wrote this code and not by Sarvam's model,** and recorded anew:

| Line | What had been wrong | What it says now |
|---|---|---|
| 379 | the palms do something to their heads "like their heads" | they sway their heads again and again |
| 400 | a word that is none, where the sea brings ornaments | ornaments, to put on its child |
| 406 | a word that is none, where somebody's luggage is left behind | somebody's |
| 415 | the aunt was counted as a thing is | as a person is |
| 452 | the mother gives her child "near the cart" | she gives it into the servant's hands |
| 460 | the mother calls Shyam "love" | "child", as in Night One |

`night-02.kn.second-read.tsv` holds each as the model gave it and as it is, and a test finds a seventh. The machine's ear heard the beginning of all six, and of the last
line, where they should be. Whoever makes this text anew (`book.text --anew`) loses them.

There will be other mistakes that nobody has seen: no reader of Kannada has read it. The AI doubts these Kannada lines and left them as they are: 376, 383, 393, 407, 412, 418, 422, 437,
441, 447 and 459; and in English 369 to 371 (one boat, where the Marathi has several), 383, 432 and 452 ("the aunt" for "my aunt").
Of its cards, the question of card 18 has a slip of grammar in Kannada ("ಮಗುವಿನ ಮೊದಲೆ"); it too stands as the model gave it.

## The Hindi of the two parts

Part two of Night One lasts 5 minutes 55 in Hindi, the part of Night Two 9 minutes 2. Sarvam's model made both texts from the Marathi and from the English as they are now, and read them again. **Then 51 of the 103 lines of the one and 41 of the 109 of the
other were put right by hand, by the AI that wrote this code and not by Sarvam's model, before they were recorded. No reader of Hindi has read a line, and no person has listened to one.** `night-01.hi.second-read.tsv` and `night-02.hi.second-read.tsv` hold each of the 92 as it was
and as it is, and tests find one more. Whoever makes these texts anew (`book.text --anew`) loses them. What they were put right for, with some of them:

| What had been wrong | Lines | As it was | As it is |
|---|---|---|---|
| 252 and 253 say here what they say in English and Kannada, and not what the Marathi says | 253 | अब तक बस एक प्रस्तावना ही थी। | बात यूँ हुई। |
| a lover's word for a child, or तुम from a mother who says तू | 266, and 252 to 353 in many places | तू भी थका होगा, प्यारे। | तू भी थक गया होगा, बेटा। |
| a question that ended as a statement | 290, 315 to 319, 348 | क्या तू मैं नहीं है। | तू यानी मैं ही, है ना? |
| a woman's words with a man's verb | 323 | मैं कम से कम भगवान के पास तो जाऊंगा। | कम से कम भगवान के पास तो जाऊँगी। |
| Shrikrishna drove the horses and took up the used plates in the house of Dharma, who is called Dharmaraj here, so that nobody takes him for the word "dharma" | 318 | तुम्हारा पसंदीदा श्रीकृष्ण घोड़े दौड़ाता है और धर्मघर से जूठन लाता है। | तेरे प्यारे श्रीकृष्ण तो घोड़े हाँकते थे और धर्मराज के घर की जूठन उठाते थे। |
| Pundalik grew up, where he became great | 339 | पुंडलीक अपने माता-पिता की सेवा करके बड़ा हुआ। | पुंडलीक अपने माता-पिता की सेवा करके महान बना। |
| as in Kannada, with "by his devotion" | 340 | उसने भगवान को बाँधकर ला लाया। | वह अपनी भक्ति से भगवान को ही बाँधकर ले आया। |
| a Marathi word that is none in Hindi, or another: बंदर is a monkey, भरती a recruiting | 332, 372, 375, 392, 393, 398, 408 | हर्णे बंदर थोड़ा कष्टदायक था। | हर्णे बंदरगाह पर थोड़ी तकलीफ़ होती थी। |
| the ship was in a bad state, where the journey was hard | 367 | उस समय जहाज़ की हालत बहुत खराब थी। | उन दिनों जहाज़ से सफ़र करना बहुत मुश्किल था। |
| "on her body", where a child is at the breast | 414, 416, 417, 455 | बुआ के शरीर पर भी दूध पीने वाला बच्चा था। | बुआ का भी एक दूध पीता बच्चा था। |
| other people's milk, where other milk than a mother's is meant | 418 | बच्चे को दूसरे का दूध पिलाया जा रहा था; … | बच्चे को ऊपर का दूध पिलाते थे; … |
| the aunt asks what he is chewing, where he bites | 430 | 'अरे क्या चबा रहे हो ऐसे? | 'अरे, ऐसे काटता क्यों है? |
| a verse that is Hindi in the book itself had been put into other words | 445 | गरीबों पर दया करने वाला और दान देने वाला दूसरा कोई नहीं। | दीन को दयालु दानी दूसरा न कोई। |

In line 321 the Hindi follows the Marathi's turn of phrase, "at the most, what will happen?", which English and Kannada have word for word, "coming and going". There will be other mistakes that nobody has seen. The AI doubts these lines and left them as the model gave them: 279, 289, 308, 313, 314, 342, 344 and 346;
369 to 371 (one boat, where the Marathi has several), 376, 377, 387, 389, 395, 405, 423, 429, 431, 432, 439, 444, 447, 452 and 459.

### The cards in Hindi

The six cards that are given were put into Hindi when they stood in English and Kannada (`worker.smaran.night --into hi`, which changes nothing else of a card): a model wrote each of the 22 texts, a check held it against the English, and a machine put
it back into English. Two did not come, the questions of cards 9 and 11. The AI that wrote this code read all of them against the Hindi lines and put 13 right by hand, those two among them: the rounds that Shyam does are his mother's, and not his; it is her words that melt his
heart, where the model had written her love; she speaks of God's eyes, and with respect; and some were stiff. No reader of Hindi has read them.

## Licence

The text comes from [Marathi Wikibooks](https://mr.wikibooks.org/wiki/श्यामची_आई) under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The translations here are offered under the same
licence.
