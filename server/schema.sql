-- The app's one SQLite file. Every change is written here before anyone is told of it, and read back at start.
-- Times are seconds since 1970. No secret is kept, only its SHA-256.
-- `number`, wherever it stands: what a page is told. It is random, for a running number would tell how often others did something.
-- A change of this file needs a new VERSION in db.py, and the way from the version before it in bring_over.py. There a column can only be added at
-- the end of its table; so the new ones stand at the end here too.

CREATE TABLE IF NOT EXISTS clubs (
  id               INTEGER PRIMARY KEY,
  link             TEXT NOT NULL UNIQUE,      -- the long random part of the club's address
  name             TEXT NOT NULL,
  hour             REAL,                      -- when the club meets this evening, or null
  inviter_key_hash TEXT NOT NULL,             -- of the secret in the inviter's own address
  count_by         INTEGER REFERENCES people (id),  -- who started the count that runs now, or null
  count_ends       REAL,                      -- when it ends, or null
  made_at          REAL NOT NULL,
  alone            INTEGER NOT NULL DEFAULT 0, -- the book of one person who came to `/`: its link opens nothing, nobody can come in
  -- How they read: together, or each alone and then they talk. An evening is one at the banyan tree: one visitor with three whom the app plays; its
  -- link opens nothing either
  kind             TEXT NOT NULL DEFAULT 'together' CHECK (kind IN ('together', 'apart', 'evening')),
  made_by          INTEGER REFERENCES people (id),  -- of an evening: the visitor's own row, the one of `/`; of a club that was started on the page: who did it
  turn             INTEGER NOT NULL DEFAULT 0, -- of an evening: how many of the played turns are over. The worker writes it
  over_at          REAL,                      -- of an evening: when it was over, or null. While it is null, a whole visit is set aside for it
  -- They read apart and write to each other (`kind` is 'apart' then: its CHECK knows three words, and SQLite changes none without a new table). Such a club
  -- has no day, no hour and no room. Ask `way_of(club)` in `server/ways.py`, never these two columns
  writes           INTEGER NOT NULL DEFAULT 0,
  empty_at         REAL,                      -- when the last of its people who had a browser left it: its link opens nothing any more. Else null
  -- Who may come in, and whether anybody may find it: `server/doors.py`, which alone says what each word means. A club that was started by invitation stays so for ever
  door             TEXT NOT NULL DEFAULT 'invited' CHECK (door IN ('invited', 'open', 'off', 'shut', 'ours')),
  about            TEXT,                      -- what it is for, in a sentence of who started it, or null. It has passed the guard before it is written here
  language         TEXT                       -- the languages of a club in which nobody is yet, like `en,kn`; else null: then those of its people count
);

CREATE TABLE IF NOT EXISTS people (
  id       INTEGER PRIMARY KEY,
  club     INTEGER NOT NULL REFERENCES clubs (id),
  inviter  INTEGER NOT NULL DEFAULT 0,
  name     TEXT NOT NULL DEFAULT '',          -- empty stays empty; each reader's page writes "Guest"
  language TEXT,                              -- null until chosen
  colour   INTEGER NOT NULL,                  -- 0 for the inviter, then 1, 2, ... in the order they came
  been     INTEGER NOT NULL DEFAULT 0,        -- they have been inside: one of the twelve that a club holds, until they are away for a day
  place    TEXT NOT NULL DEFAULT 'door' CHECK (place IN ('door', 'room', 'reading', 'paused', 'asking', 'ended', 'text')),
  line     INTEGER NOT NULL,                  -- the line being read to them; the next start begins here
  furthest INTEGER NOT NULL,                  -- the furthest line they have come to; it never goes back. Who has not
                                              -- begun stands before the part's first line
  in_book  INTEGER NOT NULL DEFAULT 0,        -- they have begun and not finished: "And then?" leads back to their line
  way      TEXT CHECK (way IN ('ear', 'eye')),  -- who reads alone: the way they used last
  stop     INTEGER NOT NULL DEFAULT 0,        -- goes up by one each time their book stops; by eye, each time they go on with it
  page     TEXT,                              -- the one page that is theirs now (the newest)
  named    INTEGER NOT NULL DEFAULT 0,        -- who started the club gave this name: it stands at the door, and waits there until a browser has it
  played   INTEGER NOT NULL DEFAULT 0,        -- one of the three whom the app plays in an evening (1 Leela, 2 Arun, 3 Dev), else 0. It counts where a page draws who is here, nowhere else
  own_road INTEGER NOT NULL DEFAULT 0,        -- of somebody in a club: their last page came to `/`, for their own book, so they are not here for the others
  home     INTEGER REFERENCES clubs (id),     -- of somebody in a club who has a book of their own at `/`: the club of one that stands for it. What they ask
                                              -- and talk there is counted for it, as before they came into the club
  book     INTEGER NOT NULL DEFAULT 1         -- the number of the book they have open at `/` (`Book.number`, book/books.py). `line`, `furthest` and `in_book` above are always
                                              -- those of the FIRST book, also while another is open: a club, an evening and a talk go by them, and never ask this one
);

