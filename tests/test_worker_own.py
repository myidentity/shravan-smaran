"""A question that was answered aloud is asked once more for its card: in the way of a question in writing, once for good, and behind whoever types."""

import asyncio
import json
import logging
import sqlite3

import pytest

from book.day import day_of
from server.limits import Limits
from server.settings import club_room
from tests.made_night import LINES
from tests.server_cards import again, asked, stored_question
from tests.stand_in import refused, written
from tests.test_worker_written import NOW, Desk, spent_by, whose
from tests.worker_stand_ins import ANNA, BINA, LINK, Sarvam, looks, now, play, proof, purse_in, same, spend_everything, stands_on
from worker.notebook import Notebook

WHERE = "Where is the key?"
SECRET = "zibbledorf"


@pytest.fixture
def run(tmp_path, made_night):
    def run(walk, **with_it):
        desk = Desk(tmp_path, made_night, **with_it)

        async def whole():
            await walk(desk)
            await asyncio.sleep(60)
            await desk.answers.close()

        play(whole())
        return desk

    return run


def aloud(desk, question=WHERE, person=ANNA, **about):
    return asked(desk.db, person, question, NOW, **{"way": "ear", "answer": "She had been clinging to her.", "at": 7} | about)


def came(desk, number):
    row = stored_question(desk.db, number)
    return row.again, row.again_text, row.again_line


def ask_again(desk, *numbers, person=ANNA):
    done = []
    desk.answers.ask_again(person, list(numbers), lambda: done.append(now()))
    return done


def test_it_is_written_and_proved_in_english_and_then_put_into_her_language_with_the_books_line(run):
    async def walk(desk):
        desk.number = aloud(desk, "ಅದು ಎಲ್ಲಿದೆ?", person=BINA)
        desk.done = ask_again(desk, desk.number, person=BINA)

    sarvam = Sarvam(checks=[looks(told=0.5), proof(), same(), stands_on({5: 0.9})], writings=[written("Under the mat."), written("ಚಾಪೆಯ ಕೆಳಗೆ.")])
    desk = run(walk, sarvam=sarvam)
    assert came(desk, desk.number) == ("answer", "ಚಾಪೆಯ ಕೆಳಗೆ.", 5) and len(desk.done) == 1
    row = stored_question(desk.db, desk.number)
    assert (row.kind, row.answer) == ("answer", "She had been clinging to her."), "what was said aloud stays as it was"
    assert "Your answer stands on a screen" in sarvam.asked_to_write[0]["messages"][0]["content"] and "English" in repr(sarvam.asked_to_write[0])
    assert LINES["en"][7] in repr(sarvam.asked_to_write[0]) and LINES["en"][8] not in sarvam.everything_asked, "no line after the one of the press"


@pytest.mark.parametrize("check", [looks(later=0.9, told=0.1), looks(told=0.1)], ids=["it comes later", "it is not told"])
def test_nobody_looks_for_a_card_where_the_book_tells_it_later(run, check):
    """No card is made of such an answer, so it would be paid for nothing."""
    async def walk(desk):
        desk.number = aloud(desk)
        ask_again(desk, desk.number)

    desk = run(walk, sarvam=Sarvam(checks=[check]))
    assert came(desk, desk.number)[0] == "none"
    assert LINES["en"][8] not in desk.sarvam.everything_asked, "no line after hers was given to anybody"


def test_what_no_line_tells_gives_way_to_the_books_own_sentence(run):
    async def walk(desk):
        desk.number = aloud(desk)
        ask_again(desk, desk.number)

    desk = run(walk, sarvam=Sarvam(checks=[looks(), proof(tells=0.1), stands_on({5: 0.9})]))
    assert came(desk, desk.number) == ("line", "", 5)


def test_an_answer_about_a_word_that_names_nobody_needs_no_line_and_is_not_thrown_away(run):
    async def walk(desk):
        desk.number = aloud(desk, "What is brass?")
        ask_again(desk, desk.number)

    sarvam = Sarvam(checks=[looks(told=0.1, about="world"), stands_on({5: 0.1}, none=0.9)], writings=[written("A yellow metal.")])
    desk = run(walk, sarvam=sarvam)
    assert came(desk, desk.number) == ("answer", "A yellow metal.", None)


