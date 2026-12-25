# Shravan Smaran: how this code is written

A book club that works like an online call. It is being built so that Svaram, an AI reader, reads a book aloud to
each person in their own language, and they can stop and ask, talk about it together, and keep small cards to
remember it by. Listening together and asking in private exist; the README says what does not yet.

## The folders

- `book/`: the texts, the names, and the scripts that make text and sound. Every call to Sarvam here goes through
  `book/sarvam.py`; every price is in `book/prices.py`, with the date it was read; every rupee goes through
  `book/ledger.py`. How the book is made, in order: `book/shyamchi_aai/README.md`.
- `server/`: the page's server, the web socket, the store. `server/MESSAGES.md` is the agreement between page, server and
  worker: change it first, then the code.
- `worker/`: Svaram in a private room. `told.py` holds the one function that builds what a model is given.
- `page/`: what the browser gets: plain HTML, CSS and modules, no build step. All words in `page/words/`, one file a language.
- `tests/`: the tests. `made_night.py` is a night of ten lines, `stand_in.py` and `worker_stand_ins.py` stand in for Sarvam,
  `made_call.py` for LiveKit, `phone.py` is a pretend phone.

`server/`, `worker/`, `page/` and `book/shyamchi_aai/` have a README that says what each file is for.

## Run and test

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt && .venv/bin/playwright install --only-shell chromium
.venv/bin/python -m pytest -m "not browser"
.venv/bin/python -m pytest -m browser            # one file at a time where memory is short
set -a; . ./.env; set +a                         # the keys, see .env.example
.venv/bin/python run.py start --limit RUPEES     # and: run.py stop
.venv/bin/python -m server.club --help           # makes a club, prints its two addresses
.venv/bin/python -m tests.evening --help         # a whole evening, live and paid
.venv/bin/python -m tests.gate --help            # what the check makes of 26 questions, paid
.venv/bin/python -m tests.gate_wide --help       # and of 80 more, under three rules, paid
.venv/bin/python -m tests.answers --help         # what Svaram answers to 96 questions, most about Shyam's mother, paid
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
5. **Paid commands say what they cost.** Each prints its cost, and sends only with `--yes`. The worker starts only with a `--limit`.
6. **Keys come from the environment** and are never printed, logged or committed.
7. **Every room and every worker of this app begins with `entry-`**, and there is no name to fall back on: other apps may share
   the LiveKit project.
8. **One language on a screen**, the reader's, also in what is read out by a screen reader.
9. **A test is red before its code.** Each promise the app makes has a test that goes red when the promise is broken.
   No test calls a paid service.

## Style

Small files, each about one thing. Errors a person can meet end in one plain sentence, never a traceback.
Conventional commit messages. `main` always runs.