-- Somebody's place in a book that is not the first. A row comes with their first "Begin" there. The three mean what they mean in `people`; place, way, stop, page and
-- language are the person's, who is in one book at a time. Only `server/places.py` reads and writes it.
CREATE TABLE IF NOT EXISTS places (
  person   INTEGER NOT NULL REFERENCES people (id),
  book     INTEGER NOT NULL,
  line     INTEGER NOT NULL,
  furthest INTEGER NOT NULL,
  in_book  INTEGER NOT NULL DEFAULT 0,
  UNIQUE (person, book)
);

-- When somebody was last there: one row for each person who ever was.
CREATE TABLE IF NOT EXISTS seen (
  person   INTEGER PRIMARY KEY REFERENCES people (id),
  at       REAL NOT NULL,                     -- when they last had a page open
  heard_at REAL,                              -- when Svaram last heard words of theirs in private. The worker writes it, never which words
  mark     TEXT                               -- of the address their newest page came from; see `addresses`
);

-- What came from one address in a day. The address stands nowhere: `mark` is made from it with the day's random key, and both are
-- deleted when the day turns.
CREATE TABLE IF NOT EXISTS addresses (
  day     TEXT NOT NULL,                      -- like 2026-12-25; it begins at five in India
  mark    TEXT NOT NULL,
  minutes REAL NOT NULL DEFAULT 0,            -- in calls, Svaram's counted
  people  INTEGER NOT NULL DEFAULT 0,         -- who became a person there
  evenings INTEGER NOT NULL DEFAULT 0,        -- evenings at the banyan tree that were begun there
  clubs   INTEGER NOT NULL DEFAULT 0,         -- clubs that were started there
  PRIMARY KEY (day, mark)
);
CREATE TABLE IF NOT EXISTS day_key (
  day TEXT PRIMARY KEY,
  key BLOB NOT NULL
);

-- How many minutes of calls each club has used up in a day, those of everybody in them added up. A day begins at five in India.
CREATE TABLE IF NOT EXISTS minutes (
  day  TEXT NOT NULL,                         -- like 2026-12-25
  club INTEGER NOT NULL REFERENCES clubs (id),
  used REAL NOT NULL,
  PRIMARY KEY (day, club)
);

-- One row for each browser that has proved to be a person.
CREATE TABLE IF NOT EXISTS browsers (
  secret_hash TEXT PRIMARY KEY,
  person      INTEGER NOT NULL REFERENCES people (id)
);

-- One row for each press on "Ask a question". The server writes it; the worker reads it.
-- `line` is read ONCE, at the press: the check, the answer and the store all use this one.
CREATE TABLE IF NOT EXISTS asks (
  id         INTEGER PRIMARY KEY,
  number     INTEGER NOT NULL UNIQUE,
  person     INTEGER NOT NULL REFERENCES people (id),
  stop       INTEGER NOT NULL,                -- people.stop at the press: which pause this is
  line       INTEGER NOT NULL,
  language   TEXT NOT NULL,
  pressed_at REAL NOT NULL,
  way        TEXT NOT NULL DEFAULT 'ear' CHECK (way IN ('ear', 'eye')),  -- by eye it is answered in writing
  typed      INTEGER,                         -- of a question in writing: the page's own number for it, else null
  UNIQUE (person, typed)
);

-- PRIVATE: what one person asked and was told. Only code in `worker/` writes and reads this table: the worker, and
-- `worker/written.py`, which runs in the server's process for the questions in writing. No other code names it.
CREATE TABLE IF NOT EXISTS questions (
  id          INTEGER PRIMARY KEY,
  number      INTEGER NOT NULL UNIQUE,
  ask         INTEGER NOT NULL REFERENCES asks (id),
  person      INTEGER NOT NULL REFERENCES people (id),
  heard       TEXT NOT NULL,
  heard_at    REAL NOT NULL,
  kind        TEXT,                           -- answer, line, not_told, not_heard, held, no_check; null while thinking
  answer      TEXT,
  answered_at REAL,
  rests_on    INTEGER,                        -- the book's line that stands under an answer in writing, or null
  sound       TEXT UNIQUE,                    -- the word of its address `/said/<word>`, or null
  -- For the card of this question (worker/smaran/own.py). An answer that was given aloud was not proved: the question is asked once more, in writing,
  -- and never a second time, whatever comes of it.
  again       TEXT CHECK (again IN ('begun', 'answer', 'line', 'none')),  -- null: not asked again; begun: paid for, and nothing has come (yet)
  again_text  TEXT,                           -- the answer that came then; the card shows this one
  again_line  INTEGER,                        -- the book's line under it, or null
  card_word   TEXT UNIQUE                     -- the word at which its card is read aloud, `/said/<word>/front` and `/said/<word>/back`, or null
);

