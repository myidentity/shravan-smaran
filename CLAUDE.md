# Shravan Smaran: how this code is written

A book club that works like an online call. It is being built so that Svaram, an AI reader, reads a book aloud to
each person in their own language, and they can stop and ask, talk about it together, and keep small cards to
remember it by. Most of that does not exist yet: the README says which parts do.

## The folders

- `book/`: the texts, the names, and the scripts that make text and sound. Every call to Sarvam here goes through
  `book/sarvam.py`; every price is in `book/prices.py`, with the date it was read; every rupee goes through
  `book/ledger.py`. How the book is made, in order: `book/shyamchi_aai/README.md`.
- `server/`: the page's server, the web socket, the store.
- `worker/`: Svaram in a room.
- `page/`: what the browser gets.
- `tests/`: the tests. `tests/stand_in.py` stands in for Sarvam's client.

## Run and test

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
.venv/bin/python -m book.say --help
.venv/bin/python -m book.translate --help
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
5. **Paid commands say what they cost.** Each prints its cost, and sends only with `--yes`.
6. **Keys come from the environment** and are never printed, logged or committed.
7. **A test is red before its code.** Each promise the app makes has a test that goes red when the promise is broken.
   No test calls a paid service.

## Style

Small files, each about one thing. Errors a person can meet end in one plain sentence, never a traceback.
Conventional commit messages. `main` always runs.
