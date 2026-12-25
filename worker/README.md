# The worker: Svaram in a private room, in a club's talk, and in writing

```bash
AGENT_NAME=entry-dev LIVEKIT_URL=... LIVEKIT_API_KEY=... LIVEKIT_API_SECRET=... SARVAM_API_KEY=... \
  python -m worker --limit 20
```

It waits until LiveKit calls it into a room by its name. In a private room it hears the questions of the one person it was sent for, and
answers from the book up to that person's line. In a club's room it comes for one talk, up to the line that the talk goes to, and goes when the talk ends. `--limit` is in rupees, over everything the ledger holds; without it, or
without a name that begins with `entry-`, it refuses to start. It ends on SIGTERM or Ctrl-C within a few seconds. What it
says to the page and to the store: [server/MESSAGES.md](../server/MESSAGES.md).

`written.py` is the one part that runs elsewhere: in the server's process, for what is asked in writing, without a call.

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
| `judge.py` | the check (`sarvam-prism`), and the order in which code decides what may be said; in writing, the proof of every answer |
| `rests.py` | which line of the book stands under an answer in writing |
| `into_language.py` | puts an answer that was proved in English into the reader's language, with the book's names and words |
| `written.py`, `in_writing.py` | a question in writing, from the page to its answer in the store |
| `talk_in_writing.py` | a question that is asked aloud by somebody who reads the text herself: answered in writing |
| `turns.py` | never more than five requests at Sarvam from all questions in writing |
| `said.py` | the sound of an answer in writing, made once, when somebody first wants to hear it |
| `spending.py` | what asking may cost in a day: hers, her address's, everybody's |
| `writer.py` | the answer (`sarvam-105b-conversations`), and whether it can be spoken |
| `told.py` | what the models are given; the one function that takes a person |
| `voice.py` | Svaram's voice (`bulbul:v4-flash`), kept in memory |
| `notebook.py` | one person's questions and answers in the store |
| `asking.py` | the money limit; once more after a 429 |
| `quiet_log.py` | nobody's words in a log, the server's included |
| `checks.py` | one request to the model that checks, for all its questions |
| `whose_mother.py` | finds "my mother" and "your mother" in a finished answer |
| `handover.py` | what was said in a discussion: written there, read by the making of cards |
| `smaran/` | the making of cards, beside the jobs: `maker.py` looks for what is wanted, `given.py` builds what the model gets (one function for a night, one for a discussion), `written.py` reads its cards, `proved.py` checks them, `shelf.py` puts them into the store, `voices.py` makes "Read it to me" |

A club's talk, in `discussion/`:

| File | What for |
|---|---|
| `visit.py` | one job: from the dispatch until the talk has ended in the store |
| `room.py` | LiveKit: a microphone for each person who has opened one in this talk |
| `lead.py` | whom Svaram hears, what is written down, which remark is put right, and when it speaks |
| `member.py` | what one person says, piece by piece, until it is a whole remark or question |
| `facts.py` | a remark against the book: many conditions, and all must hold before anybody is put right; then the words for it |
| `memory.py`, `first_person.py` | a remark about the speaker's own life, which is never put right; the words "I" and "our", which Svaram never says of the book |
| `answers.py` | an answer to "Ask Svaram": written, checked and decided as in private |
| `told.py`, `texts.py` | what the models are given of ONE talk, and the texts they are given; nothing in them knows of a private question |
| `rows.py`, `words.py` | the same thing in several languages as the model writes it; what is said to each in theirs |
| `names.py`, `echo.py` | names of the story that were misheard; Svaram's own voice in somebody's microphone |
| `record.py`, `requests.py` | the talk in the store; one request to Sarvam, with its time |

How it is asked whether a remark tells a fact of the story stands for each language in `CLAIM_ASKED` in `facts.py`. What is said in the languages of
`--only-when-asked-in` is written down and not checked. `python -m tests.facts --help` measures the checks.

`talk.py`, `desk.py`, `judge.py` and `echo_guard.py`, and in `discussion/` all but `visit.py` and `room.py`, know nothing of LiveKit. The tests run them by a made-up clock.
