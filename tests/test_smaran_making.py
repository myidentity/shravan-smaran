"""From the part's lines to the cards that stand: six are asked for, each goes its whole way, and what stands is put into the book's order."""

import inspect
import json
import re
from pathlib import Path

import pytest

from book.cards import GIVEN, LONGEST, TOGETHER, Card
from book.ledger import Ledger
from book.sarvam import NotBilled
from tests.made_night import LINES
from tests.smaran_stand_ins import CardModels, a_card, cards, english
from tests.stand_in import refused
from tests.worker_stand_ins import AT_ONCE, purse_in, spend_everything
from worker.asking import OutOfMoney
from worker.smaran import at_once, given, languages, making, proved, read_back, record, sentence, written
from worker.smaran.making import Making
from worker.smaran.record import Record

REPO = Path(__file__).parent.parent


@pytest.fixture
def make(tmp_path, made_night):
    """Makes the cards of the made-up night with these answers."""

    async def _make(*writings, purse=None, kept=(), **answers):
        _make.models, _make.record = CardModels(writings, **answers), Record()
        one = Making(made_night, _make.record.client(_make.models), purse or purse_in(tmp_path), _make.record, kept)
        return await one.cards()

    return _make


def notes_on(make, line):
    return [note for card in make.record.cards if card["line"] == line for note in card["notes"]]


async def test_six_are_asked_for_once_and_every_one_that_stands_is_kept(make):
    made = await make()
    assert len(made) == 6 and len(make.models.asked_to_write) == 1
    assert "Make 6 small cards" in make.models.asked_to_write[0]["messages"][0]["content"]
    assert [card["number"] for card in make.record.cards] == [1, 2, 3, 4, 5, 6] and not any(card["notes"] for card in make.record.cards)


async def test_they_stand_in_the_books_order_with_numbers_from_1_and_wait_for_whoever_reads_them(make):
    made = await make(cards(*(english(place) for place in (3, 0, 5, 2, 4, 1))))
    assert [(card.number, card.line) for card in made] == [(1, 5), (2, 6), (3, 7), (4, 8), (5, 9), (6, 10)]
    assert made[3].question == {"en": "What did Shyam do at four?", "kn": "ಶ್ಯಾಮ ಏನು ಮಾಡಿದ ಈ?"}
    assert {(card.drawing, card.dropped) for card in made} == {("book", False)}
    assert all(card.stands_in(code) for card in made for code in ("en", "kn"))


async def test_no_two_stand_on_one_line_and_the_models_first_one_stays(make):
    made = await make(cards(english(0), english(1), english(2, line=6), *(english(place) for place in (3, 4, 5))))
    assert [card.question["en"] for card in made if card.line == 6] == ["What did Shyam do at two?"]
    assert [card.line for card in made] == [5, 6, 8, 9, 10]
    assert make.record.cards[2]["notes"] == ["another card stands on line 6"]


async def test_the_second_on_a_line_stands_when_the_first_falls(make):
    made = await make(cards(english(0), english(1), english(2, line=6), *(english(n) for n in (3, 4, 5))), doubts={'"Shyam at two"': 0.1})
    assert [card.question["en"] for card in made if card.line == 6] == ["What did Shyam do at three?"]


# How long: each number is said here once. One letter more, in English or in Kannada, takes the card along; of a point it takes that point alone.

ROOM = {"question": 90, "title": 32, "point": 90, "line": 90}


def as_long(text, letters):
    """The text, made this long with letters of its own language."""
    more = "ಅ" if "ಶ" in text else "a"
    return f"{text[:-1]}{more * (letters - len(text))}{text[-1]}"


@pytest.mark.parametrize("language", ["en", "kn"])
@pytest.mark.parametrize("part, letters", [("question", 90), ("title", 32)])
async def test_a_question_or_a_title_with_one_letter_too_many_takes_its_card_along(make, part, letters, language):
    assert LONGEST == ROOM
    texts = a_card(0)[part]
    for more, stays in ((0, True), (1, False)):
        long = {**texts, language: as_long(texts[language], letters + more)}
        assert len(long[language]) == letters + more
        made = await make(cards(english(**{part: {"en": long["en"]}}), *(english(n) for n in range(1, 6))), puts={long["en"]: long["kn"]})
        assert (5 in [card.line for card in made]) == stays, (part, language, more)
        assert notes_on(make, 5) == ([] if stays else [f"too long for its place: {part} in {language}, {letters + 1} letters"])


def with_a_long_point(letters, language, many=2):
    """(six cards, what is put into Kannada): the first point of the first card is so long in this language."""
    points = a_card(0, many=many)["points"]
    long = {**points[0], language: as_long(points[0][language], letters)}
    first = english(points=[{"en": long["en"]}, *({"en": point["en"]} for point in points[1:])])
    return cards(first, *(english(n) for n in range(1, 6))), {long["en"]: long["kn"]}, long


