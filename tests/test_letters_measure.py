"""The letters into Hindi and out of it that are measured, and the command that does it: it says its cost first and sends nothing without `--yes`. Nothing is sent here."""

import asyncio
from collections import Counter

import pytest

from book.languages import LANGUAGES, foreign_letter
from server.limits import Limits
from tests import letters
from tests.letters_hindi import FRIENDS, LETTERS
from tests.stand_in import written
from tests.worker_stand_ins import Sarvam, play, purse_in
from worker.letter import EXAMPLES, PAIRS
from worker.spending import Spending
from worker.turns import Turns


def test_twenty_four_for_each_of_the_four_roads_none_twice_and_none_of_the_examples():
    assert set(LETTERS) == {("en", "hi"), ("hi", "en"), ("hi", "kn"), ("kn", "hi")}
    for (source, target), rows in LETTERS.items():
        assert len(rows) == 24 and max(Counter(letter for letter, _ in rows).values()) == 1
        assert not {letter for letter, _ in rows} & {one for one, _ in EXAMPLES[source, target]}
        assert not [letter for letter, _ in rows if foreign_letter(letter.replace("\ufe0f", ""), LANGUAGES[source])], "a heart has a mark of its own"


def test_without_yes_it_says_what_it_would_cost_and_sends_nothing(capsys, monkeypatch):
    monkeypatch.setattr(letters, "AsyncSarvamAI", lambda **_: pytest.fail("a client was made"))
    assert letters.main(["--limit", "5"]) == 0
    said = capsys.readouterr().err
    assert "96 letters" in said and "Nothing was sent" in said


def test_it_goes_the_road_of_a_clubs_letters_and_keeps_what_was_thrown_out(tmp_path, made_night):
    """Also for a pair that no letter is made for yet; afterwards the list is what it was."""
    sarvam, before = Sarvam(writings=[written("मैं रोई।"), *[written("मुझे रोना आ गया।") for _ in range(47)]]), PAIRS

    async def walk():
        return await letters.measured(letters.Noting(sarvam, Turns(5), Spending(purse_in(tmp_path), Limits(), lambda: 1_800_000_000.0), made_night), ["en-hi"])

    rows = play(walk())
    assert len(rows) == 24 and rows[0]["came"] == "मुझे रोना आ गया।" and rows[0]["thrown_out"][0][0] == "मैं रोई।"
    from worker import letter

    assert letter.PAIRS == before and "Meera" in FRIENDS
