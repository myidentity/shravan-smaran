-- The app's one SQLite file. Every change is written here before anyone is told of it, and read back at start.
-- Times are seconds since 1970. No secret is kept, only its SHA-256.

CREATE TABLE IF NOT EXISTS clubs (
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
  way      TEXT CHECK (way IN ('ear', 'eye')),  -- who reads alone: the way they used last
  stop     INTEGER NOT NULL DEFAULT 0,        -- goes up by one each time their book stops; by eye, each time they go on with it
  page     TEXT                               -- the one page that is theirs now (the newest)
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
-- `number` is what the page and the call know it by. It is random: `id` would tell her how often others have asked.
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
  number      INTEGER NOT NULL UNIQUE,        -- random, as in `asks`
  ask         INTEGER NOT NULL REFERENCES asks (id),
  person      INTEGER NOT NULL REFERENCES people (id),
  heard       TEXT NOT NULL,
  heard_at    REAL NOT NULL,
  kind        TEXT,                           -- answer, line, not_told, not_heard, held, no_check; null while thinking
  answer      TEXT,
  answered_at REAL,
  rests_on    INTEGER,                        -- the book's line that stands under an answer in writing, or null
  sound       TEXT UNIQUE                     -- the word of its address `/said/<word>`, or null
);
