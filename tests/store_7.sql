-- A store of version 7, written by the code of 81a7258 with made-up people and made-up secrets, as `sqlite3` dumps it (tests/test_bring_over.py).
-- alone in mid-book: person 1: made-up-secret-02-xxxxxxxxxxxxxxxxxxxx
-- alone, has finished: person 2: made-up-secret-05-xxxxxxxxxxxxxxxxxxxx
-- the link of the club that reads together: person None: made-up-secret-07-xxxxxxxxxxxxxxxxxxxx
-- the inviter's key: person None: made-up-secret-08-xxxxxxxxxxxxxxxxxxxx
-- together: Sunanda: person 3: made-up-secret-09-xxxxxxxxxxxxxxxxxxxx
-- together: Vasant: person 4: made-up-secret-10-xxxxxxxxxxxxxxxxxxxx
-- together: Kamala: person 5: made-up-secret-11-xxxxxxxxxxxxxxxxxxxx
-- apart: Meera, on her own road: person 6: made-up-secret-14-xxxxxxxxxxxxxxxxxxxx
-- the link of the club that reads apart: person None: made-up-secret-15-xxxxxxxxxxxxxxxxxxxx
-- apart: Asha: person 7: made-up-secret-17-xxxxxxxxxxxxxxxxxxxx
-- apart: Ravi, a name that waits: person 8: None
-- has been at an open evening: person 9: made-up-secret-20-xxxxxxxxxxxxxxxxxxxx
-- alone, in the middle of Night Two: person 14: made-up-secret-25-xxxxxxxxxxxxxxxxxxxx
-- alone, has finished both and hears One again: person 15: made-up-secret-28-xxxxxxxxxxxxxxxxxxxx
-- writes: Usha, who started it: person 16: made-up-secret-32-xxxxxxxxxxxxxxxxxxxx
-- the link of the club that writes: person None: made-up-secret-33-xxxxxxxxxxxxxxxxxxxx
-- writes: Mohan: person 17: made-up-secret-35-xxxxxxxxxxxxxxxxxxxx
PRAGMA user_version = 7;
BEGIN TRANSACTION;
CREATE TABLE addresses (
  day     TEXT NOT NULL,                      -- like 2026-12-25; it begins at five in India
  mark    TEXT NOT NULL,
  minutes REAL NOT NULL DEFAULT 0,            -- in calls, Svaram's counted
  people  INTEGER NOT NULL DEFAULT 0,         -- who became a person there
  evenings INTEGER NOT NULL DEFAULT 0,        -- evenings at the banyan tree that were begun there
  clubs   INTEGER NOT NULL DEFAULT 0,         -- clubs that were started there
  PRIMARY KEY (day, mark)
);
INSERT INTO "addresses" VALUES('2027-01-15','a-mark',0.0,7,0,0);
INSERT INTO "addresses" VALUES('2027-01-16','a-mark',0.0,0,1,1);
INSERT INTO "addresses" VALUES('2027-01-17','a-mark',0.0,0,0,1);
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
INSERT INTO "asks" VALUES(1,82157094060580,1,1,290,'en',1800025200.0,'ear',NULL);
INSERT INTO "asks" VALUES(2,265318039190837,2,1,354,'kn',1800025200.0,'eye',NULL);
INSERT INTO "asks" VALUES(3,91287135384960,14,1,401,'en',1800111730.0,'ear',NULL);
INSERT INTO "asks" VALUES(4,111371684170185,15,1,463,'kn',1800111730.0,'eye',NULL);
CREATE TABLE attendances (
  discussion INTEGER NOT NULL REFERENCES discussions (id),
  person     INTEGER NOT NULL REFERENCES people (id),
  came_at    REAL NOT NULL,
  left_at    REAL
);
INSERT INTO "attendances" VALUES(1,3,1800111605.0,1800111665.0);
INSERT INTO "attendances" VALUES(1,4,1800111605.0,1800111665.0);
INSERT INTO "attendances" VALUES(2,10,1800111670.0,1800111730.0);
CREATE TABLE browsers (
  secret_hash TEXT PRIMARY KEY,
  person      INTEGER NOT NULL REFERENCES people (id)
);
INSERT INTO "browsers" VALUES('81a46a8cab00ea8c803eba65e82b783ed51d477e08d8e16af3845ff209e99a09',1);
INSERT INTO "browsers" VALUES('b37517c38048449acc3bce2928c538da092e2f0c5f818f701f3eed73851d2f00',2);
INSERT INTO "browsers" VALUES('ac20e4cdac4b8a975d089db46e6bfa4889160745245c79d90a4b66b22c0f6f19',3);
INSERT INTO "browsers" VALUES('c9ba4fcd2d62a5c021381c4b8287f1ea901144e2c0164e39ca8a59e71f1a791b',4);
INSERT INTO "browsers" VALUES('25b86752c357f02bc60847a51e2418f4d79b9b1db9e411149ae38fb8cf85f4f7',5);
INSERT INTO "browsers" VALUES('96ebd6a509987cc5cc905d0b9e3d3cd6d510d4c5dd45d3955b71b1968c8b49be',6);
INSERT INTO "browsers" VALUES('b76361dcfcb42b6146f05e5341d9e5c48aa7cea9f029ba36500ea557baaa4fa7',7);
INSERT INTO "browsers" VALUES('5ffe79c91ab56ea2e187b803218517a9162c90d439f7d492edefc2c585c3f7ac',9);
INSERT INTO "browsers" VALUES('4a37f9d687fae967b3c6463f20d6fa03d46d4d41f063cdd161137664bc1e2c5b',14);
INSERT INTO "browsers" VALUES('36a9bc1df0de1c4fae08bb74d3916505e14f804bf76114237fbd601cf76657cc',15);
INSERT INTO "browsers" VALUES('5bfeea091482570df745032c91f41731e76e78c9650691792abd429397da3cc4',16);
INSERT INTO "browsers" VALUES('a7c07536c2d8dc72b2becc11fb8843efb6ef08a88cde0b897044987ca1dbd645',17);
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
  empty_at         REAL                       -- when the last of its people who had a browser left it: its link opens nothing any more. Else null
);
INSERT INTO "clubs" VALUES(1,'made-up-secret-00-xxxxxxxxxxxxxxxxxxxx','',NULL,'531eca77c69cf06952d82a3c13b1ce637ec030bba1d97da944c079966a75cbff',NULL,NULL,1800025200.0,1,'together',NULL,0,NULL,0,NULL);
INSERT INTO "clubs" VALUES(2,'made-up-secret-03-xxxxxxxxxxxxxxxxxxxx','',NULL,'eaa8649467ea68b3a07af8f3fc99cd70ff989957ab5d9567e8ed783073e231fb',NULL,NULL,1800025200.0,1,'together',NULL,0,NULL,0,NULL);
INSERT INTO "clubs" VALUES(3,'made-up-secret-07-xxxxxxxxxxxxxxxxxxxx','The well readers',NULL,'498814417ad28a0885d3c97039202f44589e60cfee10fbb47b7881eaa93b291a',NULL,NULL,1800111600.0,0,'together',NULL,0,NULL,0,NULL);
INSERT INTO "clubs" VALUES(4,'made-up-secret-12-xxxxxxxxxxxxxxxxxxxx','',NULL,'d01658554e8cd7ab37c1ac9ea5161ff63c7dcb1c0bb0f47de9c2e720c3e63f6c',NULL,NULL,1800111665.0,1,'together',NULL,0,NULL,0,NULL);
INSERT INTO "clubs" VALUES(5,'made-up-secret-15-xxxxxxxxxxxxxxxxxxxx','Rain on Sunday',1800282600.0,'be8b72c18088c65fa5f140ce56628949b539e7738c5b5cd54897982c78dd1cdd',NULL,NULL,1800111665.0,0,'apart',6,0,NULL,0,NULL);
INSERT INTO "clubs" VALUES(6,'made-up-secret-18-xxxxxxxxxxxxxxxxxxxx','',NULL,'456ef6d929171ead1aecdfbce3b291afd17e34a8d6ea088e4a2347097b0eb0cb',NULL,NULL,1800111665.0,1,'together',NULL,0,NULL,0,NULL);
INSERT INTO "clubs" VALUES(7,'made-up-secret-22-xxxxxxxxxxxxxxxxxxxx','',NULL,'89cfe8d2a8313d07ee4a87a63726e69635bdb7e43f6a4cc6f6c87b27c60ce01c',NULL,NULL,1800111665.0,0,'evening',9,0,1800111730.0,0,NULL);
INSERT INTO "clubs" VALUES(8,'made-up-secret-23-xxxxxxxxxxxxxxxxxxxx','',NULL,'c68faf1e408c648f6ee37d6d89494b063683f992db3801856edbfd9afd9e60f1',NULL,NULL,1800111730.0,1,'together',NULL,0,NULL,0,NULL);
INSERT INTO "clubs" VALUES(9,'made-up-secret-26-xxxxxxxxxxxxxxxxxxxx','',NULL,'f78a316d6fe43186e31277a9124d8af32f52da3a70973b187b3330bafb278229',NULL,NULL,1800111730.0,1,'together',NULL,0,NULL,0,NULL);
INSERT INTO "clubs" VALUES(10,'made-up-secret-30-xxxxxxxxxxxxxxxxxxxx','',NULL,'4d7b2217f1efb9d7b22b80a7aaad4b5b1f89bcda182897a4e4e47d00a5969793',NULL,NULL,1800198130.0,1,'together',NULL,0,NULL,0,NULL);
INSERT INTO "clubs" VALUES(11,'made-up-secret-33-xxxxxxxxxxxxxxxxxxxx','The far cousins',NULL,'e23dac5c8ebd2b1340c18a27a1361bbb7bce593a2301f21b7f3d5316d1ec2d4c',NULL,NULL,1800198130.0,0,'apart',16,0,NULL,1,NULL);
INSERT INTO "clubs" VALUES(12,'made-up-secret-36-xxxxxxxxxxxxxxxxxxxx','',NULL,'850ce656918364cb3f900e3e40091daca2e1d30993ec634db5af373f0b9c361a',NULL,NULL,1800198130.0,1,'together',NULL,0,NULL,0,NULL);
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
  line      INTEGER NOT NULL,                 -- how far it goes: the least furthest line of those who are in it, written anew when somebody comes or goes
  opened_at REAL NOT NULL,
  ended_at  REAL,                             -- null while it is open
  why       TEXT CHECK (why IN ('one_left', 'nobody_came', 'quiet', 'too_long')),
  heard_at  REAL,                             -- when Svaram last heard words here. The worker writes it, never which words
  spoken    INTEGER NOT NULL DEFAULT 0        -- something stands in `said`. The worker writes it with the first row there
);
INSERT INTO "discussions" VALUES(1,56723342001315,3,3,280,1800111605.0,1800111665.0,'one_left',NULL,1);
INSERT INTO "discussions" VALUES(2,158871377067494,7,10,354,1800111670.0,1800111730.0,'quiet',NULL,1);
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
CREATE TABLE letter_words (
  letter   INTEGER NOT NULL REFERENCES letters (id),
  language TEXT NOT NULL,
  words    TEXT,
  tries    INTEGER NOT NULL DEFAULT 0,        -- of the day of `tried_at` in India: they count anew each day
  tried_at REAL,                              -- the last asking, a try or not
  put_at   REAL,                              -- when it came right
  UNIQUE (letter, language)
);
INSERT INTO "letter_words" VALUES(1,'kn','ನಾನೂ ಇಂಥ ಮರ ಸುತ್ತಿದ್ದೆ.',1,1800198130.0,1800198130.0);
CREATE TABLE letters (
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
INSERT INTO "letters" VALUES(1,25118218800838,11,1,16,'Usha',4,'en','I walked round such a tree with my aunt.',1001,1800198130.0,NULL);
INSERT INTO "letters" VALUES(2,257737818846215,11,1,16,'Usha',4,'en','',1002,1800198130.0,1800198130.0);
INSERT INTO "letters" VALUES(3,247060658734633,11,2,17,'Mohan',5,'kn','ನಮ್ಮ ಊರಿನ ಬಂದರು ನೆನಪಾಯಿತು.',1003,1800198190.0,NULL);
CREATE TABLE letters_seen (
  person   INTEGER NOT NULL REFERENCES people (id),
  club     INTEGER NOT NULL REFERENCES clubs (id),
  letter   INTEGER NOT NULL,                  -- `letters.id`, or 0
  UNIQUE (person, club)
);
INSERT INTO "letters_seen" VALUES(17,11,2);
INSERT INTO "letters_seen" VALUES(16,11,3);
CREATE TABLE minutes (
  day  TEXT NOT NULL,                         -- like 2026-12-25
  club INTEGER NOT NULL REFERENCES clubs (id),
  used REAL NOT NULL,
  PRIMARY KEY (day, club)
);
INSERT INTO "minutes" VALUES('2027-01-15',3,12.5);
INSERT INTO "minutes" VALUES('2027-01-15',1,3.0);
INSERT INTO "minutes" VALUES('2027-01-15',7,4.0);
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
INSERT INTO "my_cards" VALUES(1,251812318097528,2,9,NULL,'2027-01-15',0,'2027-01-17','2027-01-16');
INSERT INTO "my_cards" VALUES(2,205520991192765,2,1,NULL,'2027-01-15',1,'2027-01-19','2027-01-16');
INSERT INTO "my_cards" VALUES(3,17596380209753,2,8,NULL,'2027-01-15',0,'2027-01-15',NULL);
INSERT INTO "my_cards" VALUES(4,233219347464579,2,NULL,1029331592853,'2027-01-15',0,'2027-01-16',NULL);
INSERT INTO "my_cards" VALUES(5,81299807071763,9,9,NULL,'2027-01-16',0,'2027-01-16',NULL);
INSERT INTO "my_cards" VALUES(6,10434034810843,9,1,NULL,'2027-01-16',0,'2027-01-16',NULL);
INSERT INTO "my_cards" VALUES(7,151568057570981,9,8,NULL,'2027-01-16',0,'2027-01-16',NULL);
INSERT INTO "my_cards" VALUES(8,257210330250127,14,9,NULL,'2027-01-16',0,'2027-01-16',NULL);
INSERT INTO "my_cards" VALUES(9,156453827275736,14,1,NULL,'2027-01-16',0,'2027-01-16',NULL);
INSERT INTO "my_cards" VALUES(10,226058677957491,14,8,NULL,'2027-01-16',0,'2027-01-16',NULL);
INSERT INTO "my_cards" VALUES(11,205040062655302,15,9,NULL,'2027-01-16',0,'2027-01-16',NULL);
INSERT INTO "my_cards" VALUES(12,213989097563106,15,1,NULL,'2027-01-16',0,'2027-01-16',NULL);
INSERT INTO "my_cards" VALUES(13,111829301510341,15,8,NULL,'2027-01-16',0,'2027-01-16',NULL);
INSERT INTO "my_cards" VALUES(14,269532194330014,15,11,NULL,'2027-01-16',0,'2027-01-16',NULL);
INSERT INTO "my_cards" VALUES(15,79200479678353,15,18,NULL,'2027-01-16',0,'2027-01-16',NULL);
INSERT INTO "my_cards" VALUES(16,54512483939366,15,17,NULL,'2027-01-16',0,'2027-01-16',NULL);
INSERT INTO "my_cards" VALUES(17,37612530685331,15,NULL,190739359634075,'2027-01-16',0,'2027-01-17',NULL);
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
  page     TEXT,                              -- the one page that is theirs now (the newest)
  named    INTEGER NOT NULL DEFAULT 0,        -- who started the club gave this name: it stands at the door, and waits there until a browser has it
  played   INTEGER NOT NULL DEFAULT 0,        -- one of the three whom the app plays in an evening (1 Leela, 2 Arun, 3 Dev), else 0. It counts where a page draws who is here, nowhere else
  own_road INTEGER NOT NULL DEFAULT 0,        -- of somebody in a club: their last page came to `/`, for their own book, so they are not here for the others
  home     INTEGER REFERENCES clubs (id)      -- of somebody in a club who has a book of their own at `/`: the club of one that stands for it. What they ask
                                              -- and talk there is counted for it, as before they came into the club
);
INSERT INTO "people" VALUES(1,1,1,'','en',0,0,'paused',290,290,1,'ear',1,'page-alone in mid-book',0,0,0,NULL);
INSERT INTO "people" VALUES(2,2,1,'','kn',0,0,'text',344,354,0,'eye',0,'page-alone, has finished',0,0,0,NULL);
INSERT INTO "people" VALUES(3,3,1,'Sunanda','en',0,1,'room',280,280,1,NULL,1,'page-inviter',0,0,0,NULL);
INSERT INTO "people" VALUES(4,3,0,'Vasant','kn',1,1,'door',300,300,1,NULL,1,'page-Vasant',0,0,0,NULL);
INSERT INTO "people" VALUES(5,3,0,'Kamala','en',2,1,'reading',252,252,1,NULL,0,'page-Kamala',0,0,0,NULL);
INSERT INTO "people" VALUES(6,5,1,'Meera','en',3,1,'text',262,270,0,'eye',3,'page-meera-2',0,0,1,4);
INSERT INTO "people" VALUES(7,5,0,'Asha','kn',1,1,'door',252,251,0,NULL,0,'page-asha',1,0,0,NULL);
INSERT INTO "people" VALUES(8,5,0,'Ravi',NULL,2,0,'door',252,251,0,NULL,0,NULL,1,0,0,NULL);
INSERT INTO "people" VALUES(9,6,1,'','en',0,0,'reading',252,251,1,'ear',0,'page-has been at an open evening',0,0,0,NULL);
INSERT INTO "people" VALUES(10,7,1,'','en',0,1,'ended',354,354,1,'ear',1,'page-visit',0,0,0,NULL);
INSERT INTO "people" VALUES(11,7,0,'Leela','en',1,0,'door',335,354,0,NULL,0,NULL,0,1,0,NULL);
INSERT INTO "people" VALUES(12,7,0,'Arun','en',2,0,'door',335,354,0,NULL,0,NULL,0,2,0,NULL);
INSERT INTO "people" VALUES(13,7,0,'Dev','en',3,0,'door',335,354,0,NULL,0,NULL,0,3,0,NULL);
INSERT INTO "people" VALUES(14,8,1,'','en',0,0,'paused',401,401,1,'ear',2,'page-alone, in the middle of Night Two',0,0,0,NULL);
INSERT INTO "people" VALUES(15,9,1,'','kn',0,0,'paused',300,463,1,'ear',2,'page-alone, has finished both and hears One again',0,0,0,NULL);
INSERT INTO "people" VALUES(16,11,1,'Usha','en',4,1,'door',344,354,0,'eye',1,'page-usha',0,0,0,10);
INSERT INTO "people" VALUES(17,11,0,'Mohan','kn',5,1,'text',458,463,0,'eye',3,'page-mohan-2',1,0,1,12);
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
INSERT INTO "questions" VALUES(1,263036797460277,1,1,'Who was ill?',1800025200.0,'answer','Under the mat.',1800025200.0,NULL,NULL,NULL,NULL,NULL,NULL);
INSERT INTO "questions" VALUES(2,1029331592853,2,2,'ಪುಂಡಲೀಕ ಯಾರು?',1800025200.0,'answer','Under the mat.',1800025200.0,339,NULL,NULL,NULL,NULL,'made-up-secret-06-xxxxxxxxxxxxxxxxxxxx');
INSERT INTO "questions" VALUES(3,153165110762689,3,14,'Where are they going?',1800111730.0,'answer','Under the mat.',1800111730.0,NULL,NULL,NULL,NULL,NULL,NULL);
INSERT INTO "questions" VALUES(4,190739359634075,4,15,'ದೋಣಿಯಲ್ಲಿ ಯಾರಿದ್ದರು?',1800111730.0,'answer','Under the mat.',1800111730.0,414,NULL,NULL,NULL,NULL,'made-up-secret-29-xxxxxxxxxxxxxxxxxxxx');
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
INSERT INTO "said" VALUES(3,2,10,'remark','He was afraid of the water.',NULL,NULL,1800111670.0);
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
INSERT INTO "seen" VALUES(6,1800111665.0,NULL,'a-mark');
INSERT INTO "seen" VALUES(7,1800111665.0,NULL,NULL);
INSERT INTO "seen" VALUES(9,1800111665.0,NULL,'a-mark');
INSERT INTO "seen" VALUES(10,1800111665.0,NULL,'a-mark');
INSERT INTO "seen" VALUES(14,1800111730.0,NULL,'a-mark');
INSERT INTO "seen" VALUES(15,1800111730.0,NULL,'a-mark');
INSERT INTO "seen" VALUES(16,1800198130.0,NULL,'a-mark');
INSERT INTO "seen" VALUES(17,1800198130.0,NULL,'a-mark');
CREATE UNIQUE INDEX one_open_discussion ON discussions (club) WHERE ended_at IS NULL;
CREATE INDEX attendances_of ON attendances (discussion, person);
CREATE UNIQUE INDEX one_night_a_person ON card_sets (person) WHERE person IS NOT NULL;
COMMIT;
