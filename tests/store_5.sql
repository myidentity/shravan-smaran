-- A store of version 5, written by the code of a32f6b1 with made-up people and made-up secrets, as `sqlite3` dumps it (tests/test_bring_over.py).
-- alone in mid-book: person 1: made-up-secret-02-xxxxxxxxxxxxxxxxxxxx
-- alone, has finished: person 2: made-up-secret-05-xxxxxxxxxxxxxxxxxxxx
-- the club's link: person 3: made-up-secret-07-xxxxxxxxxxxxxxxxxxxx
-- the inviter's key: person None: made-up-secret-08-xxxxxxxxxxxxxxxxxxxx
-- in the club: the inviter: person 3: made-up-secret-09-xxxxxxxxxxxxxxxxxxxx
-- in the club: Vasant: person 4: made-up-secret-10-xxxxxxxxxxxxxxxxxxxx
-- in the club: Kamala: person 5: made-up-secret-11-xxxxxxxxxxxxxxxxxxxx
PRAGMA user_version = 5;
BEGIN TRANSACTION;
CREATE TABLE addresses (
  day     TEXT NOT NULL,                      -- like 2026-12-25; it begins at five in India
  mark    TEXT NOT NULL,
  minutes REAL NOT NULL DEFAULT 0,            -- in calls, Svaram's counted
  people  INTEGER NOT NULL DEFAULT 0,         -- who became a person there
  PRIMARY KEY (day, mark)
);
INSERT INTO "addresses" VALUES('2027-01-15','a-mark',0.0,2);
CREATE TABLE asks (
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
INSERT INTO "asks" VALUES(1,120202919000072,1,1,290,'en',1800025200.0,'ear',NULL);
INSERT INTO "asks" VALUES(2,137996165795891,2,1,354,'kn',1800025200.0,'eye',NULL);
CREATE TABLE attendances (
  discussion INTEGER NOT NULL REFERENCES discussions (id),
  person     INTEGER NOT NULL REFERENCES people (id),
  came_at    REAL NOT NULL,
  left_at    REAL
);
INSERT INTO "attendances" VALUES(1,3,1800111605.0,1800111605.0);
INSERT INTO "attendances" VALUES(1,4,1800111605.0,1800111605.0);
CREATE TABLE browsers (
  secret_hash TEXT PRIMARY KEY,
  person      INTEGER NOT NULL REFERENCES people (id)
);
INSERT INTO "browsers" VALUES('81a46a8cab00ea8c803eba65e82b783ed51d477e08d8e16af3845ff209e99a09',1);
INSERT INTO "browsers" VALUES('b37517c38048449acc3bce2928c538da092e2f0c5f818f701f3eed73851d2f00',2);
INSERT INTO "browsers" VALUES('ac20e4cdac4b8a975d089db46e6bfa4889160745245c79d90a4b66b22c0f6f19',3);
INSERT INTO "browsers" VALUES('c9ba4fcd2d62a5c021381c4b8287f1ea901144e2c0164e39ca8a59e71f1a791b',4);
INSERT INTO "browsers" VALUES('25b86752c357f02bc60847a51e2418f4d79b9b1db9e411149ae38fb8cf85f4f7',5);
CREATE TABLE card_sets (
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
CREATE TABLE card_sounds (
  card     INTEGER NOT NULL REFERENCES cards (id),
  side     TEXT NOT NULL CHECK (side IN ('question', 'idea')),
  language TEXT NOT NULL,
  word     TEXT NOT NULL UNIQUE,              -- long and random: the file's name, and all there is of its address
  state    TEXT NOT NULL DEFAULT 'wanted' CHECK (state IN ('wanted', 'made', 'failed')),
  PRIMARY KEY (card, side, language)
);
CREATE TABLE card_texts (
  card     INTEGER NOT NULL REFERENCES cards (id),
  language TEXT NOT NULL,
  question TEXT NOT NULL,
  title    TEXT NOT NULL,
  points   TEXT NOT NULL,                     -- two or three sentences, each on a line of its own
  PRIMARY KEY (card, language)
);
CREATE TABLE cards (
  id       INTEGER PRIMARY KEY,
  card_set INTEGER NOT NULL REFERENCES card_sets (id),
  line     INTEGER NOT NULL                   -- the book's line on which it rests; each reader is shown it in their language
);
CREATE TABLE clubs (
  id               INTEGER PRIMARY KEY,
  link             TEXT NOT NULL UNIQUE,      -- the long random part of the club's address
  name             TEXT NOT NULL,
  hour             REAL,                      -- when the club meets this evening, or null
  inviter_key_hash TEXT NOT NULL,             -- of the secret in the inviter's own address
  count_by         INTEGER REFERENCES people (id),  -- who started the count that runs now, or null
  count_ends       REAL,                      -- when it ends, or null
  made_at          REAL NOT NULL,
  alone            INTEGER NOT NULL DEFAULT 0 -- the book of one person who came to `/`: its link opens nothing, nobody can come in
);
INSERT INTO "clubs" VALUES(1,'made-up-secret-01-xxxxxxxxxxxxxxxxxxxx','',NULL,'c8d930a30f7e4c339be0491f8a8775f6610fd1d4edff445ad8275a441c49332d',NULL,NULL,1800025200.0,1);
INSERT INTO "clubs" VALUES(2,'made-up-secret-04-xxxxxxxxxxxxxxxxxxxx','',NULL,'51c822f90dd2968abff94f5d56d2ba5173d3816727535cfbe4b2dd14a796c85f',NULL,NULL,1800025200.0,1);
INSERT INTO "clubs" VALUES(3,'made-up-secret-07-xxxxxxxxxxxxxxxxxxxx','The well readers',NULL,'498814417ad28a0885d3c97039202f44589e60cfee10fbb47b7881eaa93b291a',NULL,NULL,1800111600.0,0);
CREATE TABLE day_key (
  day TEXT PRIMARY KEY,
  key BLOB NOT NULL
);
INSERT INTO "day_key" VALUES('2027-01-15',X'3030303030303030303030303030303030303030303030303030303030303030');
CREATE TABLE discussions (
  id        INTEGER PRIMARY KEY,
  number    INTEGER NOT NULL UNIQUE,
  club      INTEGER NOT NULL REFERENCES clubs (id),
  asked_by  INTEGER NOT NULL REFERENCES people (id),
  line      INTEGER NOT NULL,                 -- the asker's furthest line at that moment. Written once; it never moves
  opened_at REAL NOT NULL,
  ended_at  REAL,                             -- null while it is open
  why       TEXT CHECK (why IN ('one_left', 'nobody_came', 'quiet', 'too_long')),
  heard_at  REAL,                             -- when Svaram last heard words here. The worker writes it, never which words
  spoken    INTEGER NOT NULL DEFAULT 0        -- something stands in `said`. The worker writes it with the first row there
);
INSERT INTO "discussions" VALUES(1,226858038267189,3,3,280,1800111605.0,1800111605.0,'one_left',NULL,1);
CREATE TABLE held_cards (
  id     INTEGER PRIMARY KEY,
  number INTEGER NOT NULL UNIQUE,
  person INTEGER NOT NULL REFERENCES people (id),
  card   INTEGER NOT NULL REFERENCES cards (id),
  days   INTEGER,                             -- how many it was sent away for the last time; 0 after "I forgot"; null: new
  due_at REAL,                                -- null: new
  UNIQUE (person, card)
);
CREATE TABLE invitations (
  discussion INTEGER NOT NULL REFERENCES discussions (id),
  person     INTEGER NOT NULL REFERENCES people (id),
  until      REAL NOT NULL,
  PRIMARY KEY (discussion, person)
);
INSERT INTO "invitations" VALUES(1,5,1800111635.0);
CREATE TABLE minutes (
  day  TEXT NOT NULL,                         -- like 2026-12-25
  club INTEGER NOT NULL REFERENCES clubs (id),
  used REAL NOT NULL,
  PRIMARY KEY (day, club)
);
INSERT INTO "minutes" VALUES('2027-01-15',3,12.5);
INSERT INTO "minutes" VALUES('2027-01-15',1,3.0);
CREATE TABLE my_cards (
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
INSERT INTO "my_cards" VALUES(1,232525236233840,2,9,NULL,'2027-01-15',0,'2027-01-17','2027-01-16');
INSERT INTO "my_cards" VALUES(2,138894752375554,2,1,NULL,'2027-01-15',1,'2027-01-19','2027-01-16');
INSERT INTO "my_cards" VALUES(3,81955980893042,2,8,NULL,'2027-01-15',0,'2027-01-15',NULL);
INSERT INTO "my_cards" VALUES(4,117823334920587,2,NULL,81388060214101,'2027-01-15',0,'2027-01-16',NULL);
CREATE TABLE people (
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
  page     TEXT                               -- the one page that is theirs now (the newest)
);
INSERT INTO "people" VALUES(1,1,1,'','en',0,0,'paused',290,290,0,'ear',1,'page-alone in mid-book');
INSERT INTO "people" VALUES(2,2,1,'','kn',0,0,'text',344,354,0,'eye',0,'page-alone, has finished');
INSERT INTO "people" VALUES(3,3,1,'Sunanda','en',0,1,'room',280,280,1,NULL,1,'page-inviter');
INSERT INTO "people" VALUES(4,3,0,'Vasant','kn',1,1,'door',300,300,1,NULL,1,'page-Vasant');
INSERT INTO "people" VALUES(5,3,0,'Kamala','en',2,1,'reading',252,252,1,NULL,0,'page-Kamala');
CREATE TABLE questions (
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
INSERT INTO "questions" VALUES(1,168458428625279,1,1,'Who was ill?',1800025200.0,'answer','Under the mat.',1800025200.0,NULL,NULL,NULL,NULL,NULL,NULL);
INSERT INTO "questions" VALUES(2,81388060214101,2,2,'ಪುಂಡಲೀಕ ಯಾರು?',1800025200.0,'answer','Under the mat.',1800025200.0,339,NULL,NULL,NULL,NULL,'made-up-secret-06-xxxxxxxxxxxxxxxxxxxx');
CREATE TABLE said (
  id         INTEGER PRIMARY KEY,
  discussion INTEGER NOT NULL REFERENCES discussions (id),
  person     INTEGER REFERENCES people (id),  -- null: Svaram
  kind       TEXT NOT NULL CHECK (kind IN ('remark', 'question', 'answer', 'fact', 'fixed')),
  english    TEXT NOT NULL,                   -- of a fact: that the book has it this way, and the book's line in quotation marks
  line       INTEGER,                         -- of a fact put right: the book's line that settles it
  about      INTEGER REFERENCES said (id),    -- of what Svaram said: the remark or the question it belongs to
  said_at    REAL NOT NULL
);
INSERT INTO "said" VALUES(1,1,4,'remark','His mother had broken her leg.',NULL,NULL,1800111605.0);
INSERT INTO "said" VALUES(2,1,NULL,'fact','The book has it this way: "My mother was ill with malaria."',256,1,1800111605.0);
CREATE TABLE seen (
  person   INTEGER PRIMARY KEY REFERENCES people (id),
  at       REAL NOT NULL,                     -- when they last had a page open
  heard_at REAL,                              -- when Svaram last heard words of theirs in private. The worker writes it, never which words
  mark     TEXT                               -- of the address their newest page came from; see `addresses`
);
INSERT INTO "seen" VALUES(1,1800025200.0,NULL,'a-mark');
INSERT INTO "seen" VALUES(2,1800025200.0,NULL,'a-mark');
INSERT INTO "seen" VALUES(3,1800111600.0,NULL,NULL);
INSERT INTO "seen" VALUES(4,1800111600.0,NULL,NULL);
INSERT INTO "seen" VALUES(5,1800111600.0,NULL,NULL);
CREATE UNIQUE INDEX one_open_discussion ON discussions (club) WHERE ended_at IS NULL;
CREATE INDEX attendances_of ON attendances (discussion, person);
CREATE UNIQUE INDEX one_night_a_person ON card_sets (person) WHERE person IS NOT NULL;
COMMIT;
