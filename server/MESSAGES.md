# Who tells whom what

Three programs: the **page** (a browser), the **server** (`python -m server`), the **worker** (`python -m worker`,
Svaram in a private room). This file is the agreement between them. Code that sends something else is wrong; if
something else is needed, this file changes first.

Three roads:

| Road | Between | Carries | Never carries |
|---|---|---|---|
| the web socket `/ws` | page and server | who is where, at which line; presses; passes for a call | a word of a question or of an answer, but for the third road |
| data messages in a private LiveKit room | page and worker | what was heard, what Svaram answers | anything about the other people of the club |
| **a question in writing:** `typed` and `written` on that same web socket | the page of somebody who reads alone, and `worker/written.py`, which runs in the server's process | what she typed, what Svaram answers | anything to another page, or about anybody else |

A question that is asked aloud goes: her microphone, LiveKit, the worker, Sarvam's ear, the worker, the store and her own page. The server and
the other pages never hold it.

A question in writing passes through the server's process. The server's own code only hands it on: the text goes from the socket into
`worker/written.py` and the answer from there to the one page that asked. It is written into no log, into no `state` and no `reader`, and into no table by
the server. `worker/written.py` writes both into `questions`, as the worker does, before the page is told. **No code outside `worker/` names that
table.** Who could read it on its way: whoever runs the server, and Sarvam.

## Addresses

| Address | What |
|---|---|
| `/` | the page of somebody who reads alone: see "Somebody who reads alone" |
| `/said/<word>` | the sound of one written answer. `word` is long and random, and stands in the `written` or `answer` it belongs to. Made at the first request, kept in memory for an hour at most; after that made again. 404 for a word that stands under no answer, 503 when no voice comes |
| `/c/<link>` | the page of a club. Who reads alone has a club of one in the store, and its link opens nothing: 404, like a link that was never made. The inviter's own address is the same with `#<secret>`; a browser never sends what stands after `#` |
| `/page/<file>` | the page's files |
| `/night/<language>.json` | `{language, first, last, seconds, sound, lines: {"252": "..."}, starts: {"252": 0.0}}`: the part being read; `sound` is the address below |
| `/sound/<language>.m4a` | the part's sound, in byte ranges (an iPhone plays nothing without them) |
| `/ws` | the web socket. No secret, name or number of a person ever stands in an address |

## Where a person can be

`people.place` in the store, one of five. Only the server changes it.

| Place | Screen | Call room | Microphone |
|---|---|---|---|
| `door` | the door, the language, the name | none | off |
| `room` | the club's room; the count while one runs | the club's | her own press on "Talk" |
| `reading` | the book is read to her | her own | off |
| `paused` | the book stands still | her own | off |
| `asking` | a question, the thinking, the answer | her own | her own press on "Ask a question" |

Every change of place by the server ends with the microphone closed on her page, truly: the browser's track is stopped.
`asking` is told to the others as `paused`.

## Page to server

Each message is one JSON object; `t` says which. A press carries `n`, a number the page counts up; the server answers it
with `ok` or `sorry` and the same `n`, after the change is in the store and after the new `state` has been sent. A message that is
not understood, or holds a number that makes no sense, changes nothing and closes nothing. One longer than 4,096 bytes ends its connection.

| `t` | With it | From | What the server does |
|---|---|---|---|
| `hello` | `n`, `link`, `page`, `fresh`, `secret`?, `inviter`? | first message of every connection | finds the club, and the person of `secret` or of the `inviter` secret |
| `language` | `n`, `code` | `door` | keeps it. Somebody unknown becomes a person now, and gets `who` |
| `come_in` | `n`, `name`? | `door` | to `room`; without `name` the name stays as it is |
| `start` | `n` | `room` | begins the count of five seconds for everybody in the room; one that runs already goes on |
| `wait` | `n` | `room` | stops the count for everybody |
| `at` | `line` | `reading` | keeps the line, if it is one of the part's and not before the one she is at |
| `pause` | `n`, `line`? | `reading`, `asking` | to `paused` |
| `go_on` | `n` | `paused`, `asking` | to `reading`, from the beginning of her line |
| `ask` | `n`, `line`? | `reading`, `paused`, `asking` | writes a new row in `asks` with her line as it is at this moment, to `asking`; sends the worker to her room if none is there |
| `ended` | `n` | `reading`, at the last line | to `room`; the next start begins at the first line |
| `leave` | `n` | anywhere but `door` | to `door` |
| `stir` | | anywhere but `door` | nothing changes for her. She has pressed something, so the calls stay open or may be entered again: see "A call that nobody uses" |
| `here` | `n` | anywhere, also before `hello` | answers with `ok`. The page asks whether the line is alive: see "A line that dies" |
| `pass` | `n`, `room`: `"club"` or `"own"` | see "Where a person can be" | answers with `pass`; refuses a room that is not the one of her place, one that is at rest, and every one when the day has had its most |

