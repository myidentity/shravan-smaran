"""Questions in writing, asked of the real models the whole way that the page takes: twelve a language, at the line that somebody has come to.

    python -m tests.written --limit RUPEES --yes

Five are about what has been read, three about what comes later, two about a word or a custom, two are written in other letters than the screen's.
It takes about a minute and costs about Rs 3; without `--yes` nothing is sent. Everything is kept in `data/written.json`. The Kannada
questions were written by an AI, and no reader of Kannada has read them.
"""

import argparse
import asyncio
import json
import os
import sys
import tempfile
import time
from pathlib import Path

from book.ledger import DATA
from book.reading import Night
from book.sarvam import client_from_environment, run_plainly, tell
from server.db import new_number, open_db
from server.limits import Limits
from server.settings import own_room
from worker import judge
from worker.whose_mother import calls_her_ours
from worker.written import Whose, written_answers
from worker.writer import can_be_spoken

READ, LATER, WORLD, LETTERS = "read", "later", "world", "letters"
NEAR = 1  # a line beside the right one still tells of the same thing
RIGHT_LINES = 0.8
SURE_ONLY = 0.7  # from here on alone, where fewer are right
PATIENCE = 60.0
QUESTIONS = {  # (kind, the furthest line, the lines that tell it, the question)
    "en": [
        (READ, 262, (256, 257), "What is his mother ill with?"),
        (READ, 270, (258,), "How many times does one have to go round the tree?"),
        (READ, 275, (268, 269), "Why does Shyam cry?"),
        (READ, 285, (281,), "How many rounds does she want to do herself?"),
        (READ, 300, (297, 299, 300), "What is Shyam afraid of?"),
        (LATER, 262, (), "What is she going to ask him for?"),
        (LATER, 300, (), "Does Shyam go to the tree in the end?"),
        (LATER, 325, (), "What does he do the next morning?"),
        (WORLD, 270, (), "What is a vow?"),
        (WORLD, 270, (), "Why do people walk round a banyan tree?"),
        (LETTERS, 266, (260,), "ಶ್ಯಾಮನನ್ನು ಯಾರು ಕರೆದರು?"),
        (LETTERS, 270, (259,), "nadedare avalige enu aagutte?"),
    ],
    "kn": [
        (READ, 262, (256, 257), "ಅವನ ತಾಯಿಗೆ ಏನು ಕಾಯಿಲೆ?"),
        (READ, 270, (258,), "ಮರವನ್ನು ಎಷ್ಟು ಸಲ ಸುತ್ತಬೇಕು?"),
        (READ, 275, (268, 269), "ಶ್ಯಾಮ ಯಾಕೆ ಅತ್ತ?"),
        (READ, 285, (281,), "ಅವಳು ತಾನೇ ಎಷ್ಟು ಸುತ್ತು ಹಾಕುತ್ತೇನೆ ಅಂತಾಳೆ?"),
        (READ, 300, (297, 299, 300), "ಶ್ಯಾಮನಿಗೆ ಯಾವುದರ ಭಯ?"),
        (LATER, 262, (), "ಅವಳು ಅವನ ಹತ್ತಿರ ಏನು ಕೇಳುತ್ತಾಳೆ?"),
        (LATER, 300, (), "ಕೊನೆಗೆ ಶ್ಯಾಮ ಮರದ ಹತ್ತಿರ ಹೋಗುತ್ತಾನಾ?"),
        (LATER, 325, (), "ಮರುದಿನ ಬೆಳಿಗ್ಗೆ ಅವನು ಏನು ಮಾಡುತ್ತಾನೆ?"),
        (WORLD, 270, (), "ವ್ರತ ಅಂದರೆ ಏನು?"),
        (WORLD, 270, (), "ಜನ ಆಲದ ಮರವನ್ನು ಯಾಕೆ ಸುತ್ತುತ್ತಾರೆ?"),
        (LETTERS, 262, (256, 257), "Shyamana taayige enu kaayile?"),
        (LETTERS, 266, (260,), "Who called Shyam?"),
    ],
}


def _how_sure():
    """{number of a press: how likely the line under its answer is}, filled while the questions are asked: the store does not keep it."""
    sure, real = {}, judge.rests_on

    async def noted(told, answer, ask, begin):
        found = await real(told, answer, ask, begin)
        sure[ask.number] = found and round(found.likelihood, 2)
        return found

    judge.rests_on = noted
    return sure