@pytest.mark.parametrize("language", ["en", "kn"])
async def test_a_point_with_one_letter_too_many_goes_alone_and_in_every_language(make, language):
    for letters, stay in ((90, 2), (91, 1)):
        six, puts, long = with_a_long_point(letters, language)
        card = next(card for card in await make(six, puts=puts) if card.line == 5)
        assert len(card.points) == stay and card.points[-1]["en"] == "Shyam hid key 2 at one."
        assert notes_on(make, 5) == ([] if stay == 2 else [f"left out, too long for its place in {language}, 91 letters: {long['en']}"])


@pytest.mark.parametrize("language", ["en", "kn"])
async def test_what_is_left_beside_a_long_point_must_answer_the_question_by_itself(make, language):
    six, puts, _ = with_a_long_point(91, language)
    made = await make(six, puts=puts, doubts={'says: "Shyam hid key 2 at one." Does that answer': 0.2})
    assert 5 not in [card.line for card in made] and notes_on(make, 5)[-1] == "its points do not answer its question (0.20)"


@pytest.mark.parametrize("language", ["en", "kn"])
async def test_a_card_whose_points_are_all_too_long_goes(make, language):
    points = [{**point, language: as_long(point[language], 91)} for point in a_card(0)["points"]]
    six = cards(english(points=[{"en": point["en"]} for point in points]), *(english(n) for n in range(1, 6)))
    made = await make(six, puts={point["en"]: point["kn"] for point in points})
    assert [card.line for card in made] == [6, 7, 8, 9, 10] and notes_on(make, 5)[-1] == "no point is left"


@pytest.mark.parametrize("language", ["en", "kn"])
async def test_the_points_of_a_card_share_180_letters_and_the_last_goes_first(make, language):
    assert TOGETHER == 180
    points = a_card(0, many=3)["points"]
    for letters, stay in (((60, 60, 60), 3), ((60, 60, 61), 2), ((90, 90, 23), 2), ((90, 89, 23), 2)):
        long = [{**point, language: as_long(point[language], many)} for point, many in zip(points, letters)]
        six = cards(english(points=[{"en": point["en"]} for point in long]), *(english(n) for n in range(1, 6)))
        card = next(card for card in await make(six, puts={point["en"]: point["kn"] for point in long}) if card.line == 5)
        assert [point[language] for point in card.points] == [point[language] for point in long[:stay]], letters
        gone = f"left out, there is no room for it beside the others: {long[2]['en']}"
        assert notes_on(make, 5) == ([] if stay == 3 else [gone])


async def test_the_sentence_under_a_card_is_the_one_the_check_finds_for_it(make):
    made = await make(rests={"What did Shyam do at one?": {12: 0.9}})
    assert [card.line for card in made] == [6, 7, 8, 9, 10, 12] and made[-1].question["en"] == "What did Shyam do at one?"


def falls(*places):
    """Doubts at the titles of these cards."""
    words = ("one", "two", "three", "four", "five", "six")
    return {f'says: "Shyam at {words[place]}"': 0.1 for place in places}


SECOND = [english(place) for place in range(6, 12)]  # lines 11, 12, 13, 4, 5, 6


async def test_when_three_stand_no_more_are_asked_for(make):
    assert len(await make(doubts=falls(0, 1, 2))) == GIVEN == 3
    assert len(make.models.asked_to_write) == 1


async def test_while_fewer_than_three_stand_six_more_are_asked_for_and_joined(make):
    made = await make(cards(*(english(n) for n in range(6))), cards(*SECOND), doubts=falls(0, 1, 2, 3))
    assert [card.line for card in made] == [4, 5, 6, 9, 10, 11, 12, 13] and [card.number for card in made] == [1, 2, 3, 4, 5, 6, 7, 8]
    first, second = make.models.asked_to_write
    assert first == second


async def test_what_comes_the_second_time_on_a_line_that_has_its_card_goes(make):
    first = cards(*(english(n) for n in range(6)))
    made = await make(first, cards(english(6, line=9), *SECOND[1:]), doubts=falls(0, 1, 2, 3))
    assert [card.question["en"] for card in made if card.line == 9] == ["What did Shyam do at five?"]
    assert notes_on(make, 9) == ["another card stands on line 9"]


@pytest.mark.parametrize("stand, doubts", [(2, falls(0, 1, 2, 3)), (0, {"Do the lines tell this": 0.1})])
async def test_they_are_asked_for_four_times_and_no_fifth_time_whatever_stands(make, stand, doubts):
    assert len(await make(doubts=doubts)) == stand
    assert len(make.models.asked_to_write) == making.ASKED_AT_MOST == 4


# More, beside those that somebody has read


def read_before(dropped, *places):
    """Cards of the file, with the numbers 1, 2 ...; `dropped`: the numbers of those that were dropped."""
    for number, place in enumerate(places, 1):
        card = a_card(place)
        yield Card(number, card["quote"]["line"], card["question"], card["title"], card["points"], dropped=number in dropped)


