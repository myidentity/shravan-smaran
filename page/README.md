# The page

What the browser gets: plain HTML, CSS and JavaScript modules, without a framework and without a build step.

Three pages: `alone.html` for whoever opens the bare address and reads alone, `together.html`, the same for every club, and `club.html` for whoever has nobody to read with. The
club's link is the last part of its address. They have one look and share all they can.

**Both**

- `words/`: the app's own words, one file a language. The block `together` is a club's, `alone` whoever reads alone; a club's page looks into the second for
  what it does not find in the first.
- `css/bench.css`: the look, its colours by name, and what several screens share; `css/older.css`: the same colours for a browser without `light-dark()`.
- `css/sheet.css`, `paper.webp`, `stroke.webp`: the book's own sheet, wherever the book is read: paper, the sentence, the picture of its moment, the
  panel. `js/alone/screens/sheet.js` puts such a screen together; `js/pictures.js` knows which picture belongs to a line, fetches each once and fades
  from one to the next, never from one night into another; `js/night.js`: the nights, each fetched when it is opened, and whether one is late: then the screen says that the connection is
  being looked for; a night whose sound was made anew while the page lay open is fetched once more, with its new times; `js/bar.js` gives the browser's own bar the colour of the screen.
- `js/socket.js`: the line to the server; `js/call.js`: the call, whose messages are addressed to Svaram's place alone; `js/mic.js`, `js/sound.js`: the microphone, and why the phone gave none, and the book's sound; `js/rest.js`: when a call that
  nobody uses is let go. What they say to each other: `server/MESSAGES.md`.
- `js/asking.js`: one question to Svaram, from the press to the answer, and `js/presses.js`: what its buttons do; `js/speech.js`: the one open microphone inside a call; `js/hold.js`: the press that is held while somebody who reads alone speaks (`button[data-hold]`), with a finger, or without one by a press to begin and a press to end; what it opens and closes is `js/alone/talk.js`; `js/voices.js`: where the others and Svaram are heard;
  `js/silence.js`: starts every sound element in the first tap; `js/livekit.js`: LiveKit's library, from where and with which hash; `js/words.js`: the app's words, `js/languages.js`: the names of the languages; `js/keyboard.js`: how much a phone's
  keyboard leaves to see.
- `css/help.css`, `js/help.js`: the way to the help, a site of its own that says how the app is used. It stands on every screen on which the app rests: the last at the foot, with its word, and where no foot stands a small sign beside the arrow back. Which part of the help speaks of which screen each page says beside its list of screens (`helpedBy` in the three `view.js`). It opens a page of its own; where the book is being heard the press stops it first, and that of the shelf's microphone closes it. None in a talk, in the count before the book, beside an open microphone or while a question is thought about, and none anywhere where the server was told of no help. Every screen with it: `tests/page_help_screens.py`. And the questions of whoever is lost: which of them stands on a screen the same three files say (`lostAt`), where it stands and what answers it `ASKS` in `js/help.js`.
- `js/made.js`: a page that was made by other files than the server has now loads itself anew, once, at a quiet moment. On all three pages.
- `preview.png`: the one picture that a messenger shows for an address of this app, made of `preview.svg` by `preview.py`. The lines that name it are written into every page by `server/preview.py`.
- `js/html.js`, `js/guard.js`: how a screen is drawn, and that a button which has just come takes no press at first.
- `js/back_key.js`: the phone's own back key presses the arrow that stands on the screen; where none stands, it leaves.
- `#no-files` in each of the three pages, with its own style and its own few lines of program: what is said, after six seconds, when the files of the page do not come. It is the same text three times, for any file
  that they shared might be the one that is missing. The page's first drawing takes it away.

