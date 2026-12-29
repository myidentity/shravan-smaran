# Shravan Smaran: how this code is written

A book that is read to you, or that you read yourself, and that you can ask. Alone, or in a club of people you know that works like a call: they
hear it together and talk about it; or of one that never meets, where each reads when it suits and they write a few lines to each other, which each
reads in their own language with the writer's own words under them. In the talk Svaram is silent but where it finds a fact of the story told wrong, which it does fewer than half of the
times; and what one says aloud there stands on the page of whoever reads the other language, in that one (`worker/aloud.py`, `worker/discussion/across.py`). Whoever has nobody to read with finds a shelf of clubs that anybody may join (`server/doors.py`: `clubs.door` says who may come in; `worker/guard.py` reads what strangers would read), and an open evening, with three whom the app plays and who are said to be played on every screen.
Small cards of what they read, and of what they asked, come back on their days. A part of a book is a `night` in code, files and
messages, and a milestone to whoever reads (`tests/milestones.py` holds every screen to it). Wherever the book is read, a picture of the moment stands
under the sentence: a watercolour, or in a book that was read from a scan the printed paragraph itself. The README says what does not exist yet.

## The folders

- `book/`: the texts, the names, the shelf of books (`shelf.json`), and the scripts that make text and sound. **`book/books.py` is the one table of the books that can be read here:** a line, and
  a card, says its book by its number (the first has 1 to 9999, the second begins at 10001, the third at 20001), and whatever is asked with a line is answered by that book alone (`book/reading.py`). Every call to Sarvam here goes through
  `book/sarvam.py`; every price is in `book/prices.py`, with the date it was read; every rupee goes through
  `book/ledger.py`. How a book is made, in order: `book/shyamchi_aai/README.md`. `book/wash/` paints the pictures; `book/pictures.py` reads at
  which line each comes. A book that was read from a scan is cut by `book/scanned.py` and its own table, `book/scan_pictures.py` cuts its pictures (`book/koti_chennaya/README.md`), and `book/shelf.py` refuses a row without what the scan's host says of its rights. Who speaks each line of a part, and in which voice: `book/speaks.py`, `book/voices.py`.
- `server/`: the page's server, the web socket, the store. `server/MESSAGES.md` is the agreement between page, server and
  worker: change it first, then the code.
- `worker/`: Svaram, in a private room and in writing; `worker/discussion/`: in a club's talk. `told.py` holds the one function that builds what a model is
  given of a person, `discussion/told.py` the one that builds it of a talk. `written.py`, `smaran/own.py` and `letters.py` run in the server's process.
- `page/`: what the browser gets: plain HTML, CSS and modules, no build step. All words in `page/words/`, one file a language. Two looks: the bench
  (`css/bench.css`) and, wherever the book itself is read, its own sheet (`css/sheet.css`). Every colour is named in `bench.css`.
- `keeper/`: the page of whoever keeps the app, on which a scan is brought and read (`book/read_scan.py`, `book/scans.py`). **It never moves under `page/`, which is handed out to everybody:** `server/keeper.py` is the one gate before all of it, and
  whoever has not opened its word must not learn from any address that it is there (`tests/test_keeper_gate.py`). It is in English alone, for one person.
- `deploy/`: how it runs on a machine; every option of the two programs is explained there, and a test looks that none is missing.
- `tests/`: the tests. `made_night.py` is a book of two nights, of ten lines and of eight, with made-up pictures (`made_pictures.py`), `made_second.py` a second book of six lines beside it, `made_stones.py` the second book's own two parts and `made_third.py` the third book's own texts, each with a made-up sound, `real_night.py` the book's own lines
  and pictures with a made-up sound, `stand_in.py` and `worker_stand_ins.py` stand in for Sarvam,
  `made_call.py` for LiveKit, `phone.py` is a pretend phone, `made_scan.py` makes small PDFs, `keeper_browser.py` is a laptop with the keeper's page.

`server/`, `worker/`, `page/`, `keeper/` and each book's folder have a README that says what each file is for.

