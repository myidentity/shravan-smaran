# Who tells whom what

Three programs: the **page** (a browser), the **server** (`python -m server`), the **worker** (`python -m worker`: Svaram in a
private room, and Svaram in a discussion). This file is the agreement between them. Code that sends something else is wrong; if
something else is needed, this file changes first.

Five roads:

| Road | Between | Carries | Never carries |
|---|---|---|---|
| the web socket `/ws` | page and server | who is where, at which line; presses; passes for a call | a word of a question or of an answer, but for the third road |
| data messages in a private LiveKit room | page and worker | what was heard, what Svaram answers | anything about the other people of the club |
| **a question in writing:** `typed` and `written` on that same web socket | the page of somebody who reads alone, and `worker/written.py`, which runs in the server's process | what she typed, what Svaram answers | anything to another page, or about anybody else |
| **what somebody asks the shelf:** `ask_shelf` and `shelf_found` on that same web socket, and one recording to `/shelf/heard/<word>` | the page of anybody at `/`, and `worker/shelf.py`, which runs in the server's process | what she is in the mood for, and up to three books | anything into the store; anything to another page; who she is |
| data messages in the club's LiveKit room, while a discussion is open | page and worker | whom Svaram hears, what Svaram says to all; and a question that somebody types there, from their page to Svaram's own place in the call | to another page: what a person said or typed, in any words. Anything from a private room |

A question that is asked aloud goes: her microphone, LiveKit, the worker, Sarvam's ear, the worker, the store and her own page. The server and
the other pages never hold it, with one exception that is hers: from the day after, what she asked comes back to her as a card ("The cards"). Then
`worker/smaran/own.py`, which runs in the server's process, reads her question and its answer, and the server hands both on to her one page, as it does with an
answer in writing: into no log, no `state`, no `reader` and no table of its own.

A question in writing passes through the server's process. The server's own code only hands it on: the text goes from the socket into
`worker/written.py` and the answer from there to the one page that asked. It is written into no log, into no `state` and no `reader`, and into no table by
the server. `worker/written.py` writes both into `questions`, as the worker does, before the page is told. **No code outside `worker/` names that
table.** Who could read it on its way: whoever runs the server, and Sarvam.

What is said in a discussion goes: a microphone, LiveKit, the worker, Sarvam's ear, the worker, and in English into the table `said`. Only the
worker's program reads that table (`worker/handover.py`). Nobody gets a card of it. **What is typed there** goes from her page to Svaram's own place in the call and from there the same way, without
an ear: no other page is handed it, and it does not pass through the server.

## Addresses

| Address | What |
|---|---|
| `/` | the page of somebody who reads alone: see "Somebody who reads alone" |
| `/said/<word>` | the sound of one written answer. `word` is long and random, and stands in the `written` or `answer` it belongs to. Made at the first request, kept in memory for an hour at most; after that made again. 404 for a word that stands under no answer, 503 when no voice comes |
| `/c/<link>` | the page of a club. Who reads alone has a club of one in the store, and its link opens nothing: 404, like a link that was never made, with the same page, which says in the reader's language that no club has this address. The inviter's own address is the same with `#<secret>`; a browser never sends what stands after `#` |
| `/club` | the page of whoever has no club: the open evening, the shelf of clubs, and starting a club. See "The open evening" and "The shelf of clubs" |
| `/evening/<language>.json` | from which line an evening reads, and what the three say in it |
| `/evening-sound/<language>/<number>.m4a` | one turn of theirs, said aloud: made once, lying beside the part's sound; 404 where nobody has made it. In byte ranges |
| `/page/<file>` | the page's files |
| `/night/<language>.json`, `/night/2/<language>.json` | Night One's, and that of a later night by its number; 404 for a night that is not here (see "The nights"). `{language, first, last, seconds, sound, lines: {"252": "..."}, starts: {"252": 0.0}, pictures: {by_ear: {"252": "/picture/night-01/01.webp"}, plates: {"252": "..."}}}`: the part of it that is read; `sound` is the address below, and `pictures` says at which line each picture comes: see "The pictures" |
| `/sound/<language>.m4a`, `/sound/2/<language>.m4a` | the sound of that part, in byte ranges (an iPhone plays nothing without them). `sound` in the night's answer carries `?v=` and a word made of the file's bytes: what comes under it may be kept for a year. A word that is not the present file's is 410, and the page then asks for the night once more: its sound has another address and its lines begin at other seconds. Without `?v=` the sound comes too, and is asked for anew each time |
| `/book/<id>/night/<number>/<language>.json` | the same for a night of any other book, with what a page has in its own words of the first one alone: `book`, its `id`; `name`, `writer` and `says`, as on the shelf, and `comes_from` of a book that has it there; and `called`, what the part is called. 404 for a book or a night that is not here, and for the first book, whose addresses are those above. The page asks for it only when she opens that book |
| `/book/<id>/sound/<number>/<language>.m4a`, `/book/<id>/picture/<folder>/<name>.webp` | its sound, with `?v=` as above, and its pictures, as those of the first book below. The addresses stand in the one before |
| `/picture/<folder>/<name>.webp` | one picture of the book, the same for everybody: `folder` is small letters, digits and `-`, `name` two digits; anything else is 404, and so is one that is not there. The browser may keep it, and asks each time whether it has changed |
| `/said/<word>/front`, `/said/<word>/back` | the same for a card of what she asked: her question; the answer and the book's sentence under it. `word` stands in `cards` |
| `/card-sound/<language>/<number>/front.m4a`, `.../back.m4a` | one side of a card of the night, said aloud: the question; or the headline, the points and the book's sentence. The same file for everybody, made with the card and lying beside the part's sound (`data/sound/`); 404 where nobody has made it. In byte ranges |
| `/shelf/<language>.json` | the shelf of books, as the page shows it: see "The shelf" |
| `/shelf/heard/<word>` | POST: what she has just said to the shelf, as one recording; `word` is the one she was given for it, good once and for a minute |
| `/ws` | the web socket. No secret, name or number of a person ever stands in an address |

## The books

More than one book can be read here. The first is the one that the app began with; `book/books.py` is the one table of all.

- **A line says its book by its number:** the first book has 1 to 9999, the second begins at 10001, the third at 20001. A card of a book does the same. So whatever is asked with a line is answered by that book alone (`book/reading.py`), and no line of
  one can be given for a line of the other. 10000 is where somebody stands who has not begun the second, 20000 the third.
- **In a message, and in an address, a book is called by its `id`,** the one it has on the shelf. In the store it is a number (`Book.number`).
- **A night has its number inside its book:** Night One is number 1 in each. Wherever a number of a night stands below, it is one of the book that is named beside it, or else of the one she has open; in a club's messages, and in `night_cards` without a `book`, of the first.
- **Another book is here** when everything of its first part is, in every language that can be chosen: what "Night Two is here" asks for below, and its sheet and its names. If one file is missing it is not here: no message speaks of
  it, no address answers for it, and whoever had it open finds the first one open; her place in it is kept.
- **Her place in each is kept for itself.** `people.line`, `furthest` and `in_book` are always those of the first book, also while another is open; every other book has its row in `places`, with the same three, from her first "Begin" there
  on. `people.book` says which one she has open at `/`. At `/` one function writes a place, and it goes by the line (`server/places.py`, `write`); one reads her with her place in the book she has open (`her`). A club
  writes that of the first book alone (`server/store.py`). Her `place`, `way`, `stop`, page and
  language are one for all books, for she is in one at a time.
- **Opening another book ends the pause:** a question about one is never given to a model together with one about the other.
- **Clubs, the open evening, talks and letters are of the first book alone.** They read `people`, never `people.book` and never `places`: whoever has another book open at home is, for her club, where she stands in the first. A press on a
  club's page that leads to `/` opens the first book (`hello`, `from_club`).

## The nights

**What is a night here, in code, in files, in messages and addresses, is a milestone to whoever reads or hears it,** on every screen and in Svaram's mouth: not every book has nights. One reaches a milestone at the last line of its part.

The app reads a part of Night One and a part of Night Two. **The lines have one row of numbers for the whole book:** Night One's end at 354, Night Two's part goes from 355 to 463. So a line says by itself in which night it
stands, and "not after her line" is one comparison everywhere.

- **Night Two is here** when everything of it lies on the server: its lines, times and sound, its cards with every side said aloud, its pictures with their table, and what it is called, in every language that can be
  chosen (`book/one_night.py`, `missing`). If anything is missing it is not here: no message speaks of it, no address answers for it, and everything is as with one night.
- **Their furthest line in its book says how far somebody is in each night** (`people.furthest`, in another book `places.furthest`), and nothing else does: a night is *not begun* below its first line, *inside* from its first line on, *finished* at its last. `people.line` is their place in the
  night they opened last; `in_book` only says whether that one is begun and not at its end, and is cleared whenever somebody goes between `/` and their club.
- **The next night opens when the one before it is finished,** the same day. No press, no line sent by hand and no question leads into it before that.
- **No message tells anything of a night to who has not finished the one before it:** not its name, no line, no picture's address, nobody's name in it, no card. The addresses `/night/2/...`, `/sound/2/...` and those of its
  pictures are open to whoever types them, as Night One's later lines are: the page asks for them only when she opens the night.
- **A club has no night of its own: it goes by who is there.** In its room it is the first night that somebody in the room has not finished; if all of them have finished all, the newest. So a club that finished Night One together
  reads Night Two next, and nobody hears a line of Night Two in a club before they have come to the end of Night One. While somebody reads there it is the night of their line. What each has read at home stays theirs, and counts.
- **To a reader who has not finished Night One nobody stands further than its end:** whoever has begun or finished Night Two is told of to them, on the club's page, in the room, by the letters and by the dots, just as somebody
  who has finished Night One.

## Where a person can be

`people.place` in the store, one of six in a club (whoever reads alone has places of her own, below). Only the server changes it.

| Place | Screen | Call room | Microphone |
|---|---|---|---|
| `door` | the door, the language, the name | none | off |
| `room` | the club's room; the count while one runs; the discussion while one is open | the club's | her own press on "Talk" or "Ask Svaram" |
| `reading` | the book is read to her | her own | off |
| `paused` | the book stands still | her own | off |
| `asking` | a question, the thinking, the answer | her own | her own press on "Ask a question" |
| `ended` | the night's end | none | off |

Every change of place by the server ends with the microphone closed on her page, truly: the browser's track is stopped.
`asking` is told to the others as `paused`. The cards are no place: a page opens them from `door` and from `ended`, where nobody is in
a call and nobody is taken along by a start.

## Page to server

Each message is one JSON object; `t` says which. A press carries `n`, a number the page counts up; the server answers it
with `ok` or `sorry` and the same `n`, after the change is in the store and after the new `state` has been sent. A message that is
not understood, or holds a number that makes no sense, changes nothing and closes nothing. One longer than 4,096 bytes ends its connection.