- `css/cards.css` and `js/cards/`: the cards, the same on both pages. `model.js`: which come today and which of them stand together (at a night's end its own three alone), which side is shown, what is read aloud, and the presses
  that the server has not heard of yet; `screens.js`: a card's two sides, by the night's end and on a later day; `resting.js`: what stands there when no card
  does; `foot.js`: the places at the foot, Book, Cards and Club, at `/` also Shelf, and the light at them with its word; `presses.js`: its buttons; `sound.js`: one audio element for every side; `drawings.js`: the
  seven pictures.
- `js/alone/line.js`: the line to the server with the reason of a refusal, for both pages.

**Alone**

- `css/alone.css`: what longer texts, a real field and a phone's keyboard need.
- `js/alone/main.js`: the beginning; `model.js`: where she is and what brings the server there; `numbers.js`: her place and her furthest line, by the
  server's own rule; `presses.js`: what each button does; `view.js` and `screens/`: one function for each screen; `go_on.js`: who comes from another page by a press that says what comes next: the book goes on at once, or her cards stand there; `opens.js`: an address that names a book (`/#book-koti_chennaya`) opens it on its first screen, as the keeper's page leads to it.
- `js/alone/books.js`: which book is open, and her place in every other one. Of the first book the page has the words, the cover and the moons itself, and an open first one is `null` everywhere; of another one
  its night says them (`name`, `writer`, `says`, `called`), and until that has come the shelf does. `say.of` is the `id` of the open book for whoever draws a screen (`main.js`). A night's number never stands
  alone as a key, for Milestone One is number 1 in every book: the book stands beside it.
- `js/alone/eyes.js`: which lines stand on the screen, and when they count: when it has stood still for a second, at a press, and once a second while she moves the text no faster than a third of what stands there
  in that second; never in a flick, nor in the second in which one runs out. That she stays at her line, for which a text that glides is not stopped; and when the last line has been before her: the panel that
  then comes, when she rests, neither covers it nor goes again; `fits.js`: a long sentence on a low phone, also under "Where were we?".
- `js/alone/talk.js`: a question aloud. That is what "Ask the book" opens, however she reads, and to type is a press beside it; where she cannot be heard, whoever reads by eye has the field at once, with what is wrong (`instead`); `question.js`: the steps of a question, aloud or in writing; `said.js`: an answer that is said on a press.
- `js/alone/screens/milestones.js`: the milestones of the open book as a plain list, behind the name of the one she is in on "Where were we?": an earlier one again, or on with this one. What each press does is
  `pressOf` in `js/back/screens.js`, the same as on the moons there.
- `css/printed.css`, `js/alone/aside.js` and `screens/aside.js`: what stands over a screen while somebody looks at it, and leads back to it. Of a book that was read from a scan, a piece of its printed page: the picture under the sentence, or in the text, is a press there, and opens alone, as wide as it
  was made. The book is read on under it, or stands as it stood, and the text keeps its place. And where a book comes from, behind one line on its first screen: the words come with the book (`comes_from`), and no file of the page has any of them. A watercolour is no press (`printed`, in `js/night.js`).
- `js/alone/controls.js`: the phone's own controls; `parts.js`: the drawings; `plates.js`: the pictures in the text, for who reads by eye. Under that text stands no bar and no minutes left: both are the sound's.

**The shelf of books** (at `/`: the second place at the foot)

- `css/shelf.css`: the boards in the tree, the field in which one says what one is in the mood for, the small sheet of a book that is not here.
- `js/shelf/model.js`: the books as the server told them, once for each language in a visit; which of them stands in front; and what she has asked: typed or said, by a number of its own, so that what
  comes of an older request is not shown. After ten seconds it took too long, and nothing is asked again but by a press of hers. All of it is over when she leaves the shelf.
- `js/shelf/screens.js`: the whole shelf and what may come of an asking, one function for each, and the sheet. Whether a book can be read is what the server says of it (`nights`); no file of the page has the
  name of a book in it but those of the covers. `presses.js`: its buttons. A book that can be read leads to its own first screen (`open_book`), and from its row in what was found straight into it (`read_book`): both in
  `js/alone/presses.js`. Where more than one can be read, a moon that waxes says that she is inside one, and the tick in its lamp that she has come to the end of what is here.
- `js/shelf/page.js`: what a drawing does not do: her words in the field and how high it is, and her place on the shelf, to which the sheet leads back.
- `js/shelf/recording.js`: what she says, twelve seconds at most, in whatever kind the phone makes; sent once, and kept nowhere. The microphone is that of `js/mic.js`.
- `js/shelf/covers.js`, `covers_india.js`, `covers_england.js`: a cover for each book, drawn by code, with its title and its writer as large as they have room for. It is the same drawing wherever the
  book stands: on its first screen, beside a sentence of it, on a card, in the hands of who holds it on the picture of what she kept. What the moon of a part shows, for another book than the first, stands with its cover.

- **A play sign stands only on a press after which something is heard** (`andThen` in `js/alone/screens/frame.js`). For whoever reads by eye the same press opens the text and says "Read on" (`goesOn`), and out of a question it leads back (`outOfIt`). The club's page is not told in which way somebody reads, so its presses
  into the book have the sign of the book. `tests/test_page_play_signs.py` goes through the screens.
- `js/alone/not_yet.js`: under "We haven't come to that yet" the press says "Read on"; at the end of a milestone it opens the next one by its name, or is the end's own where none is here. The sentence says where the book tells
  it and holds no number; how many minutes that is from her line now, by the sound, the page says under it to whoever listens. Nothing goes on by itself.
- `js/alone/onward.js`: what the end of a milestone says of the rest of the book, and where it leads on: to her club's letters (after the first book alone: a club has that one), else straight into the
  next one where that is here ("Go on to Milestone Two", in the way in which she reads; what comes stands above it), else to the cards of today, to the shelf. Whether the book goes on the server says (`goes_on`); the page says nothing of it before that.

**Coming back** (at `/`, for whoever has finished a night). While something of the book that is here waits, the press that goes on to it stands first, and under it the page asks when in her day the book suits her: on a low phone that is scrolled under the press. Where nothing waits, that is said in the place of the question.

- `css/back.css`, `js/back/`: how far she has come, the nights as moons, each as full as she has come in it (`drawings.js`), and when in her day the book suits her. `hour.js`: which of the four, `screens.js`, `presses.js`, `drawings.js`.
- `css/kept.css`, `js/kept/`: the picture of what she kept from a night, one for each that she has finished, made on the phone and sent by its own way of sending. `model.js`: its cards, the name on it, the file; `picture.js`: how it
  is painted, every place, size and colour (another book than the first stands beside the headline); `rows.js`: words in rows on a canvas; `file.js`: the file, and the wait for the letters; `drawings.js`: the parts that are drawn; `sheet.js`: the phone's
  sheet, also for one card from its back; `screens.js`, `presses.js`.
- What the phone holds at `/` (`js/keep.js`, `HERS`), and no server is told: `hour`, which of the four and the day in India on which she first chose; `chosen`, for each night by its number those of the cards on its picture, and for a night of another book than the first by that book's `id` and the number (a phone that holds one list alone has it from before: it is Night One's of the first);
  `signed`, the name on it: "" when she has emptied it, nothing when she has never touched it; `asked`, that she has asked Svaram at an open evening once, and is not told any more who that is. They go together with `secret`, which says who she is.