@pytest.mark.parametrize(
    "sarvam",
    [
        Sarvam(checks=[looks(told=0.1)]), Sarvam(checks=[looks(later=0.9, told=0.1)]), Sarvam(checks=[refused(500)]), Sarvam(checks=[looks(about="friends")]),
        Sarvam(checks=[looks(), proof(tells=0.1), stands_on({5: 0.1}, none=0.9)]), Sarvam(writings=[refused(429), refused(429), refused(429)]),
    ],
)  # fmt: skip
def test_refused_or_failed_is_no_card_for_good_and_is_never_paid_twice(run, sarvam):
    async def walk(desk):
        desk.number = aloud(desk)
        desk.done = ask_again(desk, desk.number)
        await asyncio.sleep(60)
        asked_so_far, paid = len(sarvam.asked_to_check) + len(sarvam.asked_to_write), purse_in(desk.folder).spent()
        ask_again(desk, desk.number)
        await asyncio.sleep(60)
        assert len(sarvam.asked_to_check) + len(sarvam.asked_to_write) == asked_so_far and purse_in(desk.folder).spent() == paid

    desk = run(walk, sarvam=sarvam)
    assert came(desk, desk.number) == ("none", None, None) and len(desk.done) == 1


def test_without_money_nothing_is_sent_and_no_card_comes_of_it(tmp_path, run):
    async def walk(desk):
        desk.number = aloud(desk)
        ask_again(desk, desk.number)

    desk = run(walk, purse=spend_everything(tmp_path))
    assert came(desk, desk.number) == ("none", None, None) and desk.sarvam.everything_asked == "[][]"


def test_that_it_has_begun_stands_in_the_store_before_anything_is_sent(run):
    seen = []

    class Looks(Sarvam):
        async def _next(self, answers, usual):
            seen.append(came(self.desk, self.desk.number)[0])
            return await super()._next(answers, usual)

    async def walk(desk):
        desk.sarvam.desk, desk.number = desk, aloud(desk)
        ask_again(desk, desk.number)
        assert came(desk, desk.number)[0] is None and seen == []

    run(walk, sarvam=Looks())
    assert set(seen) == {"begun"} and len(seen) >= 3


def test_a_program_that_stops_in_the_middle_leaves_no_card_and_asks_no_second_time(tmp_path, made_night):
    async def stopped():
        desk = Desk(tmp_path, made_night, sarvam=Sarvam(checks=[(3.0, looks())]))
        numbers = [aloud(desk), aloud(desk, "Who hid it?")]
        ask_again(desk, *numbers)
        await asyncio.sleep(1)
        await desk.answers.close()
        assert [came(desk, number)[0] for number in numbers] == ["begun", None]
        return desk.db, numbers

    db, numbers = play(stopped())

    async def anew():
        desk = Desk(tmp_path, made_night, db=db)
        ask_again(desk, *numbers)
        await asyncio.sleep(20)
        assert [came(desk, number)[0] for number in numbers] == ["begun", "answer"], "the one in its turn is lost, the one behind it is not"
        assert WHERE not in repr(desk.sarvam.asked_to_write)
        await desk.answers.close()

    play(anew())


def test_the_question_of_somebody_else_and_one_that_was_answered_in_writing_are_not_asked(run):
    async def walk(desk):
        ask_again(desk, aloud(desk, person=BINA), aloud(desk, way="eye"), 7)

    assert run(walk).sarvam.everything_asked == "[][]"


# What goes along: only what stood before it in its pause, and of that only what was proved


def test_the_models_are_not_given_its_old_answer_nor_anything_that_came_later_or_was_not_proved(run):
    async def walk(desk):
        aloud(desk, "In another pause?", way="eye", answer="Another pause.", stop=9)
        aloud(desk, "Typed before?", way="eye", answer="Typed and proved.")
        aloud(desk, "Only a line?", way="eye", kind="line", answer="", line=6)
        aloud(desk, "Said before?", answer="Said and not proved.")
        proved = aloud(desk, "Said and asked again?", answer="Said first.")
        again(desk.db, proved, again="answer", again_text="Proved since.")
        again(desk.db, aloud(desk, "Asked again in vain?", answer="Said in vain."), again="none")
        aloud(desk, "Held?", kind="held", answer="We haven’t come to that yet.")
        number = aloud(desk, answer="The old answer.")
        aloud(desk, "Later?", way="eye", answer="Came later.")
        aloud(desk, "Of somebody else?", person=BINA, way="eye", answer="Not hers.")
        ask_again(desk, number)

    desk = run(walk)
    (request,) = desk.sarvam.asked_to_write
    assert [message["content"] for message in request["messages"][1:]] == [
        "Typed before?", "Typed and proved.", "Only a line?", LINES["en"][6], "Said and asked again?", "Proved since.", WHERE,
    ]  # fmt: skip


# Behind whoever types


def test_one_after_the_other_and_never_more_than_two_requests_at_once(run):
    async def walk(desk):
        desk.done = ask_again(desk, *(aloud(desk, f"Question {number}?") for number in range(5)))

    desk = run(walk)
    assert len(desk.done) == 5 and (desk.sarvam.most_at_once, desk.sarvam.too_many) == (2, 0)