| `t` | With it | From | What the server does |
|---|---|---|---|
| `hello` | `n`, `link`, `page`, `fresh`, `secret`?, `inviter`? | first message of every connection | finds the club, and the person of `secret` or of the `inviter` secret |
| `language` | `n`, `code` | `door` | keeps it. Somebody unknown becomes a person now, and gets `who` |
| `come_in` | `n`, `name`? | `door`, `ended` | to `room`; without `name` the name stays as it is |
| `start` | `n` | `room`, while no discussion is open | begins the count of five seconds for everybody in the room; one that runs already goes on |
| `wait` | `n` | `room` | stops the count for everybody |
| `at` | `line` | `reading` | keeps the line, if it is one of the part's and not before the one she is at |
| `pause` | `n`, `line`? | `reading`, `asking` | to `paused` |
| `go_on` | `n` | `paused`, `asking`; `room`, if she is in the middle of the book | to `reading`, from the beginning of her line: she alone, without a count |
| `ask` | `n`, `line`? | `reading`, `paused`, `asking` | writes a new row in `asks` with her line as it is at this moment, to `asking`; sends the worker to her room if none is there. **It is a spoken question,** `asks.way` is `ear` whatever way she reads in at `/`: this page knows no answer in writing, and no `line` |
| `ended` | `n` | `reading`, at the last line | to `ended`; the next start begins at the first line. Whoever has come so far for the first time has the night's cards now |
| `discuss` | `n`, `line`? | `reading`, `paused`, `room` | opens a discussion, or joins the open one: to `room`. Refused unless `may_discuss` |
| `join` | `n`, `line`? | `reading`, `paused` | to `room`, where the others are, whether a discussion is open or not |
| `not_now` | `n` | `reading`, `paused` | puts the invitation away; told to nobody |
| `call_svaram` | `n` | `room`, while a discussion is open | sends Svaram there if it is missing. Pressed with "Ask Svaram", beside `ask` to the worker |
| `cards` | `n` | `door`, `ended`; alone also `text` | answers with `cards`, now and after every change of hers until this page leaves or connects anew |
| `remembered`, `forgot` | `n`, `card`, `day` | the same | the card goes away and comes back: see "The cards" |
| `not_today` | `n`, `day` | the same | everything that is due waits until tomorrow |
| `leave` | `n` | anywhere but `door` | to `door` |
| `stir` | | anywhere but `door` | nothing changes for her. She has pressed something, so the calls stay open or may be entered again: see "A call that nobody uses" |
| `here` | `n` | anywhere, also before `hello` | answers with `ok`. The page asks whether the line is alive: see "A line that dies" |
| `pass` | `n`, `room`: `"club"` or `"own"` | see "Where a person can be" | answers with `pass`; refuses a room that is not the one of her place, one that is at rest, and every one when the day has had its most |

- `card` is a number out of `cards`. The server looks for it among the cards of the person whose connection this is, and nowhere else.
- `stir` is sent with every press on a button, before what the press itself sends. It has no answer.
- `page` is a long random word that a page makes for itself when it is loaded. `fresh` is true in the first `hello` after
  loading and in the first after a press; false when the page connects again by itself. A `hello` with `fresh` makes this page hers and the
  older one gets `replaced`. One without `fresh` from a page that is no longer hers gets `replaced` itself.
- A `fresh` page of somebody who was `reading` or `asking` finds them `paused`: a new page has no sound that may play yet and no
  open microphone. A `fresh` page of somebody at the night's end (`ended`) finds them at the `door`, which is the club's page. A page that only lost its connection finds
  everything as it was, and sends `at` again.
- **Twelve people** can be in one club, the inviter among them. Whoever has once come in is one of them until they have had no page open for a day; then
  somebody new may have the place. Their line, their name and their secret stay, and when they come back they have a place again if one is free, else
  they stand at the door and `come_in` brings `full`. Who has only chosen a language has no place, for one person may open the link in two browsers; but no
  more than 48 can do that in a day.
- `line` with `pause`, `ask`, `discuss` and `join` is the line marked on her screen at the press; it is checked as in `at`, and what does not pass is ignored.

## Server to page

| `t` | With it | When |
|---|---|---|
| `who` | `secret` | this browser has just become a person. The page keeps it for this club and sends it in every `hello` |
| `state` | below | after `hello`, and to every page of the club after every change that shows on it |
| `ok`, `sorry` | `n` | the answer to a press |
| `pass` | `n`, `room`, `name`, `url`, `token` | the answer to `pass` |
| `cards` | below, "The cards" | after `cards`, and after every change of hers |
| `replaced` | | a newer page is hers. This one shows the door, closes its call, and never connects by itself again |
| `no_club` | | no club has this link; also told to whoever stands at the door of a club that is over because its last one has left |
| `full` | | before the `sorry` to `language` or `come_in`: twelve people have been in this club, and nobody new can come in |
| `here` | | whenever nothing else has been sent for 10 seconds |

`state` is always whole; a page draws what it says and remembers nothing older, but who the people were whom it has seen (see "The club's room"):

```json
{"t": "state",
 "languages": {"ready": ["en", "kn"], "not_yet": ["mr", "hi"]},
 "club": {"name": "...", "kind": "together", "hour": null, "inviter": {"id": 1, "name": "...", "colour": 0}},
 "you": {"id": 2, "name": "", "language": "kn", "colour": 1, "inviter": false, "place": "room", "line": 252, "ask": null, "in_book": false},
 "inside": true,
 "people": [{"id": 1, "name": "...", "colour": 0, "inviter": true, "language": "en", "place": "reading", "line": 260}],
 "count": {"by": 1, "left_ms": 4200},
 "stirred": "5c0e9f1a",
 "night": {"number": 1, "called": null, "waits": false},
 "enough": false,
 "discussion": {"number": 8812734551, "line": 266, "by": 1, "open_ms": 41000, "invited_ms": 0},
 "may_discuss": false,
 "over": null,
 "all_here": false,
 "speaks_up": true,
 "svaram_spent": false,
 "cards": {"has": false, "today": false}}
```

- `club.hour`: see "Starting a club, and coming in"; a page that stays open lets it go when `left_ms` is over.
- `you` is null until a language is chosen. `you.ask` is the number of the newest press on "Ask a question" while the
  place is `asking`, else null. It is random: a number that was counted up would tell her how often the others have asked.
- `inside`: somebody else is in the club's room. It is what the door needs, and all that the door gets: at the door `people` is empty.
- `people`: the others who are in the room, reading, paused or at the night's end, never those at the door. Their place is `room`, `reading`,
  `paused` or `ended`; who has ended stands at the last line. `language`: the one they read in, or null.
- `night`: which night the club is in for her; null at the door and at an open evening. In the `room`: that of her own line if she is in the middle of the book (`you.in_book`), else the first that somebody in the room has not finished,
  or the newest. With the book: the night of her line. `called`: what its part is called, in her language; null for Night One, whose name the page has itself. `waits`: true where the room is in a night that she has
  finished though a later one is here, because somebody there has not: "Not everybody is at Milestone One yet." It says nothing of who. It is told anew when somebody comes or goes, also while the count runs: what counts is who is
  there when it is over.
- `you.line` is her place in `night`: her line where it stands in it; else, in the middle of it, her furthest line; else its first. The `line` of `people` is kept within the same night: whoever stands before it is at its first line, whoever
  stands behind it at its last. To who has the book open, somebody who is with the book in a later night is told of as `ended`, just as somebody who has finished hers; to who stands in the room their place stays `reading` or `paused`.
- `you.in_book`: she has begun the book and not finished it, so "And then?" may lead her there from the room.
- `discussion` is null unless one is open and she is in the room, reading or paused. `line` is how far it goes (it changes as people come and go), told to nobody further than the end of the newest night that they may open, `by` who asked for it, `open_ms` for how
  long it has been open. Who is in the room is in it. `invited_ms` is what is left of an invitation to her: 0 when she has put it away, when its 30
  seconds are over, when she was asking Svaram as it opened, and in the room.
- `may_discuss`: somebody else of the club has a page open, and she (while she reads) or somebody in the room (while she is there) has begun the book,
  and the calls have not had their most of the day.
- `over`: why the discussion ended that she was in when it ended: `one_left`, `nobody_came`, `quiet` or `too_long`. Null once she has left the
  room, when a new one opens, and after two minutes.
- `all_here`: she is in the room, and so is everybody who has a place in the club; only then may a page say "all".
- `speaks_up`: whether Svaram puts a wrong fact right by itself where somebody says it in the reader's own language (`--only-when-asked-in`). When false, it speaks in a
  talk only when it is asked, and no screen may promise more.
- `svaram_spent`: the rupees of Svaram for this club's talks, or for the day, are used up ("What can be used up"): it neither speaks up nor answers in a talk today, and no
  screen may promise either. The server looks at every `state`, so a page learns of it at the next change, and after a minute at the latest.
- `cards.has`: she has finished the night, and has cards. `cards.today`: one of them at least comes today, and has not been pressed yet. No page of anybody else is told either.
- `count` is null unless one runs and she is in the room.
- `stirred` is null unless she is in the room. It is a random word that becomes another one whenever somebody in the room presses something
  or comes in: a page that had let its call go comes back to it, and hears whoever has just pressed "Talk".
- `enough`: the calls have had their most of the day (see "A call that nobody uses"). The page closes its microphone, wants no call, and says so where the
  button for talking was. The book reads on.
- An empty name is sent empty. Each page writes "Guest" in its own reader's language.
- Whoever has had no open page for 30 seconds is taken from the `room` to the `door`; whoever is reading or paused keeps their
  place, and is left out of `people` after 2 minutes.

### A line that dies without a word

After a change of network or a sleep a socket may look open for minutes while nothing passes any more. So the server says something at least
every 10 seconds, and a page that has heard nothing for 25 connects anew. When the browser says that the network is back, or that the page is
seen again, the page asks with `here`, and connects anew if no answer comes within 3 seconds. The server lets go of a line that does not answer
its pings after 15 seconds at most, and leaves the person in the room for another 30, so that a page has noticed before she is taken to the door.

## A discussion

- It opens with `discuss`. **Its line is the furthest line of whoever of those in it is least far**, written anew in the same change in which somebody comes or goes: nobody there is
  told what they have not reached. It goes over from one night into the next by itself: at 354 the talk is about Night One, whoever else in it has come further. Svaram looks at it once more just before it speaks: a fact that a later line settles is let go, and in the place of an answer it says "Not everybody here has come that
  far yet.", as it does wherever others in the talk are further than it goes (`held`). Every microphone in the room is closed when it opens: a page closes its own when `discussion` appears, and Svaram hears only tracks that
  carry the discussion's number.
- Whoever reads or is paused then is invited for 30 seconds. Who is invited, and what they do about it, is told to nobody else.
- It ends when one person is left who was not alone from the beginning (`one_left`), two minutes after it opened if nobody came (`nobody_came`), when nobody has
  pressed or spoken for so long that the room comes to rest (`quiet`), and 60 minutes after the last press at the latest, or when the calls have had their most of the
  day (`too_long`). Then the room is the open room.
