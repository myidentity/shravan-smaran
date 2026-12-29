"""The cards of a night: a file beside its texts, the same for everybody who has finished it."""

import json
import re

import pytest

from book.books import BOOKS
from book.cards import DRAWINGS, GIVEN, LONGEST, TOGETHER, Card, cards_file, load_cards, sound_file, write_cards
from book.hindi import finds
from book.languages import LANGUAGES, foreign_letter
from book.reading import Night
from tests.made_cards import CARDS, cards_in
from tests.made_night import FIRST, LAST, PART

THE_BOOK = Night()


def test_what_is_written_is_read_again(tmp_path):
    cards = [Card(**card) for card in CARDS]
    write_cards(tmp_path / "cards.json", cards)
    assert load_cards(tmp_path / "cards.json") == cards


def test_a_night_without_the_file_has_no_cards(tmp_path):
    assert load_cards(tmp_path / "none.json") == []


def test_everybody_is_given_the_first_three_that_were_not_dropped(tmp_path, made_night):
    assert [card.number for card in made_night.cards()] == [1, 3, 4], "number 2 was dropped, 5 is one too many"
    assert len(made_night.cards()) == GIVEN == 3
    assert made_night.card(3).line == 9 and made_night.card(2) is None and made_night.card(99) is None


def test_a_card_is_given_only_when_it_stands_in_every_language_that_can_be_chosen(made_night):
    path = cards_file(PART, made_night.folder)
    as_it_was = path.read_text(encoding="utf-8")
    whole = json.loads(as_it_was)
    del whole["cards"][0]["question"]["kn"]
    path.write_text(json.dumps(whole), encoding="utf-8")
    try:
        night = Night(folder=made_night.folder, sounds=made_night.sounds, part=PART)
        assert [card.number for card in night.cards()] == [3, 4, 5]
    finally:
        path.write_text(as_it_was, encoding="utf-8")  # the made-up night is everybody's: the tests after this one get its cards whole


def test_the_sound_of_a_side_is_there_or_it_is_not(made_night):
    path = sound_file(made_night.sounds, "en", 1, "front")
    assert made_night.card_sound("en", 1, "front") == path and path.exists()
    assert made_night.card_sound("en", 1, "back") is None
    assert made_night.card_sound("xx", 1, "front") is None and made_night.card_sound("en", 1, "../../en/part-2") is None


def test_the_longest_of_each_part():
    assert LONGEST == {"question": 90, "title": 32, "point": 90, "line": 90} and TOGETHER == 180


def test_the_made_up_cards_are_cards_of_the_made_up_night():
    for card in CARDS:
        assert FIRST <= card["line"] <= LAST and card["drawing"] in DRAWINGS
    assert len(DRAWINGS) == 7
    assert cards_in.__doc__


def has_room(card, lines):
    """`lines`: {language: the book's line under the card}."""
    texts = [("question", card.question), ("title", card.title), *(("point", point) for point in card.points), ("line", lines)]
    each = all(len(text) <= LONGEST[part] for part, by_language in texts for text in by_language.values())
    return each and all(sum(len(point[code]) for point in card.points) <= TOGETHER for code in lines)


def test_the_cards_of_the_book_itself_stand_in_every_language_and_have_room():
    path = cards_file(THE_BOOK.part, THE_BOOK.folder)
    if not path.exists():
        pytest.skip("they are not made yet")
    for card in load_cards(path):
        assert THE_BOOK.first <= card.line <= THE_BOOK.last
        assert all(card.stands_in(code) for code in ("en", "kn"))
        assert has_room(card, {code: THE_BOOK.lines(code)[card.line] for code in ("en", "kn")})
    given = [card for card in load_cards(path) if not card.dropped][:GIVEN]
    assert len({card.drawing for card in given}) == len(given), "no two have the same drawing"


@pytest.mark.parametrize(("key", "number"), [(book.key, number) for book in BOOKS.values() for number in book.nights])
def test_the_cards_that_are_given_stand_in_hindi_too_in_its_own_letters_and_have_room(key, number):
    """Of a dropped card nothing was put into Hindi: nobody is given it."""
    book = BOOKS[key]
    night = Night(book=book, beside=()).in_the_making(number)
    given = night.cards()
    assert len(given) == GIVEN and all(card.stands_in("hi") for card in given)
    for card in given:
        assert has_room(card, {"hi": night.lines("hi")[card.line]}), card.number
        for text in (card.question, card.title, *card.points):
            assert foreign_letter(text["hi"], LANGUAGES["hi"]) is None and not re.search("[A-Za-z०-९]", text["hi"]) and text["hi"] == text["hi"].strip(), text["hi"]
        assert card.question["hi"].endswith("?") and all(point["hi"].endswith("।") for point in card.points) and not card.title["hi"].endswith("।")
    names = [name for name in night.all_names() if "hi" in name.spelled]
    for card in given:  # who is named in English is named in Hindi, but for the chief, who is called what the book calls him there
        for text in (card.question, card.title, *card.points):
            english = {name.spelled["en"] for name in names if finds(name, "en").search(text["en"])}
            assert english <= {name.spelled["en"] for name in names if finds(name, "hi").search(text["hi"])}, text["en"]