-- A discussion is a state of the club's one room: whoever is in the room while it is open is in it.
CREATE TABLE IF NOT EXISTS discussions (
  id        INTEGER PRIMARY KEY,
  number    INTEGER NOT NULL UNIQUE,
  club      INTEGER NOT NULL REFERENCES clubs (id),
  asked_by  INTEGER NOT NULL REFERENCES people (id),
  line      INTEGER NOT NULL,                 -- how far it goes: the least furthest line of those who are in it, written anew when somebody comes or goes
  opened_at REAL NOT NULL,
  ended_at  REAL,                             -- null while it is open
  why       TEXT CHECK (why IN ('one_left', 'nobody_came', 'quiet', 'too_long')),
  heard_at  REAL,                             -- when Svaram last heard words here. The worker writes it, never which words
  spoken    INTEGER NOT NULL DEFAULT 0        -- something stands in `said`. The worker writes it with the first row there
);
CREATE UNIQUE INDEX IF NOT EXISTS one_open_discussion ON discussions (club) WHERE ended_at IS NULL;

-- Who was in it, from when to when. Whoever leaves and comes back has two rows.
CREATE TABLE IF NOT EXISTS attendances (
  discussion INTEGER NOT NULL REFERENCES discussions (id),
  person     INTEGER NOT NULL REFERENCES people (id),
  came_at    REAL NOT NULL,
  left_at    REAL
);
CREATE INDEX IF NOT EXISTS attendances_of ON attendances (discussion, person);

-- Who was asked to come, and until when the invitation stands open on their page. What they answered is told to nobody.
CREATE TABLE IF NOT EXISTS invitations (
  discussion INTEGER NOT NULL REFERENCES discussions (id),
  person     INTEGER NOT NULL REFERENCES people (id),
  until      REAL NOT NULL,
  PRIMARY KEY (discussion, person)
);

-- PRIVATE to the worker's program: what was said in a discussion, in English, one row each, in order. As with `questions`,
-- no code of the server's touches it. See worker/handover.py.
CREATE TABLE IF NOT EXISTS said (
  id         INTEGER PRIMARY KEY,
  discussion INTEGER NOT NULL REFERENCES discussions (id),
  person     INTEGER REFERENCES people (id),  -- null: Svaram
  kind       TEXT NOT NULL CHECK (kind IN ('remark', 'question', 'answer', 'fact', 'fixed')),
  english    TEXT NOT NULL,                   -- of a fact: that the book has it this way, and the book's line in quotation marks
  line       INTEGER,                         -- of a fact put right: the book's line that settles it
  about      INTEGER REFERENCES said (id),    -- of what Svaram said: the remark or the question it belongs to
  said_at    REAL NOT NULL
);

-- The cards of one person: those of the night, once they have finished it, and what they asked. When each comes back is here; what stands on it is in
-- the book's file of cards (book/cards.py) or in `questions`, which worker/smaran/own.py reads for it. Days are dates in India, like 2026-12-25.
CREATE TABLE IF NOT EXISTS my_cards (
  id       INTEGER PRIMARY KEY,
  number   INTEGER NOT NULL UNIQUE,           -- random; the only name of the card that a page is told
  person   INTEGER NOT NULL REFERENCES people (id),
  card     INTEGER,                           -- the number of a card in the book's file, or null
  question INTEGER REFERENCES questions (number),  -- or the question of theirs that it shows
  given    TEXT NOT NULL,                     -- the day on which they got it; of a question that was answered aloud: the day it was asked again
  rung     INTEGER NOT NULL DEFAULT 0,        -- how far on the ladder (server/smaran/days.py)
  due      TEXT NOT NULL,                     -- the day on which it comes
  pressed  TEXT,                              -- the day of the last "I forgot" or "I remembered"; null: never
  CHECK ((card IS NULL) <> (question IS NULL)),
  UNIQUE (person, card),
  UNIQUE (person, question)
);

