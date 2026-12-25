"""A made-up discussion that has ended: two people, six things said. Both halves test against it: Svaram in the discussion, who
writes such a one, and the making of cards, which reads it. It is about the made-up night (`made_night.py`)."""

from server.db import new_number
from worker.handover import ANSWER, FACT, QUESTION, REMARK, write_said

LINE = 10
SAID = [  # by: 0 is the first person, 1 the second, None Svaram
    (0, REMARK, "I think his mother knew it all along."),
    (1, REMARK, "Shyam hid the key in the well."),
    (None, FACT, "The book has it as under the mat.\nShyam found a brass key.", 5, 1),
    (0, QUESTION, "What was the key made of?"),
    (None, ANSWER, "It was made of brass.", None, 3),
    (1, REMARK, "My grandmother had a well like that behind her house."),
]


def talk_in(db, club, people, line=LINE, ended=True, said=SAID):
    """Writes it into the store of `club` between the two `people`, as the server and the worker would. Gives its id."""
    discussion = db.execute(
        "INSERT INTO discussions (number, club, asked_by, line, opened_at, ended_at, why) VALUES (?, ?, ?, ?, 100, ?, ?)",
        (new_number(), club, people[0], line, 400 if ended else None, "one_left" if ended else None),
    ).lastrowid
    for place, person in enumerate(people):
        db.execute(
            "INSERT INTO attendances (discussion, person, came_at, left_at) VALUES (?, ?, ?, ?)",
            (discussion, person, 100 + place, 400 if ended else None),
        )
    numbers = []
    for by, kind, english, *rest in said:
        settles, about = (*rest, None, None)[:2]
        numbers.append(
            write_said(db, discussion, None if by is None else people[by], kind, english, settles, None if about is None else numbers[about])
        )
    if ended:
        db.execute("INSERT INTO card_sets (discussion, line, wanted_at) VALUES (?, ?, 400)", (discussion, line))
    return discussion
