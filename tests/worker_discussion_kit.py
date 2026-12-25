"""What the tests of Svaram in a discussion share: a discussion in the store, and what a model is given in it."""

from server.db import new_number
from tests.worker_stand_ins import ANNA, BINA, CHITRA, CLUB
from worker.discussion.told import told_here
from worker.handover import REMARK, Talk, read_talk, write_said

LINE = 9
NAMES = {ANNA: "Anna", BINA: "Bina", CHITRA: ""}


def discussion_in(db, line=LINE, people=(ANNA, BINA), club=CLUB):
    """An open discussion between these people, as the server writes it; gives back (its id, its number)."""
    number = new_number()
    row = "INSERT INTO discussions (number, club, asked_by, line, opened_at) VALUES (?, ?, ?, ?, 100)"
    discussion = db.execute(row, (number, club, people[0], line)).lastrowid
    for person in people:
        db.execute("INSERT INTO attendances (discussion, person, came_at) VALUES (?, ?, 100)", (discussion, person))
    for person, name in NAMES.items():
        db.execute("UPDATE people SET been = 1, name = ? WHERE id = ?", (name, person))
    return discussion, number


def here_with(night, said=(), line=LINE):
    """What the models are given, from a talk that stands in no store."""
    return told_here(Talk(discussion=1, line=line, people=(ANNA, BINA), said=tuple(said)), NAMES, night)


def rows_of(db, discussion):
    return read_talk(db, discussion).said


def said_in(db, discussion, person, english, kind=REMARK):
    return write_said(db, discussion, person, kind, english)