def test_what_is_typed_meanwhile_is_answered_as_soon_as_if_nothing_were_asked_again(run):
    async def walk(desk):
        desk.done = ask_again(desk, *(aloud(desk, f"Question {number}?", way="ear") for number in range(5)))
        await asyncio.sleep(0.05)
        began = now()
        assert desk.answers.refuses(ANNA, whose()) is None, "it does not count as one of hers that is under way"
        desk.take(desk.press())
        await asyncio.sleep(0.6)
        desk.alone = desk.told[0][0] - began
        assert len(desk.done) <= 1

    desk = run(walk)
    assert desk.alone == pytest.approx(0.3, abs=0.02), "the check beside the writing, the proof, the line: each a tenth of a second"
    assert len(desk.done) == 5 and desk.sarvam.too_many == 0


def test_it_does_not_begin_while_somebody_who_has_typed_waits_or_is_answered(run):
    async def walk(desk):
        for typed in range(1, 7):
            desk.take(desk.press(typed=typed), mark=None)
        desk.done = ask_again(desk, aloud(desk))

    desk = run(walk)
    assert len(desk.told) == 6 and len(desk.done) == 1 and desk.done[0] > max(at for at, _ in desk.told)
    assert WHERE in repr(desk.sarvam.asked_to_write[-1]) and desk.sarvam.too_many == 0


# Who pays


def rows(folder):
    return [json.loads(row) for row in (folder / "ledger.jsonl").read_text().splitlines()]


def test_it_is_paid_as_hers_and_of_her_address(run, tmp_path):
    async def walk(desk):
        desk.db.execute("INSERT INTO seen (person, at, mark) VALUES (?, 0, 'mark-7')", (ANNA,))
        ask_again(desk, aloud(desk))

    run(walk)
    assert {(row["whose"][-6:], row["mark"], row["day"], row["club"]) for row in rows(tmp_path)} == {("-own-1", "mark-7", day_of(NOW), None)}


def test_in_a_club_it_is_paid_by_the_club_and_ends_at_the_clubs_most(run, tmp_path):
    def spent(rupees):
        about = {"day": day_of(NOW), "whose": "somebody", "mark": None, "club": club_room(LINK)}
        with purse_in(tmp_path).hold("worker", "something", rupees, about=about) as entry:
            entry.settle("something", rupees)

    async def walk(desk):
        desk.db.execute("UPDATE clubs SET alone = 0")
        desk.numbers = [aloud(desk), aloud(desk, "Who hid it?")]
        ask_again(desk, desk.numbers[0])
        await asyncio.sleep(10)
        assert {row["club"] for row in rows(tmp_path)} == {club_room(LINK)}
        spent(14.99)
        ask_again(desk, desk.numbers[1])

    desk = run(walk)
    assert [came(desk, number)[0] for number in desk.numbers] == ["answer", "none"]


def test_it_may_use_the_last_rupees_of_the_day_as_a_typed_question_may(run, tmp_path):
    async def walk(desk):
        for person in range(10, 16):
            spent_by(tmp_path, person, 5.0, mark=f"mark-{person}")
        desk.number = aloud(desk)
        ask_again(desk, desk.number)

    desk = run(walk)
    assert came(desk, desk.number)[0] == "answer"


def test_none_of_her_words_is_in_a_log(run, caplog, tmp_path):
    caplog.set_level(logging.DEBUG)

    async def walk(desk):
        ask_again(desk, *(aloud(desk, f"What is the {SECRET} {number}?") for number in range(4)))

    checks = [looks(), ValueError(SECRET), refused(500), ValueError(SECRET), looks(), proof(), ValueError(SECRET)]
    desk = run(walk, sarvam=Sarvam(checks=checks, writings=[written(f"The {SECRET}.")] * 4))
    assert SECRET in desk.sarvam.everything_asked
    assert SECRET not in caplog.text and not any(SECRET in repr(vars(record)) for record in caplog.records)
    assert SECRET not in (tmp_path / "ledger.jsonl").read_text()


def test_a_store_that_fails_ends_neither_the_line_nor_the_server(run, monkeypatch):
    async def walk(desk):
        desk.numbers = [aloud(desk), aloud(desk, "Who hid it?")]
        ends, failing = Notebook.end_again, [True]

        def fails_once(self, *about):
            if failing and failing.pop():
                raise sqlite3.OperationalError(SECRET)
            return ends(self, *about)

        monkeypatch.setattr(Notebook, "end_again", fails_once)
        ask_again(desk, *desk.numbers)

    desk = run(walk)
    assert [came(desk, number)[0] for number in desk.numbers] == ["begun", "answer"]


def test_with_the_limits_of_a_language_in_which_only_the_book_speaks_the_card_has_the_books_line_alone(run):
    async def walk(desk):
        desk.number = aloud(desk, person=BINA)
        ask_again(desk, desk.number, person=BINA)

    desk = run(walk, limits=Limits(only_the_book_in="kn"))
    assert came(desk, desk.number) == ("line", "", 5)