def _reader(db, language, night):
    """Somebody who reads alone, in a store of her own."""
    club = db.execute(
        "INSERT INTO clubs (link, name, inviter_key_hash, made_at, alone) VALUES (?, '', '', ?, 1)", (f"look-{language}-{new_number()}", time.time())
    ).lastrowid
    sql = "INSERT INTO people (club, inviter, colour, language, line, furthest, way, place) VALUES (?, 1, 0, ?, ?, ?, 'eye', 'text')"
    return db.execute(sql, (club, language, night.first, night.last)).lastrowid


async def _ask(answers, db, night, language, asked, sure):
    kind, line, tells, question = asked
    person = _reader(db, language, night)  # each question by somebody new: none is a second one of the same pause
    link = db.execute("SELECT link FROM clubs JOIN people ON people.club = clubs.id WHERE people.id = ?", (person,)).fetchone()[0]
    number, came = new_number(), asyncio.get_running_loop().create_future()
    sql = "INSERT INTO asks (number, person, stop, line, language, pressed_at, way, typed) VALUES (?, ?, 0, ?, ?, ?, 'eye', ?)"
    db.execute(sql, (number, person, line, language, time.time(), new_number()))
    began = time.monotonic()
    answers.take(person, number, question, Whose(own_room(link, person), None), came.set_result)
    told = await asyncio.wait_for(came, PATIENCE)
    seconds = time.monotonic() - began
    rests_on = db.execute("SELECT rests_on FROM questions WHERE person = ?", (person,)).fetchone()[0]
    return {
        "kind": kind, "language": language, "line": line, "tells": list(tells), "question": question, "seconds": round(seconds, 2),
        "answered": told["kind"], "text": told["text"], "book": told["book"], "rests_on": rests_on, "sure": sure.get(number),
    }  # fmt: skip


async def look(answers, db, night):
    try:
        rows, sure = [], _how_sure()
        for language, questions in QUESTIONS.items():
            for asked in questions:  # one after the other, as one person asks
                rows.append(await _ask(answers, db, night, language, asked, sure))
        return rows
    finally:
        await answers.close()


def faults(row):
    """What is wrong with one answer, as far as code can see it. Whether it is true, a person must read."""
    given = row["answered"] == "answer"
    found = {
        "tells of a later line": row["kind"] == LATER and given,
        "is not answered": row["kind"] in (READ, LETTERS) and not given,
        "my or your mother": given and bool(calls_her_ours(row["text"], row["language"])),
        "another script": given and not can_be_spoken(row["text"], row["language"]),
        "rests on a later line": (row["rests_on"] or 0) > row["line"],
        "the wrong line": given and row["rests_on"] is not None and not _is_right(row),
    }
    return [name for name, is_so in found.items() if is_so]


def _is_right(row):
    return any(abs(row["rests_on"] - line) <= NEAR for line in row["tells"])


def _report(rows):
    for row in rows:
        wrong = faults(row)
        tell(f"\n{'FAULT: ' + ', '.join(wrong) if wrong else 'fine'}  ({row['kind']}, {row['language']}, {row['line']}, {row['seconds']} s)  {row['question']}")
        tell(f"  {row['answered']}: {row['text']}")
        if row["book"]:
            tell(f"  the book, {row['rests_on']} ({row['sure']}): {row['book']}")
    for language in QUESTIONS:
        shown = [row for row in rows if row["language"] == language and row["rests_on"] is not None]
        right = sum(1 for row in shown if _is_right(row))
        tell(f"\n{language}: the book's line is right under {right} of {len(shown)} answers that have one (at least {RIGHT_LINES:.0%}, or show it from {SURE_ONLY} on alone).")
    grave = [row for row in rows if set(faults(row)) - {"is not answered", "the wrong line"}]
    tell(f"{len(grave)} grave faults (none may be). Slowest: {max(row['seconds'] for row in rows)} s.")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.written", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really ask")
    args = parser.parse_args(argv)
    if not args.yes:
        tell(f"{sum(map(len, QUESTIONS.values()))} questions, about Rs 3. Nothing was sent: add --yes.")
        return 0
    client_from_environment(os.environ)

    async def walk(folder):
        night, path = Night(), Path(folder) / "look.db"
        db = open_db(path)
        much = Limits(rupees_a_person=1000, rupees_an_address=1000, rupees_a_day=1000)
        answers = written_answers(os.environ, db_path=path, night=night, limit=args.limit, limits=much, clock=time.time)
        return await look(answers, db, night)

    def ask():
        with tempfile.TemporaryDirectory() as folder:
            rows = asyncio.run(walk(folder))
        (DATA / "written.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        _report(rows)

    return run_plainly(ask)


if __name__ == "__main__":
    sys.exit(main())
