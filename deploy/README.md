# On a machine

One machine, one name with https. [Caddy](https://caddyserver.com) stands in front, the server listens behind it on the machine itself, and the worker calls out to
LiveKit; browsers talk to LiveKit directly. You need: a Linux with systemd, Python 3.11 or later, Caddy 2, a name that leads to the machine with the ports
80 and 443 open, and the keys of [.env.example](../.env.example).

The files here hold made-up places: `example.org`, the user `app`, `/home/app`. **Nobody has followed these steps word for word on an empty machine yet.**

## The steps

1. A user of its own for the app, whose files no other user can open, and as this user the code and its packages:

   ```bash
   sudo useradd --create-home --shell /bin/bash app && sudo chmod 700 /home/app
   sudo -iu app
   git clone https://github.com/myidentity/shravan-smaran && cd shravan-smaran
   python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
   ```

2. The keys. Fill in the file; what stands in it is read by both units:

   ```bash
   install -m 600 deploy/env.example /home/app/shravan-smaran.env
   nano /home/app/shravan-smaran.env
   ```

3. The sound, which is not in git. Make it on any computer with [FFmpeg](https://ffmpeg.org) and the same code, one language after the other, and copy
   `data/sound/night-01/<language>/part-2.m4a` to the same place here. The machine itself needs no FFmpeg. A language without its sound cannot be chosen.

   ```bash
   .venv/bin/python -m book.record --lang en --part 2 --yes
   ```

   Night Two the same, into `data/sound/night-02/<language>/part-1.m4a`, and the voices of its three cards beside it, twelve files, of the cards 11, 17 and 18:

   ```bash
   .venv/bin/python -m book.record --lang en --night 2 --part 1 --yes
   .venv/bin/python -m worker.smaran.night --night 2 --sounds --limit 50 --yes
   ```

   **Night Two is in the app only when all of this lies there for English and Kannada.** If one file is missing nobody hears that there is a Night Two, and everything else goes on as before. The server says
   at its start which nights are here, and which file one lacks. The server and the worker look once, when they start: copy the sound first, then start both.
   A part that was recorded anew has new times, and those come with the code: stop both, bring the code and its sound, and start both. A page that lay open meanwhile asks for the new ones by itself.

   The second book the same, into `data/sound/hungry_stones/night-01/<language>/part-1.m4a`, and the voices of its three cards beside it, twelve files, of the cards 10001 to 10003:

   ```bash
   .venv/bin/python -m book.record --book hungry_stones --lang en --part 1 --yes
   .venv/bin/python -m worker.smaran.night --book hungry_stones --sounds --limit 50 --yes
   ```

   **It can be opened only when all of this lies there for English and Kannada.** If one file is missing the shelf says that this book is not here yet, and everything else goes on as before; whoever had it open finds the first book open, and their place in the
   second is kept.

   Its second part the same, into `data/sound/hungry_stones/night-02/`, a part and twelve files of cards again, of the cards 10005, 10008 and 10009:

   ```bash
   .venv/bin/python -m book.record --book hungry_stones --night 2 --lang en --part 1 --yes
   .venv/bin/python -m worker.smaran.night --book hungry_stones --night 2 --sounds --limit 50 --yes
   ```

   If one file of it is missing the book is here with its first part alone. To go back to code that knows the first part alone, the store need not go back: it is the same version. But whoever stands in the second part has a line
   there of which that code has no text, and every question of theirs would break off. Stop both units, lay a copy of the store away, and take back what is of lines 10053 on: in `places` line and furthest line to 10052, and the cards from number 10004 to 20000,
   the questions and the asks of those lines, with their cards. What was read, asked and kept of the second part is lost then, and nothing else; the newer code finds everybody at the end of the first part again, with "Begin" before them.

   The third book the same, into `data/sound/koti_chennaya/night-01/<language>/part-1.m4a`, and the voices of its three cards beside it, twelve files, of the cards 20002, 20003 and 20005:

   ```bash
   .venv/bin/python -m book.record --book koti_chennaya --lang en --part 1 --yes
   .venv/bin/python -m worker.smaran.night --book koti_chennaya --sounds --limit 50 --yes
   ```

   Its Milestone Two the same, as its night 2, into `data/sound/koti_chennaya/night-02/`, with twelve files of the cards 20008, 20009 and 20010:

   ```bash
   .venv/bin/python -m book.record --book koti_chennaya --lang en --night 2 --part 1 --yes
   .venv/bin/python -m worker.smaran.night --book koti_chennaya --night 2 --sounds --limit 50 --yes
   ```

   If one file of it is missing the book has one milestone, and everything else goes on as before. The way back is that of the second part of the second book, with these numbers: in `places` line and furthest line to 20088; away go the cards from number
   20006 on, and the questions and the asks of lines 20089 on, with their cards.

   What was said of the second holds for the third. Neither of the two needs the other. The scan it was read from is not needed to run the app: its pictures and its lines come with the code.

   The pictures need nothing: the ten files of Night One and the twelve of Night Two (`book/shyamchi_aai/pictures/`, 2.5 MB together), the 23 of the second book (`book/hungry_stones/pictures/`, 2.6 MB), the 36 of the third (`book/koti_chennaya/pictures/`, 2.2 MB) and the page's paper come
   with the code. So do the books of the shelf and their vectors (`book/shelf.json`, `book/shelf_vectors.json`): asking the shelf wants the key, and nothing else.

   The voice of Night One's three cards is made in the same way, once for all languages that have their sound: six files a language beside the part's,
   `card-<number>-front.m4a` and `card-<number>-back.m4a` for the cards 9, 1 and 8 of "Shyam's Mother". Without them the cards are there, "Read it to me" is not, and the
   shelf says that "Shyam's Mother" is not here yet: it counts as here when everything of its first night is.

   ```bash
   .venv/bin/python -m worker.smaran.night --sounds --limit 50 --yes
   ```

   And the voices of the three at the open evening: four files a language, `evening-1.m4a` to `evening-4.m4a`, in the same folder. Without them their words stand on the screen alone.

   ```bash
   .venv/bin/python -m worker.open_evening --sounds --limit 50 --yes
   ```

4. The two units, as somebody who may use `sudo`. Look at the numbers in them first (below):

   ```bash
   cd /etc/systemd/system
   sudo cp /home/app/shravan-smaran/deploy/server.service.example shravan-smaran-server.service
   sudo cp /home/app/shravan-smaran/deploy/worker.service.example shravan-smaran-worker.service
   sudo systemctl daemon-reload
   sudo systemctl enable --now shravan-smaran-server shravan-smaran-worker
   ```

5. The proxy. Put [Caddyfile.example](Caddyfile.example), with your name in it, into `/etc/caddy/Caddyfile`; what is in braces at its top must be the first thing in
   that file.

   ```bash
   sudo systemctl reload caddy
   ```

6. Look: both units run, and the first screen opens at your address, in a browser.

   ```bash
   systemctl status shravan-smaran-server shravan-smaran-worker
   ```

People start their clubs themselves on the page, under "Club". A club by a command, as the user `app` in `/home/app/shravan-smaran`, prints the club's link and the inviter's own address, which a club from the page does not have:

```bash
.venv/bin/python -m server.club --inviter Asha --club "Our book club" --address https://example.org --db data/entry.db
.venv/bin/python -m server.club --ours --db data/entry.db   # the app's own clubs on the shelf of clubs, once
```

## A newer version

```bash
sudo -iu app
cd shravan-smaran && git pull && .venv/bin/pip install -r requirements.txt
exit
sudo systemctl stop shravan-smaran-worker shravan-smaran-server
sudo systemctl start shravan-smaran-server
sudo systemctl start shravan-smaran-worker
```

Both old programs stop before a new one starts, and the server starts first: if the tables have changed since the version before, it brings `data/entry.db` over in place, and everybody keeps their place,
their cards and their club. It knows the stores of version 5, 6 and 7; one that is older still is refused in one sentence, and has to be moved away. A worker that is started too early says "Start the server first" and ends; systemd starts it again.

Before anything is changed the server lays a whole copy beside the store, for the app's user only, named after the version that it holds: for example `data/entry.db.version-8`. No copy is ever written over.
If a file of that name lies there already and does not hold exactly what the store holds now, it stays, and the new copy is called `data/entry.db.version-8.2`, the next one `.version-8.3`. No copy is ever deleted either: that is yours to do.

The way back to the version before:

1. Stop both units, and move `data/entry.db`, `data/entry.db-wal` and `data/entry.db-shm` away.
2. Copy the newest copy, for example `data/entry.db.version-8`, to `data/entry.db`.
3. **Move that copy away too**, out of `data/` or to another name. If it stays and somebody has read on meanwhile, the next bringing-over finds that it is older than the store and lays a second one beside it, `.version-8.2`: nothing is lost,
   but then the plain name is the older of the two.
4. Start the code that belongs to the version in the copy's name.

Whatever came after the change is lost then: every place, card and letter since. If the copy is of version 6 **every letter** is lost, for that store has no table for them; if it is of version 7, everybody's place in the second book.

A restart leaves the calls that are open to themselves. To close them too, stop both units and run this as `app`:

```bash
set -a; . /home/app/shravan-smaran.env; set +a
.venv/bin/python run.py stop --db data/entry.db
```

## The keeper's page

On it you lay the scan of an old printed book before the app, have Sarvam's Document AI read it, and see the scan beside what was read ([what it is for](../README.md#a-book-from-a-scan)). It is there only when a word for it stands in the keys' file.

| In `/home/app/shravan-smaran.env` | What it is |
|---|---|
| `KEEPERS_WORD` | A word of at least 20 letters, digits, `-` or `_`; with a shorter one the server says so and does not start. Whoever has it can bring scans and spend up to `--rupees-for-scans` a day, so it belongs to nobody but you. Left empty there is no such page, and every address under `/keeper` answers what an address answers that does not exist |

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(24))"
```

makes one. Put it into the file, start the server anew, and open `https://example.org/keeper/` with the word behind it, once in each browser: it leads on to `/keeper`, and the word does not stand in the address bar any more. After the server was started anew the
word has to be opened once more. It stands in no log of the app; that the proxy keeps no address of a request that failed (below) guards it as it guards a club's link.

- **What is kept:** each scan in a folder of its own, `data/scans/<twelve letters>/`, for the app's user only: the file, what you said of its rights, what Sarvam read, and each page drawn (about 0.3 MB). The twelve letters are the beginning of the file's SHA-256. The machine has to have room for it: a file may have 100 MiB.
- **To delete a scan:** `rm -r data/scans/<twelve letters>`, as the user `app`, and not while Sarvam is reading it. Whoever brings the same file later pays for its reading again. A book that was made of it stays: it does not need its scan.
- **The proxy** needs nothing more for it: the Caddyfile here sets no limit to what is sent, and hands it on as it comes.
- **To shut it:** empty `KEEPERS_WORD` and start the server anew. The scans stay where they are.
- A page is drawn in a thread beside the server, one at a time: on a laptop each took 0.1 to 0.2 seconds, and some 45 MB of memory while it did.

## The options

The two programs take the same numbers, and must be given the same, for each counts by its own. Without an option its number is the one in brackets. `python -m server --help`
says the same.

| Option | When to set it |
|---|---|
| `--limit` | Always. The rupees that `data/ledger.jsonl` may reach in all, not in a day; past it nothing is asked of Sarvam |
| `--db` | Always the same for both: where the store lies |
| `--port` | The server only (8810): when another program has that port. Then change the Caddyfile too |
| `--behind-a-proxy` | The server only, and always when a proxy of yours stands in front; never without one, for then anybody can write where they come from |
| `--help-site` | The server only: (none) the address of a site that says how the app is used, like `https://example.org/help/`. Then every screen on which the app rests leads to its part of it, `#listen` say, in a folder for each language but English (`kn/`, `hi/`). Without it nothing of help stands on any page. Taking the option away takes the way away: a page that lies open has it until it is loaded anew |
| `--rupees-a-day` | (40) What a day may cost you, everybody together |
| `--rupees-a-person` | (8) When one person who reads alone should be able to ask more, or less |
| `--rupees-an-address` | (20) The same for one address: higher where many read behind one, in a school say |
| `--rupees-a-club` | (15) The same for all that one club asks and says |
| `--rupees-a-visit` | (3) What one visit to the open evening may cost. A visit is expected to take 1.50, and so much is set aside when it begins |
| `--rupees-for-visits` | (15) The same for all visits of a day: with it you say how many visitors a day may have, about ten here |
| `--rupees-for-typing` | (10) How much of the day is kept for questions in writing when talks and letters have used up the rest |
| `--minutes-a-day` | (300) When your plan at LiveKit has more minutes, or fewer; everybody in a call counts, Svaram too |
| `--minutes-a-person` | (20) The same for one person who reads alone |
| `--minutes-an-address` | (60) The same for one address |
| `--minutes-a-club` | (150) The same for one club: more, if a full club is to talk for long |
| `--minutes-a-visit` | (10) Minutes in calls of one visit to the open evening, Svaram counted; 6 are set aside for each |
| `--minutes-for-visits` | (100) The same for all visits of a day |
| `--calls-at-once` | (8) Fewer on a small machine: each call is a process of the worker's |
| `--calls-a-person` | (1) Hardly ever: one person has one microphone |
| `--calls-an-address` | (3) Higher where many read behind one address |
| `--typed-a-person` | (1) When somebody should be able to send a second question before the first answer |
| `--typed-an-address` | (3) Higher where many read behind one address |
| `--typed-in-turn` | (20) How many may stand in line; whoever comes after them is asked to press again in a minute |
| `--requests-at-once` | (5) Only when Sarvam allows your account more: it refused the sixth |
| `--people-a-minute` | (10) How many may begin to read alone from one address in a minute: higher for a class that begins together |
| `--people-a-day` | (200) The same in a day |
| `--letters-a-person` | (20) Letters that one person of a club may send in a day, those taken back counted |
| `--rupees-for-letters-a-person` | (1) Rupees at Sarvam for putting one person's letters into the other languages of their club, in a day. Used up, a letter is still sent, and read in its writer's own words |
| `--rupees-for-letters-a-club` | (3) The same for one club |
| `--rupees-for-shelf-a-person` | (1) Rupees at Sarvam for asking the shelf for a book, for one person in a day. Whoever is nobody yet counts as one person with all such from their address. Used up, the shelf itself is still there |
| `--rupees-for-shelf-an-address` | (3) The same for one address |
| `--rupees-for-shelf` | (5) The same for everybody: a part of the rupees of the day, which ends before those that are kept for questions in writing |
| `--rupees-for-scans` | (20) Rupees at Sarvam for reading scans on the keeper's page, in a day. They are no part of the rupees of the day: what the keeper has read takes nothing from the readers |
| `--only-the-book-in` | (none) A language, `kn` say, in which an answer in writing should be the book's own sentence and nothing that a model wrote; of one book alone: `hi:koti_chennaya`, and several with a comma. The cards of what somebody asked there show that sentence alone too, also the older ones, which have their words again when the option is taken off. What is asked aloud and answered aloud is not touched by it: for that, `--only-typed-in` |
| `--only-typed-in` | (none) A book that should be asked in writing only in one language: `hi:koti_chennaya`, and several with a comma. There "Ask the book" opens the field at once, and the server gives no call. For a book whose answers aloud you have not measured, or that came out badly: an answer aloud is said before anybody can check it. A club, which reads the first book, asks as it did |
| `--only-when-asked-in` | (none) A language in which Svaram should put nobody right by itself in a talk, and answer only when asked. `hi` belongs here where Hindi may be read in a club that meets: of fourteen harmless remarks in Hindi one was put right when it was measured. What the three who are played say at the open evening is looked at all the same |
| `--languages` | (`en,kn`) Which languages a reader may choose: `en,kn` or `en,kn,hi`. Hindi is there only where every file of a book or a milestone is there in it, and what lacks it stays as it is for English and Kannada. Off again: `en,kn` and a restart; nobody's place is lost, and whoever read in Hindi reads the same row in English |
| `--languages-of-clubs` | (`en,kn`) The same in a club that writes and on the shelf of clubs. None that `--languages` does not have |
| `--languages-of-talks` | (`en,kn`) The same in a club that meets |
| `--languages-of-evenings` | (`en,kn`) The same at the open evening |
| `--put-across` | (`kn-en,en-kn`) From which language into which what somebody says aloud in a club's talk is put, onto the pages of those who read the other one. `en-kn` alone leaves out Kannada into English, about one line in seven of which said something else when it was measured. With nothing behind it, `--put-across=`, it is switched off: nothing is asked for it, and nothing is sent. Where less than two rupees are left of what a talk may still spend, `--limit` included, no line is made either, and the worker's log says so. `en-hi` and `kn-hi` may be named too, where Hindi may be read in a club that meets: `--put-across kn-en,en-kn,en-hi,kn-hi`. From Hindi there is none: when it was measured a name of the story was lost. Any other direction is refused at the start |

## What stays on the machine

`data/entry.db` holds who is in a club, how far each has come, what was asked and said, and the letters of clubs that write; `data/ledger.jsonl` what each request cost; `data/scans/` the scans that you brought. All of it can be opened by the app's user
only, and by whoever is root. The programs log numbers and times, never a name, a link or a word of anybody's. Caddy keeps no log of the site, but it does write
the whole address of a request that failed into the journal, a club's link and the visitor's own address with it, unless it is told not to: that is what the braces at the top of
the Caddyfile are for.
