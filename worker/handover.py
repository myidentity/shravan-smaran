"""What was said in a discussion: written by Svaram in the discussion, read by whoever makes the cards. This is where the two
halves meet, and the only code that names the table `said`. Text in English, never sound, never in a log.

A discussion and a person's private questions are two contexts. Nothing here knows of a private question, and what reads
private questions (`notebook.py`) knows nothing of a discussion.
"""

import time
from dataclasses import dataclass, field

REMARK, QUESTION, ANSWER, FACT, FIXED = "remark", "question", "answer", "fact", "fixed"


@dataclass(frozen=True)
class Said:
    """One thing that was said. `person` is None for Svaram, whose `about` is the row that it answers or puts right."""

    number: int
    person: int | None
    kind: str
    english: str
    line: int | None = None  # of a fact put right: the book's line that settles it
    about: int | None = None


@dataclass(frozen=True)
class Talk:
    """A discussion: how far it goes, who was in it, and all that was said in it, in order."""

    discussion: int
    line: int
    people: tuple  # everybody who was in it, also for a moment only
    said: tuple = field(default=())


def write_said(db, discussion, person, kind, english, line=None, about=None, now=time.time):
    """Writes one thing down, before anybody is told of it, and gives back its number. In the same change the server learns
    that something was said here (never what)."""
    db.execute("BEGIN IMMEDIATE")
    try:
        number = db.execute(
            "INSERT INTO said (discussion, person, kind, english, line, about, said_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (discussion, person, kind, english, line, about, now()),
        ).lastrowid
        db.execute("UPDATE discussions SET spoken = 1 WHERE id = ?", (discussion,))
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise
    return number


def read_talk(db, discussion):
    """The discussion as it stands in the store, or None if there is none. For the cards it is read once it has ended."""
    row = db.execute("SELECT line FROM discussions WHERE id = ?", (discussion,)).fetchone()
    if row is None:
        return None
    people = db.execute("SELECT DISTINCT person FROM attendances WHERE discussion = ? ORDER BY person", (discussion,))
    said = db.execute("SELECT id, person, kind, english, line, about FROM said WHERE discussion = ? ORDER BY id", (discussion,))
    return Talk(discussion, row["line"], tuple(one["person"] for one in people), tuple(Said(*one) for one in said))


def forget_said(db, club):
    """What was said in the talks of an open evening that is a day old is deleted with it. Called by the server's program, inside a change of its own; no
    word of it is read."""
    db.execute("UPDATE said SET about = NULL WHERE discussion IN (SELECT id FROM discussions WHERE club = ?)", (club,))
    db.execute("DELETE FROM said WHERE discussion IN (SELECT id FROM discussions WHERE club = ?)", (club,))