- `stir` is sent with every press on a button, before what the press itself sends. It has no answer.
- `page` is a long random word that a page makes for itself when it is loaded. `fresh` is true in the first `hello` after
  loading and in the first after a press; false when the page connects again by itself. A `hello` with `fresh` makes this page hers and the
  older one gets `replaced`. One without `fresh` from a page that is no longer hers gets `replaced` itself.
- A `fresh` page of somebody who was `reading` or `asking` finds them `paused`: a new page has no sound that may play yet and no
  open microphone. A page that only lost its connection finds everything as it was, and sends `at` again.
- **Twelve people** can be in one club, the inviter among them. Whoever has once come in is one of them until they have had no page open for a day; then
  somebody new may have the place. Their line, their name and their secret stay, and when they come back they have a place again if one is free, else
  they stand at the door and `come_in` brings `full`. Who has only chosen a language has no place, for one person may open the link in two browsers; but no
  more than 48 can do that in a day.
- `line` with `pause` and `ask` is the line marked on her screen at the press; it is checked as in `at`, and what does not pass is ignored.

## Server to page

| `t` | With it | When |
|---|---|---|
| `who` | `secret` | this browser has just become a person. The page keeps it for this club and sends it in every `hello` |
| `state` | below | after `hello`, and to every page of the club after every change that shows on it |
| `ok`, `sorry` | `n` | the answer to a press |
| `pass` | `n`, `room`, `name`, `url`, `token` | the answer to `pass` |
| `replaced` | | a newer page is hers. This one shows the door, closes its call, and never connects by itself again |
| `no_club` | | no club has this link |
| `full` | | before the `sorry` to `language` or `come_in`: twelve people have been in this club, and nobody new can come in |
| `here` | | whenever nothing else has been sent for 10 seconds |

`state` is always whole; a page draws what it says and remembers nothing older, but who the people were whom it has seen (see "The club's room"):

```json
{"t": "state",
 "languages": {"ready": ["en", "kn"], "not_yet": ["mr", "hi"]},
 "club": {"name": "...", "hour": {"text": "8:30", "left_ms": 5400000}, "inviter": {"id": 1, "name": "...", "colour": 0}},
 "you": {"id": 2, "name": "", "language": "kn", "colour": 1, "inviter": false, "place": "room", "line": 252, "ask": null},
 "inside": true,
 "people": [{"id": 1, "name": "...", "colour": 0, "inviter": true, "place": "reading", "line": 260}],
 "count": {"by": 1, "left_ms": 4200},
 "stirred": "5c0e9f1a",
 "enough": false}
```

- `club.hour` is null when none was given and once it has passed; a page that stays open lets it go when `left_ms` is over.
- `you` is null until a language is chosen. `you.ask` is the number of the newest press on "Ask a question" while the
  place is `asking`, else null. It is random: a number that was counted up would tell her how often the others have asked.
- `inside`: somebody else is in the club's room. It is what the door needs, and all that the door gets: at the door `people` is empty.
- `people`: the others who are in the room, reading or paused, never those at the door. Their place is `room`, `reading` or `paused`.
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

## Somebody who reads alone

Whoever opens `/` has the book for herself. Opening it makes nothing in the store; her first press on a way in makes her a person. In the tables she is the
inviter of a club of one (`clubs.alone`), so that a call, a question and a minute mean the same as for everybody. Nobody can come into that club, she is
asked no name, and **no message to her page speaks of a club, an hour, a line of somebody else or other people.**

### Two numbers

- `line`, her **place**: where the book goes on. It can go back.
- `furthest`, her **furthest line**: it never goes back, and it alone decides what a question may be told. It is read ONCE, by the server, at the press, into
  `asks.line`. Who has not begun stands at the part's first line, with `furthest` one before it. The lines of the first part count as the story so far.

