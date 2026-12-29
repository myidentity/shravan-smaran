# The server

It gives a browser the page and the sound, keeps who is where in one SQLite file, and tells everybody of a club, or whoever reads alone, after every
change. What it says to the page and to the worker, and what it never says, is agreed in [MESSAGES.md](MESSAGES.md).

```bash
.venv/bin/python -m server --limit 20
.venv/bin/python -m server.club --inviter Sunanda --club "The well readers" --hour 20:30
.venv/bin/python -m server.club --ours
```

The first needs `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`, the worker's `AGENT_NAME` and `SARVAM_API_KEY` in the environment, for it answers
what is asked in writing; with `KEEPERS_WORD` there too it has a page for whoever keeps the app; `--limit` is in rupees, over everything the ledger holds. It listens on this machine only. The second prints two addresses: the club's
link, for everybody, and the inviter's own. The third makes the clubs of the app's own that are not there yet.

| File | What it does |
|---|---|
| `__main__.py`, `club.py` | the two commands above |
| `schema.sql`, `db.py` | the tables, and opening the file; the worker opens the same one |
| `bring_over.py` | a store of an earlier version becomes one of this version, step by step and in one change, with a whole copy beside it |
| `store.py` | most of what the server reads and writes; places, letters, discussions and cards have files of their own below |
| `counted.py` | the part of `store.py` that counts for a day: the marks of addresses, and the minutes of the calls |
| `moves.py` | what a person can do from where: each move is one change of the store, whole or not at all |
| `discussions.py` | a discussion as the store holds it: who is in it, who was invited, how it ends |
| `discussion_moves.py` | what a person can do about a discussion, and the ends that no press brings |
| `discussion_live.py` | the discussions as they happen: Svaram is sent for, the clock ends them, each page is told |
| `club_page.py` | the club's page: who belongs to the club, who is here, how far each has come; the next day, the door of one that anybody may find, and letting somebody in again, for who started the club; and the talk of those who read apart, which opens by itself |
| `doors.py`, `club_shelf.py`, `ours.py` | who may come into a club, in one word, and what whoever started it can make of that; the shelf of clubs as a page of `/club` is told it, and "Come along"; the clubs of the app's own, each with the word by which a page finds its name in the reader's language |
| `ways.py` | how a club reads, in one word: together, apart, letters, or an open evening |
| `letters_kept.py` | the letters of a club that writes, as the store holds them: the ONLY file that reads or writes their three tables, and the wall: who may be told a letter now |
| `letters.py` | letters as they happen: sending one, taking it back, what each open page is told, the light at Club, and the asking for other languages |
| `letters_road.py` | the road into other languages (`worker/letters.py`) as the letters use it: who pays, by the names the ledger knows |
| `preview.py` | what a messenger shows for an address of this app: a name, a sentence and one picture, the same lines in every page, and never which club it is |
| `help_site.py` | where the help is, a site of its own: the address of `--help-site`, as every page is told it. Without one no page leads to any |
| `made.py` | one word for the files under `page/`: written into each page, told first on every line, so that a page made by other files can load itself anew |
| `state.py` | what one page is told: of its club, or of somebody who reads alone |
| `messages.py` | reading what a page sends, believing nothing of it |
| `live.py`, `pages.py` | the open pages, and what each of them is told; it writes first and tells afterwards |
| `whose_page.py`, `watching.py` | two parts of `live.py`: whose page an open one is, and by which road they come; the count, people who have gone, and what else changes without a press |
| `evenings.py`, `evening_moves.py` | the open evening in the store: when one can be begun, how it is made and deleted; what becomes of it until it is over |
| `open_evening.py` | the page of the open evening: whose it is, from "Join now" to the night's end, and the clock that ends a talk in which nothing is said |
| `alone.py` | what somebody who reads alone can do, and her two numbers |
| `places.py` | somebody's place in each book, and which book they have open at `/`: the file that reads and writes the table `places` and `people.book`; `store.py` clears both when a name is freed. A place is written by its line, and the line says the book |
| `nights.py` | how far somebody is in each night, and which they may open; and the night of a club, which goes by who is in its room |
| `readers.py` | the pages of those who read alone; it hands what they type to `worker/written.py`, and the answer back |
| `her_call.py` | the call of somebody who reads alone: open only while she asks aloud |
| `said.py` | the sound of an answer in writing, at its address |
| `shelf.py` | asking the shelf, by anybody at `/`: between a page and `worker/shelf.py`; and the address of a recording, which is held in memory alone |
| `calls.py` | LiveKit: passes, sending the worker, closing a room |
| `rest.py` | closing a call that nobody uses |
| `close.py` | before the start: whether LiveKit can be reached; after the stop: closing every call that is still open |
| `minutes.py`, `rooms.py` | counting the minutes of calls, and nobody in a room where nobody may be; which rooms are looked for |
| `limits.py`, `allowance.py` | every number that may be used up, with its option; what is left of minutes, calls and new people |
| `addresses.py` | where a page comes from, as a mark that nobody can turn back into an address |
| `smaran/` | somebody's cards: which come today and what a press does (`cards.py`), when a card comes back (`days.py`), what a page is told of them (`telling.py`), the address of a night's card's voice (`sound.py`). What somebody asked comes from `worker/smaran/own.py` |
| `book_sound.py` | the sound of a part, under an address that changes with its bytes, so that no phone plays a sound by the times of another |
| `app.py` | the addresses. It also hands out the book's pictures, which lie beside the texts of each book (`book/shyamchi_aai/pictures/`, `book/hungry_stones/pictures/`, `book/koti_chennaya/pictures/`) and not under `page/` |
| `starting.py`, `door_moves.py` | starting a club on the page, and coming into one at its door: who is told what; and each in the store, whole or not at all |
| `guarded.py` | a look of the guard (`worker/guard.py`) as the server asks for it: who pays, and what the page is told |
| `leaving.py` | leaving a club, or being taken out of it by whoever started it, in the store and on every page: what stays hers, what stays theirs, and who starts things after her |
| `figures.py` | which figure somebody has on every page: one for each of a club, for good |
| `names.py`, `hour.py` | a name as it may be shown; the hour at which a club meets, as it is chosen and as it is told |
| `keeper.py` | the gate of the keeper's page ([keeper/](../keeper/README.md)): ONE function answers everything under `/keeper`, for every method, and whoever has not opened the word gets from it what an address gets that does not exist |
| `keeper_desk.py`, `keeper_tells.py` | what the keeper can do there, the rights before the file and the price before the press; and what the page is told of a scan, of a job at Sarvam, and of the book that was made of this very file. The road to Sarvam is `book/read_scan.py`, what is kept `book/scans.py` |
| `settings.py` | what is read from the environment, and the names that the worker must know too |

Its log holds the numbers of clubs and people, and of a scan the twelve letters that are made of its bytes; never a name, a link, a secret, a token, the keeper's word or a letter of a book that was brought.