async def test_more_are_asked_for_beside_those_that_were_kept_and_get_the_next_numbers(make):
    kept = list(read_before({2}, 0, 1, 2))  # lines 5 and 7 are taken, 6 is free again
    made = await make(cards(*(english(n) for n in range(6))), kept=kept, doubts=falls(3, 4))
    assert [(card.number, card.line) for card in made] == [(4, 10)], "two were kept, so one more is enough"
    assert len(make.models.asked_to_write) == 1
    assert notes_on(make, 5) == notes_on(make, 7) == ["it is there already, or was dropped"] == notes_on(make, 6)
    assert "Shyam at two" not in repr(make.models.asked_to_check), "and what was dropped once is not looked at again"


async def test_a_new_card_on_the_line_of_one_that_was_kept_goes(make):
    [kept] = read_before((), 0)
    made = await make(cards(*(english(n, line=5 if n == 7 else None) for n in range(6, 12))), kept=[kept])
    assert 5 not in [card.line for card in made] and "another card stands on line 5" in notes_on(make, 5)


async def test_never_more_than_four_requests_are_under_way(make):
    await make()
    assert (make.models.most_at_once, make.models.too_many) == (at_once.MOST, 0) and at_once.MOST == 4 < AT_ONCE


async def test_a_card_about_which_nothing_is_heard_twice_falls_alone(make):
    silent = [refused(500), refused(500)]
    made = await make(checks=silent)  # of six first looks, the first two break off, and are asked again
    assert len(made) == 6
    made = await make(puts={"What did Shyam do at one?": silent})
    assert [card.line for card in made] == [6, 7, 8, 9, 10] and "Sarvam gave no answer, twice" in notes_on(make, 5)


async def test_a_refusal_and_the_end_of_the_money_end_the_making(make, tmp_path):
    with pytest.raises(NotBilled):
        await make(refused(401))
    with pytest.raises(NotBilled):
        await make(puts={"Shyam at one": refused(401)})
    with pytest.raises(OutOfMoney):
        await make(purse=spend_everything(tmp_path))
    assert make.models.requests == 0


async def test_each_request_stands_in_the_ledger_before_it_is_sent(make, tmp_path):
    await make()
    rows = [json.loads(row) for row in (tmp_path / "ledger.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 2 * make.models.requests, "each at its most first, and then at what it cost"
    first = [row for row in rows if row["amount"] == "on its way"]
    assert len(first) == make.models.requests and all(row["rupees"] > 0 and row["command"] == "worker" for row in first)


async def test_a_card_that_calls_her_ours_is_noted_too(make):
    ours = english(title={"en": "Your mother"})
    made = await make(*2 * [cards(ours, *(english(n) for n in range(1, 6)))])
    assert [card.line for card in made] == [6, 7, 8, 9, 10] and notes_on(make, 5) == ['it says "Your mother"']


# Nobody is in it

MAKING = (at_once, given, languages, making, proved, read_back, record, sentence, written)


def test_no_function_of_the_making_takes_a_person_a_notebook_or_a_store():
    taken = set()
    for module in MAKING:
        for _, one in inspect.getmembers(module, lambda one: inspect.isfunction(one) or inspect.isclass(one)):
            if one.__module__ == module.__name__:
                functions = [one] if inspect.isfunction(one) else [each for _, each in inspect.getmembers(one, inspect.isfunction)]
                taken |= {name for each in functions for name in inspect.signature(each).parameters}
    assert {"night", "client", "purse"} <= taken
    assert not [name for name in taken if re.search("person|people|notebook|db|store|club|asked_by|whose", name)]


def test_the_making_opens_no_store_and_nothing_that_runs_for_somebody_makes_a_card():
    ours = {path for path in (REPO / "worker" / "smaran").glob("*.py") if path.name != "own.py"}
    evening = set((REPO / "worker" / "open_evening").glob("*.py"))  # a command too, which is run once
    for path in ours:
        assert not re.search(r"^\s*(?:from|import) (?:server|worker\.notebook|sqlite3)", path.read_text(encoding="utf-8"), re.MULTILINE), path.name
    for path in {*(REPO / "server").rglob("*.py"), *(REPO / "worker").rglob("*.py")} - ours - evening:
        assert not re.search(r"worker\.smaran(?:\.| import )(?:night|making|written|proved)\b", path.read_text(encoding="utf-8")), path.name
        assert "worker.open_evening" not in path.read_text(encoding="utf-8"), path.name


async def test_what_is_asked_of_the_models_holds_the_book_and_nothing_else(make, made_night):
    await make()
    text = make.models.asked_to_write[0]["messages"][0]["content"]
    assert LINES["en"][13] in text and LINES["en"][1] not in make.models.everything_asked