By ear both go with the line that is being read. **By eye** the page tells `view`: the first and the last line that stand wholly on a screen that has not
moved for one second, or at the moment of a press. For a view of `last - first + 1` lines the server does this, and nobody else decides it:

- fewer than so many lines, or just so many, lie between `furthest` and `first`: `line` becomes `first`, and `furthest` becomes `last` if that is further;
- more lie there: she is **looking ahead**, and neither moves. The page knows the same from its own two numbers and shows "I have read this far", which
  sends `read_far` and moves both;
- a view of more than 60 lines, or one whose lines are not the part's, changes nothing.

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
| `hello` | `n`, `alone`: true, `page`, `fresh`, `secret`? | first message of every connection | no `link`. Finds the person of `secret` who reads alone; a `fresh` one is taken to the `door` |
| `begin` | `n`, `code`, `way` | nobody yet | makes the person, tells `who`; to `reading` or `text`, at the part's first line |
| `language` | `n`, `code` | `door` | keeps it; the two numbers stay |
| `go_on` | `n`, `way`, `line`? | anywhere | the book goes on, by ear (`reading`) or by eye (`text`): "And then?", and changing over. Keeps `way`; ends the pause. `line`: the one marked on her screen, only from `reading` |
| `restart` | `n`, `way` | anywhere | "From the beginning": `line` becomes the part's first, then as `go_on`. `furthest` stays |
| `at` | `line` | `reading` | both numbers go along; not to a line before her place |
| `view` | `first`, `last` | `text` | the rule above. No answer. At most once a second, but at once before a press and when the page is hidden or closed |
| `read_far` | `n`, `first`, `last` | `text` | `line` becomes `first`, `furthest` `last` if that is further |
| `pause` | `n`, `line`? | `reading`, `asking` | to `paused`; from an `asking` by eye to `text` |
| `ended` | `n` | `reading`, at the last line | to `ended` |
| `ask` | `n`, `line`? | anywhere but `door` | a new row in `asks`, with `furthest` as its line; to `asking`; sends the worker. `way` stays |
| `pass` | `n`, `room`: `"own"` | `asking` only | as in a club |
| `typed` | `n`, `q`, `text` | `paused`, `text`, `ended`, `asking` | see "A question in writing". From `asking` she goes to `paused` or `text` |
| `leave` | `n` | anywhere but `door` | to `door` |

`why`: `"talk"`: talking is over for today; `"calls"`: talking does not work right now; `"all"`: no more questions today; `"busy"`: too many questions in writing at
this moment; `"people"`: too many new people from there in this minute; `"people_today"`: in this day. Without `why`: it cannot be done from here.

### Server to page

```json
{"t": "reader", "languages": ["en", "kn"],
 "you": {"language": "kn", "way": "ear", "place": "paused", "line": 260, "furthest": 262, "ask": null},
 "over": null}
```

- In the place of `state`, whole, after `hello` and after every change that shows. `you` is null until she is a person; `ask` as in `state`.
- `over`: null; `"talk"`: today she can only type; `"all"`: today she can ask nothing more. It never says who used it up. The book goes on in any case.
- "Where were we?" is the page's own work: the book's lines `line - 1` and `line` out of `/night/<language>.json`, and nothing for whoever has `furthest` before the first line.

### Her call

It is open only while she asks aloud. The worker is sent, and a pass given, at `ask`, never at `begin` or `go_on`. The server closes the room when she goes from `asking` to
anywhere but `paused`, and at the latest a minute after her microphone closed. By eye one press is one question: the page closes the microphone at
`thinking`, sends `pause` when the answer is there, and the server closes the room.

In `answer`, for a question by eye, stand two things more, `book` and `sound`, as in `written`, and `kind` may be `line` too; it is not said aloud.

### A question in writing

- `text`: 300 letters at most, in any language or script. It stays in her field until `ok` comes.
- `q` is a random number of the page's. The same `q` again (a line that died) is the same question: it is asked and paid once, and brings the answer that is there or on
  its way. It is kept in `asks.typed`, and is hers alone: another person's same number is another question.
- `ok` comes at once: the row in `asks` stands, and `worker/written.py` has the question. The answer is a message of its own, to the page that is hers at that moment:

```json
{"t": "written", "q": 482913, "kind": "answer", "text": "...", "book": "My mother was ill with malaria.", "sound": "Vq0...w"}
```

- `kind` as in `answer`: `answer`, `not_told`, `not_heard`, `held`, `no_check`; or `line`, with an empty text: the book's own line, in `book`, is the whole answer; or
  `over`, with an empty text, when the money has come to its end on the way.
