# The worker: Svaram in a private room, in a club's talk, and in writing

```bash
AGENT_NAME=entry-dev LIVEKIT_URL=... LIVEKIT_API_KEY=... LIVEKIT_API_SECRET=... SARVAM_API_KEY=... \
  python -m worker --limit 20
```

It waits until LiveKit calls it into a room by its name. In a private room it hears the questions of the one person it was sent for, and
answers from the book up to that person's line. In a club's room it comes for one talk, up to the line that the talk goes to, and goes when the talk ends. `--limit` is in rupees, over everything the ledger holds; without it, or
without a name that begins with `entry-`, it refuses to start. It ends on SIGTERM or Ctrl-C within a few seconds. What it
says to the page and to the store: [server/MESSAGES.md](../server/MESSAGES.md).

`written.py`, for what is asked in writing without a call, `letters.py` and `shelf.py` run elsewhere: in the server's process.

| File | What for |
|---|---|
| `__main__.py` | starts it: the name, the limit, the signals |
| `visit.py` | one job, from the dispatch to the end; joins the parts below |
| `room.py` | LiveKit: her track, the sound from before the track stood, the messages, the loudspeaker |
| `desk.py` | whose microphone is heard, what the page may ask for, when to go home |
| `talk.py` | one press on "Ask a question", over as many questions as she likes |
| `alarm.py` | a count that can be held while she speaks |
| `ear.py` | Sarvam's ear (`saaras:v4`), connected and paid only while her microphone is open |
| `plain_letters.py` | takes away the capitals that the ear puts on every word of some questions |
| `echo_guard.py` | takes Svaram's own words out of what the microphone hears |
| `judge.py` | the check (`sarvam-prism`), and the order in which code decides what may be said; in writing, the proof of every answer; about the book itself, the proof by its sheet (`book/about.py`) |
| `rests.py` | which line of the book stands under an answer in writing |
| `ahead.py` | where the book tells what somebody asks for too early: the lines after hers are looked through, and a place comes back, never a word of what stands there |
| `into_language.py` | puts an answer that was proved in English into the reader's language, with the book's names and words |
| `names_kept.py` | of an answer that was put into Hindi, and of no other: whether two names of one person still stand side by side, and a name without a row in the names file as the book has it; else it is refused |
| `written.py`, `in_writing.py` | a question in writing, from the page to its answer in the store |
| `talk_in_writing.py` | a question that is asked aloud by somebody who reads the text herself: answered in writing |
| `letters.py`, `letter.py` | a letter of somebody in a club, put into another reader's language: the way there and code's look at what came; what the model is asked, and for which pairs of languages (`PAIRS`). In the server's process too |
| `gender.py`, `story_names.py` | what code looks for there: a sentence in Hindi that makes a man or a woman of whoever writes; the names of the story, with certainty and loosely |
| `aloud.py` | what somebody says aloud in a talk, put into the language of another who is in it: what the model is asked, code's look at what came, two requests at most in six seconds. `discussion/across.py` asks for it, and its measure, `tests/aloud.py` |
| `shelf.py` | asking the shelf for a book: who waits for an answer, what it may cost, how long it may take. Nothing of it is kept. In the server's process too |
| `suits.py` | which books suit a request: put into English where it is not, found by numbers (`embeddinggemma-2`), chosen among the nearest five by `sarvam-105b-conversations`, and held against their rows by `sarvam-prism` |
| `clubs_asked.py` | the same asking over the clubs that anybody may join: what the models are told of a club, what no sentence may say of one, and the clubs' numbers, made of their rows and held in memory alone |
| `guard.py`, `contact.py` | what strangers would read in a club that anybody may find, its name, its sentence and each letter: code looks for addresses, mails and telephone numbers, then `sarvam-prism` answers four questions; without a clear no to all four nothing passes |
| `shelf_ear.py` | what is said to the shelf, one recording of twelve seconds at most, written down (`saaras:v4`) |
| `under_way.py` | requests on their way to Sarvam: one that nobody waits for any more still comes to its end, so that its cost is known |
| `turns.py` | never more than five requests at Sarvam from all questions in writing, letters and the shelf among them |
| `said.py` | the sound of an answer in writing, made once, when somebody first wants to hear it |
| `spending.py` | what asking may cost in a day: hers, her address's, everybody's; and what letters may, and asking the shelf |
| `writer.py` | the answer (`sarvam-105b-conversations`), and whether it can be spoken |
| `told.py` | what the models are given; the one function that takes a person. Everything in it goes by her line, which says the book |
| `of_a_book.py` | what is one book's own in it: who says "I" in the lines, how that one is to be called, how the check is asked, and the words by which an answer shows that it took somebody of the book for Svaram or the listener. The first book's stay to the letter |
| `voice.py` | Svaram's voice (`bulbul:v4-flash`), kept in memory |
| `notebook.py` | one person's questions and answers in the store |
| `asking.py` | the money limit; once more after a 429 |
| `quiet_log.py` | nobody's words in a log, the server's included |
| `checks.py` | one request to the model that checks, for all its questions |
| `kept_back.py` | of which book of the shelf no more is said than its kind, its writer and its row's own sentence, whatever a model writes when somebody asks the shelf |
| `whose_mother.py` | finds "my mother" and "your mother" in a finished answer about the first book |
| `not_met.py` | the names that stand only in a night which somebody has not begun: no model is given them for her, and an answer that names one is not said to her. Whoever lives in another book is a stranger too |
| `handover.py` | what was said in a discussion, in English; kept for the cards of a talk, which do not exist yet |
| `smaran/` | the cards of a night, below |

