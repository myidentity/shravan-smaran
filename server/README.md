# The server

It gives a browser the page and the sound, keeps who is where in one SQLite file, and tells everybody of a club after every
change. What it says to the page and to the worker, and what it never says, is agreed in [MESSAGES.md](MESSAGES.md).

```bash
.venv/bin/python -m server.club --inviter Sunanda --club "The well readers" --hour 20:30
.venv/bin/python -m server
```

The first prints two addresses: the club's link, for everybody, and the inviter's own. The second needs `LIVEKIT_URL`,
`LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET` and the worker's `AGENT_NAME` in the environment, and listens on this machine only.

| File | What it does |
|---|---|
| `schema.sql`, `db.py` | the tables, and opening the file; the worker opens the same one |
| `store.py` | everything the server reads and writes |
| `moves.py` | what a person can do from where: each move is one change of the store, whole or not at all |
| `discussions.py` | a discussion as the store holds it: who is in it, who was invited, how it ends |
| `discussion_moves.py` | what a person can do about a discussion, and the ends that no press brings |
| `discussion_live.py` | the discussions as they happen: Svaram is sent for, the clock ends them, each page is told |
| `state.py` | what one page is told of its club |
| `messages.py` | reading what a page sends, believing nothing of it |
| `live.py` | the open pages, the count, and people who have gone; it writes first and tells afterwards |
| `calls.py` | LiveKit: passes, sending the worker, closing a room |
| `rest.py` | closing a call that nobody uses |
| `minutes.py` | how many minutes of calls a day may use up, and nobody in a room where nobody may be |
| `smaran/` | her cards: what a press does, when a card comes back, the address of its voice |
| `app.py` | the addresses |
| `names.py`, `hour.py` | a name as it may be shown; the hour of this evening |
| `settings.py` | what is read from the environment, and the names that the worker must know too |

Its log holds the numbers of clubs and people, never a name, a link, a secret or a token.
