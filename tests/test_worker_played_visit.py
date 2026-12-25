"""One whole job in the call of an open evening, with LiveKit's room as a stand-in: the three have their turns there, and only there."""

import asyncio
import json

from server.settings import club_room
from tests.test_worker_discussion_visit import called, end, microphone_of  # noqa: F401 (called is a fixture)
from tests.worker_discussion_kit import rows_of
from tests.worker_discussion_sarvam import HID
from tests.worker_made_up_sarvam import made_up, until  # noqa: F401 (made_up is a fixture)
from tests.worker_stand_ins import ANNA, BINA, CHITRA, CLUB, LINK
from worker import visit


def of_an_evening(called):  # noqa: F811
    """The same club as an evening of ANNA's: the others are played, and one more is."""
    db = called.db
    db.execute("UPDATE clubs SET kind = 'evening' WHERE id = ?", (CLUB,))
    db.execute("INSERT INTO people (club, name, language, colour, line, furthest) VALUES (?, 'Dev', 'en', 4, 7, 7)", (CLUB,))
    three = [BINA, CHITRA, db.execute("SELECT max(id) FROM people").fetchone()[0]]
    for played, person in enumerate(three, 1):
        db.execute("UPDATE people SET played = ?, language = 'en' WHERE id = ?", (played, person))
    _, anna = microphone_of(ANNA, called.number, "TR_1")
    called.room.remote_participants = {anna.identity: anna}
    return anna, three


async def test_the_three_have_their_turns_and_what_one_has_wrong_is_put_right_and_paid_by_the_evening(called, tmp_path):  # noqa: F811
    anna, three = of_an_evening(called)
    room = called.room
    await visit.visit(called.context)
    for number in (1, 2):
        await until(lambda number=number: [turn["number"] for turn in room.of("turn")] == list(range(1, number + 1)))
        room.says(anna, t="turn_began", number=number)
        room.says(anna, t="turn_over", number=number)
    await until(lambda: room.of("says"))
    says = room.of("says")[0]
    assert (says["kind"], says["line"], says["person"]) == ("fact", 5, three[2])
    assert (rows_of(called.db, called.discussion)[1].person, rows_of(called.db, called.discussion)[1].english) == (three[2], HID)
    assert {turn["discussion"] for turn in room.of("turn")} == {called.number}
    await end(called)
    ledger = [json.loads(row) for row in (tmp_path / "ledger.jsonl").read_text().splitlines()]
    assert {(row["club"], row["visits"]) for row in ledger} == {(club_room(LINK), "evening")}


async def test_in_a_club_nobody_is_played(called):  # noqa: F811
    _, anna = microphone_of(ANNA, called.number, "TR_1")
    called.room.remote_participants = {anna.identity: anna}
    await visit.visit(called.context)
    await until(lambda: called.room.of("hears"))
    await asyncio.sleep(0.4)
    assert called.room.of("turn") == []
    await end(called)