- A discussion that is open when the server starts goes on if its people come back within the 30 seconds that everybody has.
## One person on two roads

`/` is somebody's own book, also for who is in a club; `/c/<link>` is the club. **One row of `people` walks both.** Whoever has read alone and comes into a club takes the row along
(`Store.move_to_club`): place, furthest line, questions, cards, the secret of the browser, and what was used up today. The club of one stays behind without anybody in it (`people.home`): by its
link the own room at `/` is named, and what is asked and talked there is counted for it, and for the club too. Whoever came into a club first gets such a home when `/` is opened.

- Which road a page comes by is said by its hello (`alone`, `evening`, or a `link`), never by the store. Whose own book it is at `/` is found by the secret.
- **One page at a time on both roads together:** the older one gets `replaced`. A page that comes by the other road than the last finds her at `door`: her line and her furthest line stay, being in the
  middle of the book does not, and what she asked until then is another pause's (`people.own_road`).
- While she is on `/` the others see her as not here: not in `people`, not invited, not counted for who may talk.
- A question is told what stands up to her furthest line at `/`, and up to the line being read to her in the club.
- **"Start the book" begins at ONE line for all in the room,** in the night of the room (`state.night`): that of whoever is least far of those in the middle of that night. Who has finished it, and who has not begun it, are left out; with
  nobody in the middle it begins at its first line. Nobody's `furthest` goes back. `at` takes only lines of that night, and `ended` its last one.
- **The cards at its end are those of the night that was read,** by the same rules as at `/`.

## Starting a club, and coming in

The page of `/club` also starts a club. Nothing is written before the last press.

`visit` has four things more: `shelf`, see "The shelf of clubs"; `"clubs": true`, for this server starts clubs; `"club": null`, or `{"name": "...", "ours": null}` of the club in which she is already, and then she can start none here; `"india": {"weekday": 4, "half_hours": 42}`: today in
India, 0 for Monday, and how many half hours of it are over, for the days and hours that can be chosen.

