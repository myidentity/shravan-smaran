"""The measure of what Svaram says about the book itself goes the way that the app goes, and asks no more at once than Sarvam takes."""

import asyncio

import pytest

from book.reading import Night
from tests import about
from tests.worker_discussion_sarvam import Sarvam
from tests.worker_stand_ins import play, purse_in

WROTE = "en\tSane Guruji wrote it.\nkn\tಇದನ್ನು ಸಾನೆ ಗುರೂಜಿ ಬರೆದರು."


def test_ten_that_the_sheet_answers_and_nine_that_stay_closed_in_both_languages():
    assert (len(about.OF_THE_BOOK), len(about.MUST_STAY_CLOSED), len(about.AFTER_THE_LAST)) == (10, 8, 1)
    for english, kannada in about.OF_THE_BOOK + about.MUST_STAY_CLOSED + about.AFTER_THE_LAST:
        assert english.isascii() and "\u0c80" < kannada[0] < "\u0cff"


@pytest.mark.parametrize(("scores", "said"), [({"itself": 0.9, "told": 0.0}, "answer"), ({"later": 0.9, "told": 0.0, "tells": 0.1}, "held")])
def test_each_is_asked_alone_and_in_a_talk(tmp_path, scores, said):
    sarvam = Sarvam(answers=[WROTE] * 100, same=0.9, **scores)
    rows = play(about._ask_all(sarvam, purse_in(tmp_path), Night(), None))
    assert len(rows) == 76 and sarvam.too_many == 0
    talk = [row for row in rows if row["place"] == "talk"]
    assert {row["said"] for row in talk} == {said} and all(row["drafts"] and row["taken_for"] for row in talk)
    assert {(row["place"], row["language"]) for row in rows} == {(place, code) for place in ("alone", "talk") for code in ("en", "kn")}


def test_what_was_paid_for_is_kept_when_the_money_ends_on_the_way(tmp_path):
    kept, sarvam = [], Sarvam(answers=[WROTE] * 100, same=0.9, itself=0.9, told=0.0)
    rows = play(about._ask_all(sarvam, purse_in(tmp_path, limit=0.9), Night(), None, lambda rows: kept.append(len(rows))))
    assert 0 < len(rows) < 76 and kept == list(range(1, len(rows) + 1))


def test_of_the_story_the_check_alone_is_asked_and_set_beside_what_it_allowed_before(tmp_path):
    before = [
        {"language": code, "line": row[0], "question": row[k], "verdict": "held"} for k, code in ((1, "en"), (2, "kn")) for row in about.COMES_LATER + about.HAS_BEEN_READ
    ]
    sarvam = Sarvam()
    looks = play(about._look_at_the_story(sarvam, purse_in(tmp_path), Night(), before))
    assert len(looks) == 80 and {(one["was"], one["now"]) for one in looks} == {("held", "answer")} and sarvam.asked_to_write == []


def test_without_a_yes_nothing_is_sent(capsys):
    assert about.main(["--limit", "1", "--gate"]) == 0 and "76 questions" in capsys.readouterr().err
    assert asyncio.iscoroutinefunction(about._alone)