- **Two may read on one phone.** Whoever has the book at `/` and whoever this phone is in its club may be two people. A press of the club's page to "her own book" puts the club's member at `/` first (`openHerBook` in `js/keep.js`), and whoever was there waits beside with all that is theirs, until "Not you?" (`changeOver`).
- **Her club's name** stands on the first screen of the book and at its ends, and leads back to it. The server says nothing of a club here: the phone has the name from the club's own page, and shows it only where the club is that of whoever has the book at "/" (`nameOfHerClub` in `js/keep.js`).
- Two who read on one phone: whoever leaves a club while the book at `/` is somebody else's finds theirs kept beside it (`beside`); "Not you?" on the first screen changes the two over.

**A club**

- `css/evening.css`: the way in, who is here, the book for all, the end; `css/talk.css`: the talk and the invitation to it.
- `js/club.js`: what the page knows; `js/in_step.js`: how sound, microphone and call keep in step with it.
- `js/letters/model.js`: what the people of a club wrote to each other, as this page knows it, and the letter she is writing, one for each night; `nights.js`: which row is a night's, and who has finished it; `read/`, `write/`: their screens (`read/steps.js`: the three steps on the club's page, of which one is hers now); `drawings.js`: the closed and the open letter. `js/leaving/`: the one question before somebody leaves a club.
- `js/together/main.js`: the beginning; `presses.js`: what each button does; `view.js` and `screens/`: one function for each screen; `people.js`: who is
  here, under which name and how far along.
- `js/together/figures.js`, `faces.js`: the twelve figures. Each of a club has their own, for good, chosen where the club is started or at its door; none goes with a name.
- `js/together/door.js` and `screens/guest.js`: the door for whoever is nobody in this club yet: "Who are you?", and what this phone knows of them already.
- `js/together/reader.js`: lets a club's page use the screens of a question that `alone/screens/` draws.
- `css/club_page.css`, `js/together/screens/club_page.js`: the club's page, where somebody of the club stands before the book and after it. Behind its presses, for who started the club:
  `screens/aside.js` (somebody who cannot get in, the next day and hour, the invitation to be copied); `page_presses.js`: what these buttons do; `hour.js`: the hour in people's words.
  `screens/apart.js`: the room and the talk of a club that reads apart.