| `t` | With it | From | What the server does |
|---|---|---|---|
| `start_club` | `n`, `code`, `kind`: `"together"` or `"apart"`, `name`, `her`: `{name, colour}`, `friends`: `[{name, colour}]`, `hour`: `{days, half_hour}` or null | `visit` | makes the club, in one change: she is its inviter, by her own row if she has one; each of `friends` (none to eleven) is a row that waits at the door under its name and figure. Answers with `who`, if she was nobody yet, then `started` with `link`, then `ok`. `sorry` with `why`: `"clubs"` (nobody new can begin from that address now: the top of new people), `"in_club"`, `"hour"` (it is over meanwhile), `"name"` (her own first name, or the club's, has nothing to see in it) |
| `be` | `n`, `code`, `who`?, `name`?, `colour`?, `own`? | the club's address, from a browser that is nobody there yet | "This is me" at the door. `who`: the number of a name that waits: this browser has it from now on. Without it: somebody else, with `name` and `colour`. `own`: the secret of `/`, only if she has said that it was she who read here: then her own row comes, takes that name and figure, and the row that waited goes. Answers with `who`, unless `own` was given, then `state`. `sorry` with `why`: `"taken"`, `"full"`, `"in_club"` |
| `set_hour` | `n`, `days`, `half_hour`, or neither for no day | `door`, from who started the club | keeps it, tells everybody |
| `let_in_again` | `n`, `person` | `door`, from who started the club | frees a name: the row loses its browser and waits at the door again. Place and the night's cards stay; **what that person asked, and the cards of it, are deleted in the same change**, so that nobody who takes the name reads them. So is their place in every other book, and the first one is open |

- `colour` is a figure, 0 to 11, one for each in a club; it stays for good and does not go by the order of coming. One that is taken meanwhile becomes the next free one. The same first name may stand twice.
- A name that she gave holds one of the twelve places for good, before anybody has come under it and however long they stay away; so does she who started the club. `language` and
  `come_in` with a `name`, from somebody unknown, stay for a club that the command has made.
- **`start_club` twice:** the same name and kind from the same person within ten minutes is the press before, whose answer was lost: it gives the same `link` again and makes nothing.
  A friend's name with nothing to see in it is left out. Whoever is nobody yet counts among the new people of that address; too many of them is `why` `"clubs"` too.
- **`be` with `own`:** a secret that nobody has is no secret: she is somebody new, and gets `who`. The secret of somebody of this very club: she is who she was, and nothing changes.
- **A freed name** (`let_in_again`) that somebody takes who brings a row of their own: the freed row is not deleted, for it has a place and the night's cards. It stands apart from then
  on, in a club of one that no browser opens. A row that only waited, under which nobody ever came, goes.
- **The invitation** is the page's own work: a sentence with the first name of who invites and the club's name, and the club's address `/c/<link>`; never the address the page itself stands at, never a secret, nobody else's name.

`club.kind` is `together` or `apart`. `club.hour` is null when no day is set or its evening is over, else as below; `days`: how many days from today in India; `of_day`: the hour from 0 to 23. For three hours after it
`meeting` is true, and `left_ms` is what is left of them; before that `left_ms` is what is left until it.

```json
{"meeting": false, "days": 2, "weekday": 6, "of_day": 20, "minute": 0, "left_ms": 169200000}
```

At the door two things more stand in `state`:

- `door`, for whoever is nobody here yet: `{"names": [{"id": 5, "name": "Meera", "colour": 1, "taken": false}], "free": [2, 4], "full": false}`: the names that were given, whether a browser has each, and the figures that are free. Else null.
- `page`, for whoever is somebody here and stands at the `door`: `{"people": [{"id": 5, "name": "Meera", "colour": 1, "inviter": false, "in": true, "here": true, "far": "ahead", "night": 1, "line": 300}], "mine": "begun", "night": 1, "begins": null}`. All the others of the club. `in`: a browser has this
  name. `here`: in the room or with the book of the club open. `far`: `finished`, `not_begun`, `ahead`, `behind` or `beside`, measured by the furthest lines, from where the reader stands. `mine`: `finished`, `not_begun` or `begun`. Else null.
  `night`, beside `people`: the night in which the reader stands by her furthest line (at 354 it is Night One, at 355 Night Two), and `mine` is said of that one. `begins`: the number of the night that she may begin and has not begun, or null: the
  press to her own book says "On to Milestone Two" then. Each of `people` has the same `night`, for themselves, and `far` is said of it: `finished` and `not_begun` are of THEIR night, `ahead`, `behind` and `beside` compare the furthest lines, also from
  one night to the other. To a reader who has not finished Night One everybody who is further on is `finished`, `night` 1. `you.line` is her place in the `night` of `page` here, found in the same way.
  Each of `people` also has `line`: their furthest line, kept within the READER's night, for their dot on the bar. No day comes with `page`: for the days and hours that she who started it can choose there,
  the page reckons today in India from the phone's own clock; an hour that is over is refused by the server all the same.

**Apart** (`club.kind`): each reads at `/` when it suits, and they meet to talk. There is no `start`. "Go to the talk" is `come_in`; the talk opens by itself when the second one has come, if one of those in the room has begun the book: once
for each visit of a page, and after a talk has ended by `discuss`. While somebody is alone in the room no pass is given for its call. `may_discuss` is true there only when somebody else is
in the room too: whoever only looks at the club's page is nobody to talk with yet.

## Letters: a club that reads apart and writes

`club.kind` in `state` is the word of `way_of(club)` (`server/ways.py`): `together`, `apart`, `letters` or `evening`. A club of the way `letters` has **no day, no hour and no room**: each reads at `/`,
and after a night they write a few lines to each other, which each reads in their own language with the writer's own words under them. `start_club` takes `kind: "letters"` and makes it with `hour` null
whatever is sent; `set_hour` and `come_in` are refused there; no call is opened and no worker sent. Everybody stands at the `door` of such a club, which is its page.

**The wall.** `server/letters_kept.py` is the only file that reads or writes the tables `letters`, `letter_words`, `letters_seen`. A letter, its words, its length, its number and its time are told
only to somebody whose `people.club` is the letter's club NOW and whose `furthest` stands at that night's last line; it is asked anew at every telling, not only at the hello. Whoever has not
finished is told WHO has written, and that something is new, and nothing else. A guest at the door is told nothing of letters. Words stand in no log, no ledger row and no error.

### On the club's page

`state.page` has, for a club of the way `letters`, one thing more, and each of its `people` says `language`:

```json
"nights": [{"night": 1, "open": false, "new": true, "you": false,
            "wrote": [{"name": "Meera", "colour": 1}, {"name": "Nikhil", "colour": 3}]}]
```

One row for each night after which somebody has written, the first night first (without a letter the list is empty). **The letters after each night are a part of their own.** The row of Night Two stands there only for a reader who has
finished Night One: nobody else is told that there are any, and no light burns for them. `wrote`: who has written and not taken back, each once, in the order of their first
letter, with name and figure as at the sending; the reader herself is not among them: `you` says whether she has one there. `open`: she has finished that night, so `letters` will be answered.
`new`: one has come after that night from somebody else since she last had this page; being told this `state.page` puts it out (`letters_seen`), also while they are closed for her. One number a person and club is kept of what she has seen: a letter after Night Two that was written before
a later one after Night One which she has seen does not stand as new when she comes to the end of Night One.

### Page to server

| `t` | With it | From | What the server does |
|---|---|---|---|
| `letters` | `n`, `night` | the page of a club that writes, by somebody who has finished that night | answers `ok`, then tells this page `letters`, and again whenever one of them changes, until the page says `letters_shut` or is gone. What is not in her language yet is asked for now (see "Into her language"). `sorry` with `why` `"not_finished"`; without a `why` for a night that she may not open yet, as for one that does not exist, here and at `send_letter` |
| `letters_shut` | | the same | the page no longer shows them; nothing more of them is told to it |
| `send_letter` | `n`, `night`, `typed`, `words` | the same | keeps it, answers `ok`, tells every open page of the club. `typed` is a random number of the page's: the same `typed` from the same person again is the same letter, kept once, and answered `ok` again. `sorry` with `why`: `"not_finished"`; `"day"` (her twenty of today are used, those after every night and those taken back counted); `"nothing"` (nothing to see in it after the cleaning); `"long"` (more than 500 after the cleaning) |
| `take_back` | `n`, `letter` | the same; only its writer | its `words` are emptied and its other languages deleted in one change; every open page is told at once. `sorry` if it is not hers |
| `leave_club` | `n` | the `door` of a club of any way | she leaves: see "Leaving a club" |

**The cleaning** (`server/letters_kept.py`, one function): line breaks, emoji with their mark U+FE0F, the tag marks of flags and the joiners of `book/names.py` stay; what is unseen, and what turns the
text round, goes; the ends are trimmed. It is counted in code points, as Python counts, and the page counts the same way.
**Her language:** that of her page, unless the letter has letters of another Indian script that can be chosen and none of her own: then that one. Latin letters decide nothing.

### Server to page

```json
{"t": "letters", "night": 1, "today": {"left": 19},
 "readers": [{"name": "Meera", "colour": 1, "language": "kn"}],
 "letters": [
  {"number": 5510238847, "name": "Meera", "colour": 1, "you": false, "words": "My mother was just like this too.", "written": "kn",
   "own": {"language": "kn", "words": "ನನ್ನ ಅಮ್ಮನೂ ಹೀಗೆಯೇ ಇದ್ದರು."}, "comes": false},
  {"number": 7120045518, "name": "Asha", "colour": 0, "you": true, "words": "I would have been too shy as well.", "written": "en", "own": null, "comes": false}]}
```

- The newest 60 letters of the night that were not taken back, the oldest of them first. `you`: she wrote it and is in the club: only then `take_back` is hers.
- `words`: the letter in HER language if it is there, else as its writer wrote it. `written`: the language its writer wrote it in: where that is not hers and `own` is null, `words` are the
  writer's own, for now or for good. `own`: what the writer wrote and in which language, when `words` is another language's; null when `words` are the
  writer's own. `comes`: `words` are the writer's own for now, and her language may still come (a try is under way or left for today); false when it will not come today (three tries, or the money
  for it has ended). **A letter is never empty, never held back and never an error.**
- `readers`: everybody else of the club with a browser, as they are now, each with the language in which they will read what she writes: for "Meera and Nikhil will read it in Kannada." It is the one that they read in, or hers where no letter is put from hers into that one ("Into her language"). `today.left`: how many she can still send today.
- It is told whole each time; a page that has them open is told again when one is sent, taken back or has come in her language.

**The light at Club.** `reader` (the page at `/`) says `"club_light": true` when somebody else of her club has written since she last had the club's page, after a night whose row she is shown there, else false; an open page at `/` is told
`{"t": "club_light", "on": true}` when that changes. It is the ONE thing that a page at `/` is told of a club, and it holds no name and no number.

### Into her language

A letter is sent when it stands in the store: no "Send" waits for a language. At the sending it is asked for in every language that somebody else of the club with a browser reads in (not the
writer's, at most those of `Night.ready()`); another is asked for when somebody first opens the letters in it. **Only for a pair of languages that stands on the list `PAIRS` of `worker/letter.py`, whose letters were
measured:** for any other nothing is asked, `comes` is false, and the letter stands there in its writer's own words; none goes through a third language. Whoever made the asking pays: at "Send" the writer and her club, later that reader and the club.

- The road is `worker/letters.py`, in the server's process, in the line of requests of the questions in writing, letters one a second at most. It is given the letter, the names of the story that stand
  in it and the first names of the club that stand in it (`worker/letter.py`), and nothing else of the club: no line of the book, no other letter, no question.
- A request is given up 20 seconds after it was sent. A result is looked at by code (empty or cut off; equal to what was sent; no letter of the reader's script though hers had letters; letters of a
  script that is neither the language's nor in what she wrote; a name of the story gone or one too many, in either spelling; more than twice as long as hers and 40 letters more; a line of what the model was told to do): one of these, once more,
  then the try has failed. No model checks it.
- **Tries:** three a day in India for a letter and a language; none within 10 minutes of the last asking; a failed one is tried again only when somebody who reads that language opens the letters.
  "Too many" (429), no connection and no money are no try, but set the time of the last asking too.
- Money: a letter's row in the ledger says `letters` (the person's sum of letters) and `letters_club` (the club's) beside `club`; it counts in those two and in everybody's sum of the day, never in a
  club's rupees for its talks and never in what is kept for typing. Used up: the letter is sent and read in its writer's own words.

### Leaving a club

`leave_club`, at the door of a club of any way: in one change her row goes back to a book of her own (`people.club` becomes her `home`, made if she has none; `home` null; `inviter` and `named` 0; place,
furthest line, questions and cards stay hers). A club that is on the shelf goes off it when the one who started it leaves. Her letters stay the club's, with her name and figure, and are nobody's `You` any more (`letters.person` null). A name she had been given waits at the door
again, as a new row. If she had started the club, whoever of those in it came first is its inviter now; if nobody with a browser is left, the club is over (`clubs.empty_at`) and its link opens nothing.
Her page is told `{"t": "left"}` and goes to `/`; the pages of the others are told their `state` anew. A `hello` at a club's address with the secret of somebody who is not in
that club any more is answered `left` too: the phone forgets the club, and the secret, which is that of her own book, stays. The same happens to the letters of somebody whose name is freed (`let_in_again`).

### A page that was made by other files

At its start the server makes one word of all files under `page/` (`server/made.py`) and writes it into each page it hands out (`<html lang="en" data-made="...">`). Beside it stand the languages that may be chosen (`server/offered.py`): `data-languages` on this very page,
`data-clubs`, `data-talks` and `data-evenings` in the places to which a press may lead, each like `en,kn`. A page knows them before it has a line, and draws no press that leads where its reader's language is not spoken. Where the server was started with `--help-site` the address of the help stands there too, as `data-help` (`server/help_site.py`, `page/js/help.js`); without it nothing of help stands in any page. **The first thing every
connection is told, before any hello is answered, is `{"t": "made", "word": "..."}`.** A page that was made with another word loads itself anew, once for one word, and not while the book sounds, a
call is open or words stand in a field.

## The shelf of clubs

At `/club`, for whoever knows nobody to read with: clubs that anybody may find, one to be asked for in free words, and a club of one's own that others can find. **A club is open from its start, or never.** One that was
started by invitation never comes onto the shelf, by nobody and for ever: people gave their names and wrote letters in it among people they know.

`clubs.door` (`server/doors.py`, the one place that says what each word means):

| `door` | On the shelf | Whoever has the address | Who started it can make it |
|---|---|---|---|
| `invited` | never | comes in as "Starting a club, and coming in" says | nothing else |
| `open` | yes | comes in at a door without names | `off`, `shut` |
| `off` | no | comes in at a door without names | `open`, but only the one who made the club; `shut` |
| `shut` | no | nobody new comes in | `off` |
| `ours` | yes: one of the app's own, made by a command, with nobody who started it | comes in at a door without names | nothing: there is nobody |

A full club stands on the shelf no more, and stands there again when a place is free. When the one who started it leaves, `open` becomes `off`, and `shut` stays. A club that everybody has left is over, but not one of the app's own.

### What is told of a club there

`visit` has it as `shelf`, and the message `clubs` holds the same, told to this one page whenever what it was told last is not so any more and one of its presses shows that:

```json
{"clubs": [{"id": "pXk3v0aTq1M", "name": "Slow readers", "kind": "letters", "languages": ["en"], "night": 1, "about": "No hurry. A few lines...", "ours": "slow", "empty": true}],
 "examples": {"en": ["Somebody to write to, without a fixed hour"], "kn": ["..."]}, "asks": true}
```

- **Nothing else of it, in no message to `/club`:** no name of anybody who reads there, no number of them, no letter, not the address. `id` is a random word that the server holds in memory; after its next start every club has another.
- `languages`: those its readers read in; of a club in which nobody is yet, those it was made for, or for the app's own that is for every language each that is let into clubs. `night`: the first that not everybody in it has finished, by their furthest lines; the first where nobody is. `about`: its starter's sentence, 80 letters at most, or null.
- `ours`: null, or for one of the app's own a word (`server/ours.py`). **The page shows such a club under the name and the sentence that `page/words` has for that word, in the language that is read there,** wherever it is shown; `name` and `about` are what lies in the store. What somebody wrote who started a club stays as it was written. `state.club` has `ours` too, and so has `visit.club`.
- `empty`: whether nobody is in it at this moment, which can be so of one of the app's own alone: nobody has come yet, or everybody has left. Yes or no, and never how many. The page says it in words. **No model and no vector is given it.**
- `examples`: what can be asked, to press; each stands there only while the club of the app's own that it brings does. `asks`: whether the shelf can be asked now.
- Those that readers started come first, the newest of them first; then the app's own. Whoever is in a club already is told an empty shelf: a person is in one club.

| `t` | With it | What the server does |
|---|---|---|
| `come_along` | `n`, `club`: its `id` | answers `ok` with `link`, the club's address, and only this does. `sorry` with `why`: `"gone"` (it does not stand there any more, or is full; `clubs` comes before it), `"in_club"` |
| `ask_clubs` | `n`, `q`, `code`, `text` | as `ask_shelf` in "Asking the shelf", over the clubs: `ok`, and later `clubs_found`. The rupees and the tops are the same ones: one sum for asking, of books or of clubs |
| `hear_shelf` | `n`, `code` | as there; the words of the recording go into the field |

```json
{"t": "clubs_found", "q": 81722, "how": "found", "clubs": [{"id": "pXk3v0aTq1M", "why": "..."}]}
```

- `how` as in `shelf_found`. **A club in it always stands on the shelf at that moment**, and the page draws it by its `id` from what it was told; `clubs` comes before it where the page was told less. `why`: 90 letters at most, in her language, and no more than the row says; or the row's own sentence, or null where it has none.
- What a club is found by is its row alone. Its vector is made when it comes onto the shelf, and for all that stand there when the server starts; it is held in memory, and goes when the club goes.

### Starting one that anybody may find

`start_club` with `"open": true` and `about` (a sentence, or null), from the same screen. It has no `friends`: nobody waits by name in such a club. **Its name and its sentence pass the guard before anything is written** (`worker/guard.py`): code looks for an address, a mail and a
telephone number, then a model is asked whether it insults, asks for money, speaks of a body or of love-making, or names somebody in full. `sorry` with `why`: `"words"` (it cannot stand there; `which` says of which it is said, `"name"`, `"about"`, or `"her"`, her own first name), `"wait"` (the guard has not answered; pressed again
in a minute it may have), `"day"` (the rupees for it are used up today). What has passed once is not looked at again, and neither the name nor the sentence of a club can be changed after its start.

`set_door` | `n`, `door` | from `door`, by whoever started a club with a `door` of the table | sets it. The one it has already: `ok`.

- `state.club.door` is the word, and `state.club.about` the sentence, to everybody who has the address. **Whoever is nobody yet in a club that is not `invited` is told no name:** `club.inviter` is null, and `door.names` empty. `door.shut`: nobody new comes in; `be` is then `sorry` with `why` `"shut"`.
- **A first name under which somebody comes into a club that is not `invited`, or starts an open one, is looked at by code alone** (`worker/contact.py`): with an address, a mail or a telephone number in it `be` is `sorry` with `why` `"words"`. No model is asked about a name, so an insult is not seen.
- `state.club.inviter` is null to everybody in a club of the app's own.
- `state.page.doors`: what whoever started it can make of it now, in the order in which it is offered, like `["off", "shut"]`; null for everybody else, and in a club that is `invited`.
- `language` and `come_in` from somebody unknown, and `let_in_again`, are refused in every club that is not `invited`: they would make a guest, or a name that waits.

### Letters there

In a club that is not `invited`, a letter is looked at by the same guard before it is written into the store, so before anybody else can be told of it: `send_letter` is answered after that. `sorry` with `why` `"words"` or `"wait"`, and her words stay in the field. Such a look is
paid from the sums of asking the shelf. **In a club by invitation no letter goes to the guard.**

### Taking somebody out

`take_out` | `n`, `person` | `door`, from whoever started a club of any way | what "Leaving a club" does, by that press, wherever the person is: at the door, in the room or with the book. Their letters stay, with their name and figure. No name of theirs waits at the door again. Their page is told `left`.
Never oneself, and in a club of the app's own nobody can. They still have the address: while the club lets anybody in, they can come again.

## The shelf

The books that the app means to read, on one shelf at `/`: `book/shelf.json`. It is the same for everybody. Nothing of it is told in `reader`, a club's page has none of it, and nothing that anybody does there is written into the store.

**A book can be read** when everything of its first part is here, in English and in Kannada: what "Night Two is here" asks for above. A language that is offered beside these (`--languages`, `server/limits.py`) is asked of by itself:
a book, a milestone or the open evening that lacks something in it is not here for whoever reads it, in `books`, `nights`, `visit` and at every address with its code, and is as it was for all others. Whoever changes to it inside such a
milestone stands at the end of the last one that is here, and finds her place again in the other language. One function says so (`book/shelf.py`, `can_be_read`), and the address, the asking and Svaram's sheet all go by it.
Every other book is not here yet, and nobody can say when.

`/shelf/<language>.json`, asked for once in a visit, when somebody opens the shelf, or when a card of a book that is not open needs that one's name:

```json
{"books": [{"id": "shyamchi_aai", "name": "Shyam\u2019s Mother", "writer": "Sane Guruji", "years": "1899 to 1950", "language": "Marathi", "says": "...", "nights": 2},
           {"id": "godaan", "name": "Godaan", "writer": "Premchand", "years": "1880 to 1936", "language": "Hindi", "says": "...", "nights": null}],
 "examples": ["A love story with a ghost in it", "..."], "asks": true}
```

- In the order of the shelf; the first is the one that the app began with. `language`: the one it was written in, by its name in the reader's language. `says`: one sentence of what it is. `nights`: how many of its nights are here; null for a book that is not.
- `comes_from`, of a book whose row has it and of no other: where the app has this book from, as `{"short": "...", "says": ["...", "..."]}`: `short` stands on the press of its first screen that opens the rest. The page has no words of its own for it.
- `examples`: requests to press, three at most. Each was written for a book of its own, and stands there only while that book can be read here. `asks`: whether the shelf can be asked now; false without a key, or when the day's rupees are used up: then there is no field.
- What makes a book free, where its text stands and what a request is held against (`moods`) is in the file and in no message.

### Asking the shelf

By anybody at `/`, also by who is nobody yet, from wherever she is; she is made a person by none of it.

| `t` | With it | What the server does |
|---|---|---|
| `ask_shelf` | `n`, `q`, `code`, `text` | `text`: 300 letters at most, in any language; `code`: the one she reads in; `q`: a random number of the page's. Answers `ok`, and later tells this one page `shelf_found`. The same words from the same address within a minute are asked and paid once. `sorry` with `why`: `"all"` (hers, her address's or everybody's rupees for it are used up today), `"busy"` (too many stand in line). A newer one of the same page takes the place of the one that is under way: that one ends, and nothing is told of it |
| `hear_shelf` | `n`, `code` | she is about to speak. Answers `ok` with `word`, for ONE recording. `sorry` as above |

```json
{"t": "shelf_found", "q": 81722, "how": "found", "books": [{"id": "hungry_stones", "why": "..."}]}
```

- `how`: `found`, with one book to three, the best first; `none`: nothing on the shelf suits; `over`: the rupees came to their end on the way; `failed`: no answer came. `books` is empty but for `found`.
- **What an example asks brings its own book first,** by code and whatever the model has put first or left out, with the sentence that was written for it or the row's own.
- `near`, only with `found` and only where none of `books` can be read here: the `id` of the book that lies nearest to what was asked among those that can. It is known already from the order in which the five were taken: no request is
  sent for it and no model says anything of it. The page shows it first, with its row's own sentence, under words that say what it is; a page that was made before shows what it showed. Never with `none`: where nothing suits, no book is named.
- **A book in it is always one of the shelf's:** the page draws it by its `id`, never by words that a model wrote. `why`: 90 letters at most, in her language; it says no more than the book's own row does, or it is the row's own sentence.
- The recording: what the phone gives, twelve seconds and 1 MB at most, posted to `/shelf/heard/<word>` as the body itself, no form, with the phone's own `Content-Type` (`audio/webm`, `audio/mp4`, `audio/ogg`, `audio/aac`, `audio/wav`). Answers `{"text": "..."}`, empty where nothing was heard; 404 for a word that is not known, or was used; 413 for a longer one; 415 for what is no sound; 503 when no words came, or a newer asking took its place. The words go into her field, and are asked like typed ones.
- **Kept nowhere:** not in the store, in no log and no error, and in the ledger only what it cost, as `shelf`. The words of the last minute are held in memory, by their address's mark.
- What it may cost in a day: `--rupees-for-shelf-a-person`, `--rupees-for-shelf-an-address`, `--rupees-for-shelf` (`server/limits.py`). Who is nobody yet has what one person has, by her address. It counts in everybody's sum of the day, and in nobody's own sum for asking Svaram.

## The open evening

`/club` is for whoever has nobody to read with, and for whoever starts a club. "Join now" opens **an evening of the visitor's own**, with Leela, Arun and Dev, **whom the app
plays**. No two visitors ever meet: an evening has one visitor, its link opens nothing, and no secret of it is given to anybody. Its page is known by
the visitor's own secret, the one of `/`, which stands in the hello and in no address.

**In the store** an evening is a club of the kind `evening`; `made_by` is the visitor's own row, the one of `/`. In it stand a row of `people` for this visit alone and three
that are `played` (1 Leela, 2 Arun, 3 Dev), all in her language. The visit's row begins before the line from which the evening reads, and has the night's last line
as its `furthest`: so its talk goes as far as the night, and her own row, her place and her own furthest line do not move. "Join now" writes all of it in ONE change
(`server/evenings.py`), and sets a whole visit aside in the same: Rs 1.50 and 6 minutes, whatever stands in it so far counted. What was not used is given back when the evening is over (`clubs.over_at`).

**A played row counts where a page draws who is here, and nowhere else:** not for who may talk, not for "somebody else has come", not for the twelve, not for a call. In the store
its place stays `door`; in `state` it stands where the visitor stands.

### Page to server, and what comes back

| `t` | With it | From | What the server does |
|---|---|---|---|
| `hello` | `n`, `evening`: true, `page`, `fresh`, `secret`? | first message of every connection of `/club` | answers with `visit`, or with `state` if her evening of today is open and she is in it. A page that has only lost its line finds the night's end again too |
| `join_now` | `n`, `code` | `visit` | hers that is open: leads back to where she was. Else a new one, and the count begins for her. Who is nobody yet becomes a person: `who`. `sorry` with `why` `"evening"`: none can be begun now, for whichever reason |
| `at`, `pause`, `stir`, `pass`, `here`, `call_svaram` | as in a club | as in a club | the same; a `pass` only while the talk is open. There is no `ask`, no `discuss`, no `start`, no `wait` |
| `go_on` | `n` | `paused` | back to the book |
| `ended` | `n` | `reading`, at the last line | to `room`, and the talk is open, in one change. Her microphone is closed. If a top was reached meanwhile: to the night's end at once |
| `enough` | `n` | `room`, while the talk is open | "And then?": the evening is over. To `ended` |
| `leave` | `n` | anywhere | from the talk as `enough`, and then to the first screen; from before it to the first screen, and the evening stays open |

`{"t": "visit", "languages": ["en", "kn"], "you": {"language": "en"}, "open": false, "over": false}`: `you` is null for nobody yet; `open`: hers of today is open, and "Join now" leads
back; `over`: no evening can be begun today, for her or for anybody.

`state` is the one of a club, with one thing more: `"evening": {"turn": 2, "why": null, "finished": false}`. `turn`: how many of the turns are over. `why`, at the night's end: `"top"` if a top was
reached on the way, else null. `finished`: whether her own row, the one of `/`, has come to the end of Night One: only then may the evening's end say that she reached it. Else she has heard its end, and her own place has not moved. Of each of `people` it says `played`: 0, or which of the three; the page has their names in its own words. `may_discuss` is false, and `discussion.by` is hers.

- **It is over** by `enough`, by `leave` from the talk, when she has had no page open for 30 seconds in the talk, 90 seconds after the last word or press (a turn counts as
  a word), at a top, and 60 minutes after it began. In ONE change the talk ends, her place becomes `ended`, `over_at` is written, and **her own row gets the night's three
  cards**, if she has none: `Cards.evening_is_over`, the only way to them beside the night's last line.
- "Hers of today": made since five in the morning in India and not over. Evenings of an earlier day are deleted when the server starts and when a day turns, with their people and what
  was said, unless somebody has a page open in one. Her own row, her cards and the ledger stay.
- How many evenings a day one person begins, or one address, is not counted: only the minutes and the rupees end them. Whoever becomes a person by "Join now" counts among the new people of that address.

### What the three say

`/evening/<language>.json`: `{"from": 335, "turns": [{"number": 1, "who": 1, "text": "...", "sound": "/evening-sound/en/1.m4a", "seconds": 5.2}]}`. `from` is the line at which the book begins
in an evening. The turns were made once, read against the lines and kept beside the book (`book/evening.py`); nothing of them is made at a visit, and **nothing says of any of them whether it is
right**. `sound` is null where nobody has made it: then the words stand alone, for `seconds`.

The worker leads them (`worker/discussion/played.py`), with these messages beside those of "Data messages in a discussion":

| Direction | `t` | With it | When |
|---|---|---|---|
| worker to page | `turn` | `number` or null | this one begins now: the page plays its sound and shows its words. Null: none is left, and it is hers to talk |
| page to worker | `turn_began` | `number` | its first sound was heard (or its words stand there, without sound) |
| page to worker | `turn_over` | `number` | it is over |
| page to worker | `types` | `on` | true: she types a question, again every 20 seconds at most while letters come; false: the field is closed. A turn that is being said stops and is said anew, and none begins until then, or for 30 seconds after the last |

- A turn is over when the page says so, or its length and 3 seconds after it was told, whichever comes first. Then it is written into `clubs.turn`, and is never said again, not after a
  new loading nor by a new worker. "Ask Svaram" stops one: it is not over, and is said anew after the answer. So is one in whose middle she dropped out of the call.
- **From there it is a remark like a person's:** `Lead.take_turn` puts it among what was said, with that person's number, and gives back when it is decided (`Heard.decided`): Svaram has put it right, or will
  not. It is always checked, also where `--only-when-asked-in` holds for what the visitor says. The next one waits until then and until Svaram is silent, 12 seconds at most.
- No turn begins while her open microphone hears her, nor for two seconds after, nor while she asks.
- What was being said by a played one is taken out of what her microphone brings, as Svaram's own voice is.

### What a visit may use up

Four numbers in `server/limits.py`, for the server and the worker: one visit Rs 3 (`--rupees-a-visit`) and 10 minutes in calls, Svaram's counted (`--minutes-a-visit`); all visits of a day Rs 15
(`--rupees-for-visits`) and 100 minutes (`--minutes-for-visits`). They stand in the place of a club's own; the day's sums of everybody count a visit too. When its rupees are used up, what Svaram has begun to say is still heard, for 10 seconds at most. In the ledger a visit's row says `visits` beside `club`.

## Somebody who reads alone

Whoever opens `/` has the book for herself. Opening it makes nothing in the store; her first press on a way in makes her a person. In the tables she is the
inviter of a club of one (`clubs.alone`), so that a call, a question and a minute mean the same as for everybody. Nobody can come into that club, she is
asked no name, and **no message to her page speaks of a club, an hour, a line of somebody else or other people,** with one exception: `club_light`, which says that somebody of
her club has written, and holds no name and no number ("Letters").

### Two numbers

- `line`, her **place**: where the book goes on. It can go back.
- `furthest`, her **furthest line**: it never goes back, and it alone decides what a question may be told. It is read ONCE, by the server, at the press, into
  `asks.line`. Who has not begun stands at the first line that is read, with `furthest` one before it. The lines before that, the opening of the chapter, are read to nobody: the models are
  given them with the story so far, so that they understand it, but nothing proves an answer in writing that only they tell ("A question in writing").
  The night she opened last is the one in which `line` stands: everything below is about that one, and none of it leads out of it.

By ear both go with the line that is being read. **By eye** the page tells `view`: the first and the last line that stand wholly on a screen that has not
moved for one second, or at the moment of a press; and while she moves the text, once a second, where in that second and in the one before it the text has gone
by no further than a third of the height in which it is read, for that is reading, and a flick is not. For a view of `last - first + 1` lines the server does
this, and nobody else decides it:

- fewer than so many lines, or just so many, lie between `furthest` and `first`: `line` becomes `first`, and `furthest` becomes `last` if that is further;
- more lie there: she is **looking ahead**, and neither moves. The page knows the same from its own two numbers and shows "I have read this far", which
  sends `read_far` and moves both;
- a view of more than 60 lines, or one whose lines are not all of the night she has open, changes nothing.

### Where she can be

| Place | What she sees | `way` |
|---|---|---|
| `door` | the first screen; every new page of hers begins here | the one she used last |
| `reading` | the book is read to her | `ear` |
| `paused` | the book stands still; also while she types, and under an answer | `ear` |
| `text` | she reads the text herself; also while she types, and under an answer | `eye` |
| `asking` | she asks aloud. The only place with a call | either |
| `ended` | after the last line, by ear. By eye the end is simply under the text | `ear` |

### Page to server

As in "Page to server": `n`, `ok`, `sorry`, `here`, `stir`, `replaced`. `sorry` may say `why` (below).

| `t` | With it | From | What the server does |
|---|---|---|---|
| `hello` | `n`, `alone`: true, `page`, `fresh`, `secret`?, `from_club`? | first message of every connection | no `link`. Finds whose own book it is by `secret`, also somebody's of a club; a `fresh` one is taken to the `door`. `from_club`: a press on a club's page or in its room has led here: then the first book is the one she has open |
| `begin` | `n`, `code`, `way`, `book`? | nobody yet | makes the person, tells `who`; to `reading` or `text`, at the first line of that book's Night One, or of the first book's. Whoever begins with another book has not begun the first |
| `open_book` | `n`, `book` | `door` | sets which book she has open, and begins nothing: no line moves, in none of them. Ends the pause where it is another than before. `sorry` for a book that is not here |
| `language` | `n`, `code` | `door` | keeps it; the two numbers stay |
| `go_on` | `n`, `way`, `line`?, `night`?, `book`? | anywhere | the book goes on, by ear (`reading`) or by eye (`text`): "And then?", and changing over. Keeps `way`; ends the pause. `line`: the one marked on her screen, only from `reading`. `night`: another one than she has open: `line` becomes her place in it, which is `furthest` where she is inside it, else its first line ("Begin": `furthest` stays until that line is heard or shown). `sorry` for a night that is not here, or while the one before it is not finished. `book`: another one than she has open is opened first, and `night` is one of its own: straight from the shelf into it |
| `restart` | `n`, `way`, `night`?, `book`? | anywhere | "From the beginning", "Once more": `line` becomes the first of that night, or of the one she has open, then as `go_on`. `furthest` stays. `book` and `sorry` as there |
| `at` | `line` | `reading` | both numbers go along; not to a line before her place, nor out of the night she has open: 354 never runs on into 355, nor 463 into 10001: where the book goes on by itself her page sends `go_on` with the number of the next night, by eye with the first view of it that counts, by ear two seconds after `ended` |
| `view` | `first`, `last` | `text` | the rule above. No answer. At most once a second while she moves the text, and not the same twice; at once before a press and when the page is hidden or closed. Without a line the page keeps as few of them as lead to the same two numbers, and tells those first |
| `night_cards` | `n`, `night`, `book`? | `door`, `ended`, `text`, by who has finished that night of that book (left out: of the first) | answers with `night_cards`: see "What she kept". It writes nothing. Else `sorry`; also in a club and at an open evening |
| `read_far` | `n`, `first`, `last` | `text` | `line` becomes `first`, `furthest` `last` if that is further |
| `pause` | `n`, `line`? | `reading`, `asking` | to `paused`; from an `asking` by eye to `text` |
| `ended` | `n` | `reading`, at the last line of the night she has open | to `ended` |
| `ask` | `n`, `line`? | anywhere but `door` | a new row in `asks`, with `furthest` as its line; to `asking`; sends the worker. `way` stays. `sorry` with `"calls"` in a book that is asked in writing only (`typed_only`): then no row is written and no room is made |
| `pass` | `n`, `room`: `"own"` | `asking` only | as in a club. `sorry` as at `ask` |
| `typed` | `n`, `q`, `text` | `paused`, `text`, `ended`, `asking` | see "A question in writing". From `asking` she goes to `paused` or `text` |
| `leave` | `n` | anywhere but `door` | to `door` |

`why`: `"talk"`: talking is over for today; `"calls"`: talking does not work right now; `"all"`: no more questions today; `"busy"`: too many questions in writing at
this moment; `"people"`: too many new people from there in this minute; `"people_today"`: in this day. Without `why`: it cannot be done from here.

### Server to page

```json
{"t": "reader", "languages": ["en", "kn"],
 "you": {"language": "kn", "way": "ear", "place": "paused", "book": "shyamchi_aai", "line": 260, "furthest": 262, "finished": false, "ask": null},
 "books": [{"id": "shyamchi_aai", "stage": "inside"}, {"id": "hungry_stones", "stage": "not_begun"}],
 "nights": [{"number": 1, "stage": "inside", "first": 252, "line": 260, "minutes": 7, "left": 6, "called": null}],
 "goes_on": true, "over": null, "cards": {"has": false, "today": false}, "club_light": false}
```

- In the place of `state`, whole, after `hello` and after every change that shows. `you` is null until she is a person; `ask` as in `state`.
- `over`: null; `"talk"`: today she can only type; `"all"`: today she can ask nothing more. It never says who used it up. The book goes on in any case.
- `you.book`: the book she has open. `line`, `furthest`, `finished` and `nights` are of that one. Who has not begun it stands at its first line, with `furthest` one before it.
- `you.typed_only`: true while the open book is one that is asked in writing only in the language she reads in (`--only-typed-in hi:koti_chennaya`), and not there at all in any other book and language. Every press that asks the book then opens the
  field at once, and the page says nothing of a microphone: none is missing, and nothing is wrong. A page that does not know it yet asks aloud and is told `"calls"`, under which it has the field too. A club has the first book and its own `ask`, which this does not touch.
- `books`: how far she is in each book that can be read here, in one word: `not_begun`, `inside`, or `finished` at the last line of the last night that is here. It is all that a page is told of a book that is not open. Empty until she is a person: till then the
  page itself holds which book is open, and `begin` says it.
- `finished`: she has come to the last line of the night she has open, by ear or by eye, and has not begun it anew. **Whether she has finished a night at all, `furthest` says:** once it is the night's last line that never goes back,
  also inside a second reading.
- `nights`: the nights that she may open, the first one first: a later one stands there only for who has finished the one before it, and not at all where it is not here. Empty until she is a person. `stage`: `not_begun`, `inside` or
  `finished`, by `furthest`. `first`: its first line. `line`: where "And then?" goes on in it: her place in the night she has open, in another one `furthest` inside it, else its first line. `minutes`: how long it is in her language.
  `left`: how much of it is left from `line` on, null unless `stage` is `inside`. `called`: what the part is called, in her language; null for the first book's Night One, which the page has in its own words. A page learns such a name here, from `state.night`, from `night_cards` and from the address of a night of another book.
- `goes_on`: whether the open book has more than its nights that are here (`goes_on` in `book/books.py`), or ends with the last of them; null until she is a person. **By itself it says nothing of where she is:** the page may say
  that the book goes on, or that it is at its end, only when the last row of `nights` is `finished`, for a night that is here and that she may open now has its row there. Just after the last line the page has not heard that yet.
- "Where were we?" is the page's own work: the book's lines `line - 1` and `line` out of the night's own address, and nothing for whoever has `furthest` before its first line.

### Her call

It is open only while she asks aloud. The worker is sent, and a pass given, at `ask`, never at `begin` or `go_on`. `ask` is sent when she holds the press, not at "Ask the book", which only leads to it. The server closes the room when she goes from `asking` to
anywhere but `paused`, and at the latest a minute after her microphone closed. One hold is one question: the page closes the microphone at
`thinking` and sends `pause` when the answer is there. By eye the server closes the room then; by ear it stays for as long as Svaram may still be saying the answer (`paused`).

A hold that is too short, or that the phone's own question about the microphone has ended, has sent `ask` too: her page sends `pause`, and the row in `asks` stays without a question. Whoever types instead has sent none.
"I have read this far" is told as `read_far` before she holds the press: it is taken from `text` alone, and `asks.line` is read at the hold.

In `answer`, for a question by eye, stand two things more, `book` and `sound`, as in `written`, and `kind` may be `line` too; it is not said aloud.

### A question in writing

- `text`: 300 letters at most, in any language or script. It stays in her field until `ok` comes.
- `q` is a random number of the page's. The same `q` again (a line that died) is the same question: it is asked and paid once, and brings the answer that is there or on
  its way. It is kept in `asks.typed`, and is hers alone: another person's same number is another question.
- `ok` comes at once: the row in `asks` stands, and `worker/written.py` has the question. The answer is a message of its own, to the page that is hers at that moment:

```json
{"t": "written", "q": 482913, "kind": "answer", "text": "...", "book": "My mother was ill with malaria.", "sound": "Vq0...w"}
```

- `kind` as in `answer`: `answer`, `not_told`, `not_known`, `not_heard`, `held`, `no_check`; or `line`, with an empty text: the book's own line, in `book`, is the whole answer; or
  `over`, with an empty text, when the money has come to its end on the way.
- **Every answer in writing is written and proved in English,** against the lines from the first that the app reads up to `asks.line`, also one that was asked aloud by eye. If the proof fails, its first sentence is said alone when that passes the same proof;
  else the book's line alone (`line`); else `not_told`. **Before `not_told` is said, for whatever reason, the same lines are asked once more for one that answers the question itself;** one that is sure enough comes
  alone (`line`): "Why is his mother ill?" is answered by "My mother was ill with malaria.", though no line tells why. Only an answer about a word, a custom or a place that says nothing of the book and names nobody of the story needs no line, and gets no proof. Where it does, and that is not proved, its
  first sentence stands alone if it needs no proof or passes it; else it is asked for once more, in general and without the book.
  **An answer about the book itself, its writer, this app or Svaram** is proved by the sheet about that book (`about.txt` in its folder) and not by the lines: `book` is null under it. What the sheet does not
  have is `not_known`; or `held`, where the question may ask for what comes later.
- **Before `held` is said** of a question about the story, asked aloud too, the lines after `asks.line` are looked through, as far as the book is here (`worker/ahead.py`), and `text` says where the book tells it: further on in the
  milestone that she has open, in another one by its name, or that it cannot be seen in what is here. Where nobody could look, for it took more than two seconds, something went wrong, or no money was left, `text` is the
  sentence that asks whether to read on. So it is before a `not_told`, unless a line up to hers may tell it and only the answer was not good enough; there only a place that was found changes the answer, into `held`. No answer has a word of
  the line that was found, and no model that writes is given one. In a club's talk, at an open evening, and where a question is asked again for its card, nothing is looked for.
- `tells_at`: beside a `held` that names a place, and beside nothing else: the number of that line, for the page to say how many minutes it is from where she is. It is not kept: an answer that is told once more from the
  store, after a line that died, comes without it, and says everything but the minutes.
  What is proved is then put into the reader's language: with the book's names, and only if a second look says that both say the same; else the book's line alone (`line`), or
  `no_check`. With `--only-the-book-in kn` an answer in Kannada is the book's line alone, and nothing that a model wrote; with `hi:koti_chennaya` one in Hindi about that book.
- `book`: the line of the book it rests on, in her language, copied from the book by code, never one after `asks.line` nor one before the first that the app reads; or null.
- `sound`: the word for `/said/<word>`, or null: only a real answer has one.
- **A pause** (`people.stop`) holds the questions and answers that a model is given with the next one. By ear it is, as in a club, one stop of the book. By eye it ends with
  `go_on` and `restart`: `stop` goes up by one there too.

### What can be used up

`server/limits.py` holds every number and its option, for the server and for the worker. Minutes are counted by the server (`minutes`, `addresses`), rupees by the one ledger:
each row of it that a question made says for whose own room it was, from which mark, and on which day. What is asked and said in a club stands there under the club too:
one club has its own most (`--rupees-a-club`). Past it, or when the day's rupees but the last are gone, people talk on without Svaram (`cannot`). None of it is ever
paid from the last rupees, which are kept for asking in writing. An **address** is never stored or logged: `addresses.mark` and `seen.mark` are made from it with a random key
(`day_key`) that is thrown away when the day turns, at five in India.

## The pictures

`/night/<language>.json` says at which line each picture of the book comes. The table is the book's (`book/pictures.py`) and the same in every language: it goes by lines, never by
seconds, for the same line begins at another second in each language's sound.

```json
{"by_ear": {"252": "/picture/night-01/01.webp", "256": "/picture/night-01/02.webp", "260": "/picture/night-01/02.webp"},
 "plates": {"252": "/picture/night-01/01.webp", "256": "/picture/night-01/02.webp"}}
```

- `by_ear`, for whoever is read to: a picture stands from its line until the next row's. One may come back, at the same address.
- `plates`, for whoever reads by eye: each stands once in the text, right after its line. Every plate is a row of `by_ear` too; not every row is a plate.
- `printed`: true in the table of a book that was read from a scan, and in no other. Its pictures are pieces of the printed page, and a press opens the one that stands there, alone and as large as it was made. It is the same file at the same address: what stands in no picture is
  nowhere to be opened.
- Both are empty where the part has no pictures. That is no fault, and the book is read as it is.
- The page goes by the line that is hers. The server tells nobody which picture somebody sees, the page does not say it, and no model is told that there are any.

## The calls (LiveKit)

- Rooms: `entry-<word>-club` and `entry-<word>-own-<person>`; the word is made from the club's link (`server/settings.py`), so that two
  stores never meet in one room. A person is `p-<person>` in both. A person is in one room at a time.
- A pass is made for the person who asks, for the one room of their place, good for two minutes to come in with. It gives the right
  to hear, to publish a microphone, and to send data messages.
- **The club's room:** who has a microphone open and who is speaking is read from the call itself. Whoever leaves the room, in whatever way,
  is taken out of its call by the server too, and the passes they had for it end; it does not rely on their page. Whoever is in that call later without being in the
  room (LiveKit was silent then, or a pass had not been used yet) is taken out when the server looks again, about once a minute. A page shows everybody who is in
  the call, also somebody whom `people` does not name there: under the name it has seen before, else as "Guest".
- **The club's room in a discussion:** the server sends the worker there when a discussion opens, with the metadata `{"discussion": <its number>}`, and again if
  it is missing at `call_svaram`. The worker leaves by itself within a second of the end that stands in the store. A microphone that is opened in a discussion is
  a track named `talk-<number of the discussion>`; in the open room it is `talk`, which the worker never hears. Svaram counts as nobody where the server asks
  whether a call is used.
- **The own room:** the server sends the worker there by its name when the reading starts, with the metadata `{"person": 2}`,
  and closes the room when she leaves the reading.
- Whoever reads alone holds a press while she speaks (`page/js/hold.js`), and every hold is a press of its own: it sends `ask` and publishes a NEW microphone track named `held-<number>`. When she lets go her page makes the track silent at that very
  moment, tells `done`, and closes it at `thinking` or `nothing`. Between two holds there is no track. In a club every press on "Ask for me" publishes one named `ask-<number>`, which stays open. Both with LiveKit's pre-connect buffer where the
  browser records `audio/webm;codecs=opus`. Closing the microphone unpublishes and stops it. The worker opens Sarvam's ear when such a
  track comes and ends it when it goes. It takes only a track of the person it was sent for, whose row in `asks` is that person's.

### A call that nobody uses

LiveKit counts the minutes of everybody who is in a room, whether they speak or not. So a call that nobody uses comes to rest:

- **The page** lets its call go, and closes its microphone, 5 minutes after the last sign of life: a press of hers, a line of the book that
  begins, `stirred`, or a move that takes her along. An open microphone that somebody else is there to hear holds the call, but not for longer than
  60 minutes after the last sign of life in the club's room, 30 in the own room. Her next press enters again.
- **The server** does not rely on it. For each room it counts from the last press, or the last line that began, of anybody in it. After 6 minutes it asks LiveKit whether
  a microphone is open there that somebody else hears, and asks again every minute for as long as one is; else, and after 60 or 30 minutes in any
  case, it closes the room and gives no pass for it until the next press.
- **Whatever a page does,** the server looks about once a minute who is in the rooms of its clubs. It closes every room in which somebody is although nobody may
  be: one that is at rest, one of somebody who is at the door, for a pass from before opens a room for two minutes more. And it counts the minutes of everybody in
  a call, Svaram too, by its own clock into the table `minutes`: 150 a day for a club and 300 for everybody (`--minutes-a-club`, `--minutes-a-day`). Past that the rooms
  are closed and `enough` is true until five in the morning, Indian time.

In a discussion a sign of life is also a word that Svaram has heard: the worker writes the moment into `discussions.heard_at`, never the words, and tells
the pages with `heard`. Like an open microphone it holds the call, but not longer than 60 minutes after the last press.

In private a word that Svaram has heard counts like a press, for the page (`heard`) and for the server (`seen.heard_at`, again the moment only), so nobody is
cut off who is talking with Svaram. When the longest time does close a microphone, her page says so until her next press.

## Data messages in a private room

Topic `svaram`, reliable, one JSON object, `t` says which. `ask` is the number of the press, `q` the number of the
question; both are random.

| Worker to page | With it | When |
|---|---|---|
| `ear` | `ask`, `open` | Sarvam's ear is connected, or has ended |
| `heard` | `ask`, `text` | all she has said so far of the question that is still open; may be empty again |
| `thinking` | `ask`, `q`, `text` | the question is complete and stands in the store |
| `answer` | `ask`, `q`, `text`, `kind`, `tells_at`? | the answer stands in the store and Svaram begins to say it. `tells_at` as in `written`. `kind`: `answer`, `not_told`, `not_known`, `not_heard`, `held`, `no_check` |
| `spoken` | `ask`, `q` | Svaram has finished, or was stopped |
| `nothing` | `ask` | the question ended and not a word was heard |
| `quiet` | `ask` | 60 quiet seconds: the ear is closed. The page closes the microphone and sends `pause` to the server |
| `failed` | `ask`, `q`? | it cannot hear, ask or speak now (the money limit is one reason) |

| Page to worker | With it | When |
|---|---|---|
| `done` | `ask` | "Done", or she has let go of the press that is held: the question ends now. With a held press it is told only after `ear` has said that the ear is open: before that nobody would hear it |
| `again` | `q` | "Again" under an answer: say it once more |
| `retry` | `q` | "Again" after ten seconds without an answer: ask the same question once more |
| `hush` | | she goes on with the book, or leaves: Svaram is silent, the ear closes, and nothing more is answered |

- A question ends with `done` or after 1.5 quiet seconds; on a track named `held-<number>` with `done` alone, for while her finger rests she may think as long as she likes. It is all she said since the microphone opened or since the last answer.
- While Svaram speaks, a word of hers (not Svaram's own coming back through the loudspeaker) stops it.
- In a club the microphone stays open for a further question on the same `ask`, with the same line. Whoever reads alone holds the press again, which is a new `ask`.
- Closing the microphone does not end a question that is complete: Svaram still answers it. Half a question is let go.
- What she says while Svaram thinks belongs to the same question: `heard` comes with all of it, then `thinking` with a new `q`.
- `retry` brings `thinking` with the same `q`; `again` brings `answer` and `spoken` once more. If the voice fails, `failed` follows
  `answer`: the words can still be read.

## Data messages in a discussion

The same topic and form, in the club's room. A page takes them only from the worker's own place in the call (a participant of LiveKit's kind "agent"):
nobody else can put words into Svaram's mouth. The worker takes each from the person whose connection it came from, never from a number in it.
Every message of the worker's carries `discussion`, the number of the talk it belongs to: a page lets one of another talk than the open one go by.

| Worker to page | To | With it | When |
|---|---|---|---|
| `hears` | everybody | `people`: ids | an ear has opened or closed: these are the ones whom Svaram hears now |
| `heard` | everybody | `person` | words of theirs were heard (which, stands in no `heard`: whoever reads another language gets them with `put_across`) |
| `put_across` | each of the others whose page is in another language than it was said in, in theirs | `person`, `language`, `text`, `said` | what `person` said aloud just now: `text` in the reader's language, `said` in the speaker's own words as the ear wrote them, `language` the code of the language in which it was said. All of them are always there |
| `asked` | everybody | `person` or null | this person is asking Svaram now; null: nobody is |
| `thinking` | everybody | | the question is complete, or a fact is about to be put right |
| `says` | each in their own language | `q`, `kind`, `text`, `sentences`, `line`?, `quote`?, `person`? | Svaram begins to say it. `kind`: `answer`, `fact`, `not_told`, `not_known`, `private`, `held`, `no_check`. `sentences`: the same as `text`, one by one. With `fact` the text is always the same few words, that the book has it this way, and beside them stand the number of the book's line and the line itself, in the reader's language, and `person`, whose words that puts right: Svaram says no sentence of its own there |
| `spoken` | everybody | `q` | Svaram has finished, or was stopped |
| `taken` | who typed | `q` | her typed question is Svaram's from now on: the page lets go of the field. Not before |
| `nothing` | who asked | | the question ended and not a word was heard |
| `quiet` | one person | | 60 quiet seconds: her ear is closed, and her page closes the microphone |
| `cannot` | everybody | | the money's limit is reached: nothing is heard, answered or put right any more; people talk on |
| `failed` | who asked | | this one question could not be answered |

| Page to worker | With it | When |
|---|---|---|
| `ask` | | "Ask Svaram": what she says from now on is a question |
| `ask` | `q`, `text` | the same in writing, and all of it at once: 300 letters at most. `q` is a random number of the page's. **It is addressed to Svaram's own place alone,** never to the room |
| `done` | | "Done": the question ends now |

- **A typed question** needs no microphone, and none has to have been open. What language it is put into English from, its letters say; the answer is in the language of her page. From there it goes as a spoken one does: `asked`, `thinking`, `says`,
  the same check, the same purse of this talk, one answer to all. The others see who asks and what Svaram says, and not what was typed. One at a time from each person: until the first is answered a second one is not taken, and neither is
  one that is empty or longer, or any after `cannot`. Then no `taken` comes, and after 12 seconds the page says that it did not work, with her words still in the field.
- While somebody types, their page sends the server `stir`, every 20 seconds at most: letters are a sign of life like words.
- What a person says without `ask` is a remark; with pauses under 1.5 seconds it is one. A question ends with `done` or after 1.5 quiet seconds.
- Anybody's word stops Svaram's voice. The words stay on the pages until the next `says`.
- Whoever comes into the call is sent the last `hears` and `asked` once more, and the last `says` if it told nothing that lies after her own furthest line.
- What a person says in a language in which Svaram puts nobody right by itself (`--only-when-asked-in`) is written down like the rest, and not checked.
- **What is said aloud, for those who read another language** (`put_across`, `worker/discussion/across.py`). Of each remark and each spoken question, of one word too, whole: for everybody who is in the call as it ends, but not for the
  speaker and not for those who read the language in which it was said. In the directions that `--put-across` names; for any other, and in an open evening, there is none. It is asked for beside Svaram's own requests and never in their way, and it is
  a help and no promise: what code sees to be wrong (`worker/aloud.py`), what is not ready six seconds after the last word, and what finds less than Rs 2 left for the talk is sent to nobody, and nobody is told that it was not. The lines of one
  person come in the order in which she said them. What comes out of a loudspeaker and back through a microphone is no line of whoever holds that one, where the two ears write different letters (`worker/discussion/came_back.py`). A typed question is put onto nobody's page.
- A line stands until the next one comes, whoever said that; nothing of the worker's takes it back. It is written nowhere, and whoever comes into the call later is not sent it. **A page lets one go by** where `person` is the reader or is not in the
  talk, and where `text` or `said` is empty or is no text.

## What the server and the worker leave each other in the store

| Table | Written by | Read by |
|---|---|---|
| `asks` | server | worker |
| `questions`, `said` | worker (and `worker/written.py`, in the server's process) | the same only |
| `discussions`: `heard_at`, `spoken`; `seen`: `heard_at` | worker | server |
| `discussions`, the rest; `attendances` | server | worker |
| `seen`: `at`, `mark` | server | server; the worker the mark, for the ledger |
| `clubs`: `turn` | worker | server |
| `my_cards` | server | server |
| `people.book`, `places` | server (`server/places.py`; `store.py` when a name is freed) | server |
| `questions`: `again`, `again_text`, `again_line`, `card_word` | `worker/smaran/own.py`, in the server's process | the same |
| `card_sets`, `cards`, `card_texts`, `held_cards`, `card_sounds` | nobody | nobody: they are kept for the cards of a talk, which do not exist yet |

Neither calls the other: the server notices within half a second that the worker has written something, and tells the pages on which it shows.

## The cards

Whoever has finished a night, by ear or by eye, alone or in a club, has three small cards of it, the same for everybody, in their own language. They are part of the book: made
once by `python -m worker.smaran.night`, read against the lines, and kept in one file a night beside the book's texts (`book/cards.py`). Their numbers go on from one night to the next, Night Two's from 11: `my_cards.card` holds only
a number. From the day after, what she asked comes back to her too.
Whoever has not finished is told no word of a card.

```json
{"t": "cards", "finished": true, "evening": false, "next": null, "aloud": true, "day": "2026-12-26",
 "cards": [
  {"number": 5510238847, "from": "night", "book": "shyamchi_aai", "night": 1, "new": true, "given": true, "drawing": "lamp",
   "question": "...", "title": "...", "points": ["...", "..."], "quote": "...", "back_in": 3,
   "sounds": {"front": "/card-sound/en/1/front.m4a", "back": "/card-sound/en/1/back.m4a"}},
  {"number": 7120045518, "from": "own", "book": "shyamchi_aai", "new": true, "drawing": "bird", "asked": {"days": 1, "weekday": 4},
   "question": "What does Bayo mean?", "answer": "...", "quote": null, "back_in": 3,
   "sounds": {"front": "/said/Vq0...w/front", "back": "/said/Vq0...w/back"}}]}
```

- `cards`: those of today that have not been pressed. First those of a night that was finished today, all of them; behind them those that come back, five a day at most, the pressed ones counted: the one that has waited longest first,
  on the same day the night's before her own. **A press on a card on the day it was given is not one of the five:** who hears two nights in one evening gets all six.
- `book`: which book a card is of, also one of what she asked: its back has that book's cover. The five a day are over all books.
- `night`: which night of it a card of the night belongs to; `given`: she was given it today. At a night's end the page shows only those of that night that are `new` and `given`, whatever else is due; else the older one would stand in their way.
  The words of another day's card are not sent. A card's place on the screen is its place here.
- `finished`: she has the night's cards: she has finished the night, or an open evening gave them to her. `evening`: an open evening gave her the cards of the first book's Night One, and she has not come to its last line herself, whatever she has finished in another book; then no page says that she finished that night. When `finished` is false there is nothing else to say. `next`: in how many days the next one comes; null while some are left today, or when none will come.
- `new`: it has never been pressed. `back_in`: how many days it stays away if she remembers it now: 3, 7, 16 or 35.
- `quote`: the book's own line under it, in her language, copied by its number. On a card of her own it may be null, and `answer` may be empty: then the book's sentence alone is the
  answer, as in `written`.
- `asked`: how many days ago, and on which day of the week, 0 for Monday. Such a card comes only while she reads in the language of its answer.
- `sounds`: null for a side that cannot be heard. `aloud`: false when the day's reading aloud is used up, which ends only the sound of her own cards: those of the night cost nothing.
- **A day** is a calendar day in India, from midnight, for everybody. "I remembered": 3 days, then 7, 16, 35, and 35 from there on; "I forgot": tomorrow, and the ladder from its
  beginning. `not_today` moves everything that is due to tomorrow and counts as neither.
- A press on a card that does not come today is `sorry`: one that is sent twice counts once. So is one whose `day`, the day of the `cards` in which it was shown, is not today: at midnight a
  card that stood there is no longer that day's.
- **When she gets them:** the server looks at `hello`, when she reaches the last line, when a page asks for its cards, and about once a minute for every open page,
  so that a day which turns shows on a page that stays open. Her furthest line in that book says who has finished. A second hearing gives
  nothing new.
- **What she asked** becomes a card when it was answered (`answer`, or `line`): never `not_told`, `not_known`, `not_heard`, `held` or `no_check`, never what was asked in a discussion, nor what asks for the shelf of books. The same words
  asked twice of one book in one language, but for spaces, marks and capitals, are one card, with the newer answer. It first comes on the day after she asked and after she finished, whichever is later.
- Where an answer in writing is the book's own line alone (`--only-the-book-in`), so is such a card in that language and book: `answer` is empty, also where the answer was written before the option was set, and there is no card where no line
  stood under it. Nothing is deleted: without the option the card has its words again. The cards of a night are part of the book, and the option does not touch them.
- **An answer that was given aloud was not proved.** After the night is finished her question is asked once more, in the way of a question in writing: written and proved in English, then
  put into her language. The card shows that answer. It is asked once for good (`questions.again`): refused or failed means no card. At most five a day a person, behind every question in
  writing that waits, and paid like one.

### What she kept

```json
{"t": "night_cards", "n": 12, "book": "shyamchi_aai", "night": 1, "name": "Asha", "called": null,
 "cards": [{"number": 1, "title": "Shame is for doing wrong", "quote": "Feel shame when you do sin, but never feel ashamed when you do good!", "drawing": "lamp"}]}
```

The words of a card come to a page only on its day (`cards`). This is the one exception: whoever has finished a night and asks at her own book (`/`) is told every card of that night at once,
as the book's file has it, in her language, for the picture that her phone makes of them. `night`: the number of a night that she has finished; any other value is `sorry`, with no word on why.

- `called`: what the part is called, as in `nights`.
- `number`: the card's number in the book's file, not that of her own row. `quote`: the book's line under it.
- `name`: the name of HER OWN row, for the picture; null for who has none, as whoever has never been in a club. **No other name is told,** no card of a question of hers, no letter, nothing of a club: none of these is read for it.
- Nothing is written, no day changes, and the server is not told what she does with the picture.
