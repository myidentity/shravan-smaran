# The worker: Svaram in a private room

```bash
AGENT_NAME=entry-dev LIVEKIT_URL=... LIVEKIT_API_KEY=... LIVEKIT_API_SECRET=... SARVAM_API_KEY=... \
  python -m worker --limit 20
```

It waits until LiveKit calls it into a room by its name, hears the questions of the one person it was sent for, and
answers from the book up to that person's line. `--limit` is in rupees, over everything the ledger holds; without it, or
without a name that begins with `entry-`, it refuses to start. It ends on SIGTERM or Ctrl-C within a few seconds. What it
says to the page and to the store: [server/MESSAGES.md](../server/MESSAGES.md).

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
| `judge.py` | the check (`sarvam-prism`), and the order in which code decides what may be said |
| `writer.py` | the answer (`sarvam-105b-conversations`), and whether it can be spoken |
| `told.py` | what the models are given; the one function that takes a person |
| `voice.py` | Svaram's voice (`bulbul:v4-flash`), kept in memory |
| `notebook.py` | one person's questions and answers in the store |
| `asking.py` | the money limit; once more after a 429 |
| `quiet_log.py` | nobody's words in a log |
| `checks.py` | one request to the model that checks, for all its questions |
| `whose_mother.py` | finds "my mother" and "your mother" in a finished answer |
| `handover.py` | what was said in a discussion: written there, read by the making of cards |
| `smaran/` | the making of cards, beside the jobs: `maker.py` looks for what is wanted, `given.py` builds what the model gets (one function for a night, one for a discussion), `written.py` reads its cards, `proved.py` checks them, `shelf.py` puts them into the store, `voices.py` makes "Read it to me" |

`talk.py`, `desk.py`, `judge.py` and `echo_guard.py` know nothing of LiveKit. The tests run them by a made-up clock.