- `js/leaving/`: the one question before somebody leaves a club, and its press; `take_out.js`: the same for whoever started the club, of somebody else, and whether nobody new shall come in.
- `css/open_club.css`, `js/together/doors.js`: a club that anybody may find; `screens/open_door.js`: its door, at which nobody is named, and the same door once nobody new comes in; `screens/its_door.js`: what whoever started it can make of that door.
- `js/together/talk/`: `model.js` and `told.js`: what Svaram has told the pages; `screens.js`, `board.js`, `bench.js`, `people.js`: how it looks; `presses.js`: its buttons. `writing.js`: a question to Svaram in letters, from the field until it is answered; `field.js`: the board with that field. Both also at the open
  evening. No word of it goes to the server or to another page.
- `js/together/talk/across.js`: what one of the others said aloud, for whoever reads in another language: the line in the reader's own, under it small the speaker's own words and that AI put it across, on a leaf under
  the row of names. Its point goes up to the name; of five and more, who have no place for one, it begins with the small figure and the name. One line at a time, for half a minute at most, and gone when the speaker leaves
  the call; `model.js` keeps it, apart from what Svaram said, and nothing of it is kept anywhere else. What is wrong now stands in its place for as long as it is so, what became of this reader's own question, or that their microphone has closed by itself, until it can have been read, and the field while they type. Where a phone has no room for a board and a line, what put it across goes first,
  then the speaker's own words; no word of Svaram's does. For a screen reader it is said once, with the name, by a place of its own that no drawing changes.

**The open evening** (`/club`)

- `css/open_evening.css`: the three string puppets, their words on paper, and the line under their names that says that the app plays them.
- `js/open_evening/main.js`: the beginning; `model.js`: a club's page (`js/club.js`) with what is different here; `turns.js`: the turns of the three, each from its file, and the words
  alone where no sound comes; `presses.js`: what each button does; `view.js` and `screens/`: one function for each screen; `puppets.js`: the drawings; `starts.js`: whether a club can be
  started here.

- `css/clubs.css`, `js/clubs/`: the shelf of clubs under the evening, for whoever is in none: `ways.js`: in which clubs a language is spoken, so that neither the shelf nor starting one leads into another; `model.js`: what stands there, the sheet of one, "Come along", and what she has asked, by the asking of the shelf of books
  (`js/shelf/model.js`, its field in `js/shelf/field.js`); `screens.js`: one function for each screen; `presses.js`; `written.js`: what somebody wrote who started a club stands in the letters it was written in; `ours.js`: the app's own clubs have their name and their sentence from the app's words, on every page.

Whoever opens `/club` by its address and is in a club already finds one quiet line there that leads to it (`herClub` in `js/keep.js`: only where this phone can open it).

**Starting a club** (also `/club`)

- `css/starting.css`: how it is read, who comes along, when they meet, the invitation as a letter; and the door of a friend.
- `js/starting/model.js`: what has been chosen so far, in memory only, and the one press that makes the club; `days.js`: the days and half hours in India's time, `chooser.js`: how they
  stand there to be chosen, here and on the club's page; `screens.js`: one function for each screen;
  `added.js`: who has been added so far, by name, over the field in which the next one is typed; `presses.js`: what each press and each field does; `drawings.js`: the place that is still free, and the three ways to read.
- `js/starting/anybody.js`: the choice "Anybody may find this club", and what the club is for, in the place of the friends' names; what the guard says of it; and, while it is on, what its starter can do later on the club's page.
- `js/starting/invitation.js`: the sentence and the address that are sent, by the phone's own way or copied; `letter.js`: the letter that stands there where the phone has none.
  Both also for the club's page.

**Writing to the others of a club**

- `css/letters.css`: all of it, and leaving a club.
- `js/letters/write/screens.js`: the field, who will read it (`readers.js`: the sentence of it), "Send"; `presses.js`: what each press does; `field.js`: the field ends at 500 as the server counts, and what
  she writes stays in view.