-- A letter: a few lines that somebody of a club wrote to the others after a night. ONLY `server/letters_kept.py` reads or writes this table and the two after it.
CREATE TABLE IF NOT EXISTS letters (
  id       INTEGER PRIMARY KEY,
  number   INTEGER NOT NULL UNIQUE,           -- random; the only name of the letter that a page is told
  club     INTEGER NOT NULL REFERENCES clubs (id),
  night    INTEGER NOT NULL DEFAULT 1,
  person   INTEGER REFERENCES people (id),    -- who wrote it, while they are in the club. Null once they have left or their name was freed: then it is nobody's "You"
  name     TEXT NOT NULL,                     -- as at the sending: they may leave, and another take the name
  figure   INTEGER NOT NULL,
  language TEXT NOT NULL,                     -- the one it was written in
  words    TEXT NOT NULL,                     -- as they wrote it, cleaned. Emptied when it is taken back
  typed    INTEGER NOT NULL,                  -- the page's own random number of it: the same press twice is one letter
  sent_at  REAL NOT NULL,
  back_at  REAL,                              -- when it was taken back, or null. The row stays, for the day's count and a late press
  UNIQUE (person, typed)
);

-- A letter in another language than its own. A row is there from the first asking on; `words` is null until it came right.
CREATE TABLE IF NOT EXISTS letter_words (
  letter   INTEGER NOT NULL REFERENCES letters (id),
  language TEXT NOT NULL,
  words    TEXT,
  tries    INTEGER NOT NULL DEFAULT 0,        -- of the day of `tried_at` in India: they count anew each day
  tried_at REAL,                              -- the last asking, a try or not
  put_at   REAL,                              -- when it came right
  UNIQUE (letter, language)
);

-- The newest letter that stood there when somebody last had the club's page: what came after it lights the lamp at Club.
CREATE TABLE IF NOT EXISTS letters_seen (
  person   INTEGER NOT NULL REFERENCES people (id),
  club     INTEGER NOT NULL REFERENCES clubs (id),
  letter   INTEGER NOT NULL,                  -- `letters.id`, or 0
  UNIQUE (person, club)
);

-- The five tables from here on are not used: they are kept for the cards of a talk, which nobody gets yet.
-- Cards that are wanted: from a person's night or from a discussion.
CREATE TABLE IF NOT EXISTS card_sets (
  id         INTEGER PRIMARY KEY,
  person     INTEGER REFERENCES people (id),  -- whose night it was, or null
  discussion INTEGER UNIQUE REFERENCES discussions (id),
  line       INTEGER NOT NULL,                -- no card uses a line after this one
  -- late: it did not work, and is tried again when the worker next starts; failed: that was the third time; none: all dropped
  state      TEXT NOT NULL DEFAULT 'wanted' CHECK (state IN ('wanted', 'late', 'made', 'none', 'failed')),
  tries      INTEGER NOT NULL DEFAULT 0,      -- how often the making was begun
  wanted_at  REAL NOT NULL,
  CHECK ((person IS NULL) <> (discussion IS NULL))
);
CREATE UNIQUE INDEX IF NOT EXISTS one_night_a_person ON card_sets (person) WHERE person IS NOT NULL;

CREATE TABLE IF NOT EXISTS cards (
  id       INTEGER PRIMARY KEY,
  card_set INTEGER NOT NULL REFERENCES card_sets (id),
  line     INTEGER NOT NULL                   -- the book's line on which it rests; each reader is shown it in their language
);

CREATE TABLE IF NOT EXISTS card_texts (
  card     INTEGER NOT NULL REFERENCES cards (id),
  language TEXT NOT NULL,
  question TEXT NOT NULL,
  title    TEXT NOT NULL,
  points   TEXT NOT NULL,                     -- two or three sentences, each on a line of its own
  PRIMARY KEY (card, language)
);

-- One person's copy of a card, and when it comes back.
CREATE TABLE IF NOT EXISTS held_cards (
  id     INTEGER PRIMARY KEY,
  number INTEGER NOT NULL UNIQUE,
  person INTEGER NOT NULL REFERENCES people (id),
  card   INTEGER NOT NULL REFERENCES cards (id),
  days   INTEGER,                             -- how many it was sent away for the last time; 0 after "I forgot"; null: new
  due_at REAL,                                -- null: new
  UNIQUE (person, card)
);

-- "Read it to me": the voice of one side of a card in one language, for everybody who holds the card. Made at the first press.
CREATE TABLE IF NOT EXISTS card_sounds (
  card     INTEGER NOT NULL REFERENCES cards (id),
  side     TEXT NOT NULL CHECK (side IN ('question', 'idea')),
  language TEXT NOT NULL,
  word     TEXT NOT NULL UNIQUE,              -- long and random: the file's name, and all there is of its address
  state    TEXT NOT NULL DEFAULT 'wanted' CHECK (state IN ('wanted', 'made', 'failed')),
  PRIMARY KEY (card, side, language)
);