By which words code knows that an answer speaks of "my mother", of the book itself or of a milestone that is still to come stands for each language in the files above. In Hindi one word has several right spellings and
its case word stands apart, so there it is looked for as a whole word, in each of them: `book/hindi.py`. What Svaram finds of the books is what the reader's language has of them (`Night.for_reader`): of a milestone that is
not in Hindi yet nobody who reads Hindi is told that it is here.

The cards of a night, in `smaran/`. Their numbers go on from one night to the next. All but `own.py` is one command, `python -m worker.smaran.night`, which is run once for a part of the book, with `--night 2` for the second night and `--book` for another book; nobody who
uses the app makes a card, and nothing in it takes a person or a store:

| File | What for |
|---|---|
| `night.py` | the command: what it costs, the one file it leaves in the book's folder, and with `--sounds` the voice of the cards that are given, with `--into` beside it in that language alone |
| `making.py` | from the part's lines to the cards that stand: the order of all that follows, how long a text may be, and asking for more |
| `given.py`, `texts.py` | what the model gets that writes them, and the one that checks: the part's lines, who is who, and nobody |
| `written.py` | the cards as they are written, in English, in a shape that code believes nothing of |
| `proved.py` | the check of a card: its quote, its title, each point, and whether what is left answers the question |
| `languages.py` | puts what is proved into the other languages; what fails in one is in none |
| `one_more.py` | with `--into hi`: one language more for the cards that are given, by the same road, and nothing else of them changes; what does not come right or has no room is told, and waits for a hand |
| `titles.py` | with `--titles`: a card that fell by nothing but its title goes on from the record of its making with another one, through every check again |
| `sentence.py` | which sentence of the book stands under a card: chosen by a check, copied by its number |
| `read_back.py`, `shown.py`, `record.py` | the other languages back in English by a machine, what is shown on the terminal, what is kept in `data/` |
| `voices.py`, `at_once.py` | each side of a card said aloud and kept as a file; four requests at a time |
| `own.py` | the one part that is about a person: what they asked, as cards of their own. It runs in the server's process |

A club's talk, in `discussion/`:

| File | What for |
|---|---|
| `visit.py` | one job: from the dispatch until the talk has ended in the store |
| `room.py` | LiveKit: a microphone for each person who has opened one in this talk |
| `lead.py` | whom Svaram hears, what is written down, which remark is put right, and when it speaks |
| `heard.py` | one remark or question, while Svaram deals with it |
| `typed.py` | a part of `lead.py`: a question that is typed, for which no microphone has to be there; from its English on it is a question like a spoken one |
| `telling.py` | a part of `lead.py`: what the pages are told, each in their own language |
| `played.py` | the turns of the three whom the app plays at the open evening: which begins when, and when it is over; from there each goes the way of a person's remark |
| `member.py` | what one person says, piece by piece, until it is a whole remark or question |
| `across.py` | what one says aloud, for the pages of those of the others who read another language: who gets it, in which order, and that it is never in Svaram's way; how it is written is `aloud.py`, above |
| `came_back.py` | another's voice that came out of a loudspeaker and back through somebody's microphone: known where the two ears write different letters. Only `across.py` asks |
| `facts.py` | a remark against the book: many conditions, and all must hold before anybody is put right |
| `memory.py` | a remark about the speaker's own life, which is never put right |
| `answers.py` | an answer to "Ask Svaram": written, checked and decided as in private |
| `told.py`, `texts.py` | what the models are given of ONE talk, and the texts they are given; nothing in them knows of a private question |
| `words.py` | what is said to each in their language; with a fact the book's own sentence, and no word of a model |
| `rows.py` | an answer in several languages, as the model writes it |
| `names.py`, `echo.py` | names of the story that were misheard; Svaram's own voice in somebody's microphone |
| `played.py` | at an open evening: leads the turns of the three whom the app plays, and hands each to `lead.py` like what a person has said |
| `record.py`, `requests.py` | the talk in the store; one request to Sarvam, with its time. A line for another's page waits while more than one other is on its way |

What the three say was made once, by `open_evening/`: `python -m worker.open_evening`. Nothing in there runs at a visit.

How it is asked whether a remark tells a fact of the story stands for each language in `CLAIM_ASKED` in `facts.py`. An opinion said in
English that every other check has wrong is asked about once more (`BEHIND` in `texts.py`): "I think" often stands before a plain fact. What is said in the languages of
`--only-when-asked-in` is written down and not checked. `python -m tests.facts --help` measures the checks.

`--put-across` names from which language into which what is said aloud is put onto the others' pages; with nothing behind it no line is asked for. A direction can be named only once it was measured (`python -m tests.aloud --help`), and then it
stands in `DIRECTIONS` in `server/limits.py`. The wordings of all are in `aloud_wordings.py`; a pair of languages without one makes no line. From Hindi there is a wording each way and no direction: in the measure a name of the story was lost.

`talk.py`, `desk.py`, `judge.py` and `echo_guard.py`, and in `discussion/` all but `visit.py` and `room.py`, know nothing of LiveKit. The tests run them by a made-up clock.