- **Every answer in writing is written and proved in English,** against the lines, also one that was asked aloud by eye. If the proof fails, its first sentence is said alone when that passes the same proof;
  else the book's line alone (`line`); else `not_told`. Only an answer about a word, a custom or a place that names nobody of the story needs no line, and gets no proof.
  What is proved is then put into the reader's language: with the book's names, and only if a second look says that both say the same; else the book's line alone (`line`), or
  `no_check`. With `--only-the-book-in kn` an answer in Kannada is the book's line alone, and nothing that a model wrote.
- `book`: the line of the book it rests on, in her language, copied from the book by code, never one after `asks.line`; or null.
- `sound`: the word for `/said/<word>`, or null: only a real answer has one.
- **A pause** (`people.stop`) holds the questions and answers that a model is given with the next one. By ear it is, as in a club, one stop of the book. By eye it ends with
  `go_on` and `restart`: `stop` goes up by one there too.

### What can be used up

`server/limits.py` holds every number and its option, for the server and for the worker. Minutes are counted by the server (`minutes`, `addresses`), rupees by the one ledger:
each row of it that a question made says for whose own room it was, from which mark, and on which day. An **address** is never stored or logged: `addresses.mark` and `seen.mark` are made from it with a random key
(`day_key`) that is thrown away when the day turns, at five in India.

## The calls (LiveKit)

- Rooms: `entry-<word>-club` and `entry-<word>-own-<person>`; the word is made from the club's link (`server/settings.py`), so that two
  stores never meet in one room. A person is `p-<person>` in both. A person is in one room at a time.
- A pass is made for the person who asks, for the one room of their place, good for two minutes to come in with. It gives the right
  to hear and to publish a microphone, and nothing else in the club's room; in the own room also data messages.
- **The club's room:** who has a microphone open and who is speaking is read from the call itself. Whoever leaves the room, in whatever way,
  is taken out of its call by the server too, and the passes they had for it end; it does not rely on their page. Whoever is in that call later without being in the
  room (LiveKit was silent then, or a pass had not been used yet) is taken out when the server looks again, about once a minute. A page shows everybody who is in
  the call, also somebody whom `people` does not name there: under the name it has seen before, else as "Guest".
- **The own room:** the server sends the worker there by its name when the reading starts, with the metadata `{"person": 2}`,
  and closes the room when she leaves the reading.
- Every press on "Ask a question" publishes a NEW microphone track named `ask-<number>`, with LiveKit's pre-connect buffer where the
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
  a call, Svaram too, by its own clock into the table `minutes`: 150 a day for a club and 300 for all of them (`--minutes-a-club`, `--minutes-a-day`). Past that the rooms
  are closed and `enough` is true until five in the morning, Indian time.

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
| `answer` | `ask`, `q`, `text`, `kind` | the answer stands in the store and Svaram begins to say it. `kind`: `answer`, `not_told`, `not_heard`, `held`, `no_check` |
| `spoken` | `ask`, `q` | Svaram has finished, or was stopped |
| `nothing` | `ask` | the question ended and not a word was heard |
| `quiet` | `ask` | 60 quiet seconds: the ear is closed. The page closes the microphone and sends `pause` to the server |
| `failed` | `ask`, `q`? | it cannot hear, ask or speak now (the money limit is one reason) |

| Page to worker | With it | When |
|---|---|---|
| `done` | `ask` | "Done": the question ends now |
| `again` | `q` | "Again" under an answer: say it once more |
| `retry` | `q` | "Again" after ten seconds without an answer: ask the same question once more |
| `hush` | | she goes on with the book, or leaves: Svaram is silent, the ear closes, and nothing more is answered |

- A question ends with `done` or after 1.5 quiet seconds. It is all she said since the microphone opened or since the last answer.
- While Svaram speaks, a word of hers (not Svaram's own coming back through the loudspeaker) stops it.
- The microphone stays open for a further question on the same `ask`, with the same line.
- Closing the microphone does not end a question that is complete: Svaram still answers it. Half a question is let go.
- What she says while Svaram thinks belongs to the same question: `heard` comes with all of it, then `thinking` with a new `q`.
- `retry` brings `thinking` with the same `q`; `again` brings `answer` and `spoken` once more. If the voice fails, `failed` follows
  `answer`: the words can still be read.