## Run and test

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt && .venv/bin/playwright install --only-shell chromium
.venv/bin/python -m pytest -m "not browser"
.venv/bin/python -m pytest -m browser            # one file at a time where memory is short
set -a; . ./.env; set +a                         # the keys, see .env.example
.venv/bin/python run.py start --limit RUPEES     # and: run.py stop
.venv/bin/python -m server.club --help           # makes a club, prints its two addresses; with --ours the app's own clubs, once
.venv/bin/python -m worker.smaran.night          # the cards of the night, once: says what it costs; read them before --sounds
.venv/bin/python -m tests.evening --help         # a whole evening of a club, live and paid
.venv/bin/python -m worker.open_evening          # what the three say at the open evening, once: says what it costs; --sounds makes their voices
.venv/bin/python -m tests.open_evening --help    # one visit to the open evening, live and paid
.venv/bin/python -m tests.alone_day --help       # two days of one person alone, live and paid
.venv/bin/python -m tests.alone_two_books --help  # one person from one book into the other and back, live and paid
.venv/bin/python -m tests.two_letters --help     # two people of a club that writes, in two languages, live and paid
.venv/bin/python -m tests.letters --help         # what becomes of 96 letters into Hindi and out of it, once: read them, paid
.venv/bin/python -m tests.facts --help           # whom Svaram puts right in a talk, of 60 remarks, and whom it must not, paid
.venv/bin/python -m tests.aloud --help           # whether what is said aloud in a talk can stand on another's page in their language, 60 lines, paid
.venv/bin/python -m tests.gate --help            # what the check makes of 26 questions, paid
.venv/bin/python -m tests.gate_wide --help       # which of 80 more are answered, paid
.venv/bin/python -m book.apart --help            # whether the voices of a part can be told apart, before it is recorded, paid
.venv/bin/python -m book.heard --help            # whether each line of another voice than the storyteller's says its words, paid
.venv/bin/python -m book.vectors                 # each book of the shelf as numbers: again when a row changes, paid
.venv/bin/python -m tests.shelf --help           # which books of the shelf come to 40 requests, and with --clubs which clubs to 20, paid
.venv/bin/python -m tests.guard --help           # what the guard makes of what strangers would read in an open club, paid
.venv/bin/python -m tests.answers --help         # what Svaram answers to 96 questions, most about Shyam's mother, paid
.venv/bin/python -m tests.about --help           # what it says about the book itself, and what stays closed, 76 questions, paid
.venv/bin/python -m tests.written --help         # and to 24 in writing, with the book's sentence under each, paid
.venv/bin/python -m tests.where --help           # whether the place is right that somebody is told who asks for what comes later, 44 questions, paid
```

Python 3.11 and later: use nothing newer than 3.11 offers. What the app needs is in `requirements.txt`, what only
the tests need in `requirements-dev.txt`, each with its exact version.

## The rules this code is written by

These hold for all code here, also for the parts that are still to come.

1. **The wall.** What one person asks in private and what a discussion says are two contexts. What a model is given
   is built by one function that takes a person, or by one that takes a discussion. No function takes both.
2. **Written before announced.** Every change is written to the store before anyone is told of it.
3. **Nobody's words in a log.** Logs hold ids and lengths.
4. **Only a person's own tap opens their microphone.** Anything the app does by itself leaves it closed.
5. **Paid commands say what they cost.** Each prints its cost, and sends only with `--yes`. The worker and the server start only with a `--limit`, and
   what a day may use up stands in `server/limits.py`.
6. **Keys come from the environment** and are never printed, logged or committed.
7. **Every room and every worker of this app begins with `entry-`**, and there is no name to fall back on: other apps may share
   the LiveKit project.
8. **One language on a screen**, the reader's, also in what is read out by a screen reader.
9. **A test is red before its code.** Each promise the app makes has a test that goes red when the promise is broken.
   No test calls a paid service.
10. **A voice for each who speaks.** Whatever is recorded for a book has its `speaks` table and a voice for each character in the book's `voices.json` before its sound is made
    (`book/shyamchi_aai/README.md`, "Who speaks, and in which voice"). `book.apart` first, then `book.record`, then `book.heard`.
11. **A language is asked of by itself.** English and Kannada are everywhere (`EVERYWHERE` in `book/languages.py`): what lacks one of them is here for nobody. One that is offered beside them (`BESIDE`, the option `--languages`) is
    asked only for whoever reads it: `night.for_reader(language)` gives the books as they find them, `server/offered.py` says in which places they may be. No code decides by "Kannada, or else English".

## Style

Small files, each about one thing. Errors a person can meet end in one plain sentence, never a traceback.
Conventional commit messages. `main` always runs.
