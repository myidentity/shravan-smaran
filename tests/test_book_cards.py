"""The cards of a night: a file beside its texts, the same for everybody who has finished it."""

import json

import pytest

from book.cards import DRAWINGS, GIVEN, LONGEST, Card, cards_file, is_short, load_cards, sound_file, write_cards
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
    whole = json.loads(path.read_text(encoding="utf-8"))
    del whole["cards"][0]["question"]["kn"]
    path.write_text(json.dumps(whole), encoding="utf-8")
    night = Night(folder=made_night.folder, sounds=made_night.sounds, part=PART)
    assert [card.number for card in night.cards()] == [3, 4, 5]


def test_the_sound_of_a_side_is_there_or_it_is_not(made_night):
    path = sound_file(made_night.sounds, "en", 1, "front")
    assert made_night.card_sound("en", 1, "front") == path and path.exists()
    assert made_night.card_sound("en", 1, "back") is None
    assert made_night.card_sound("xx", 1, "front") is None and made_night.card_sound("en", 1, "../../en/part-2") is None


@pytest.mark.parametrize("part", LONGEST)
def test_what_is_longer_than_its_place_is_too_long_in_any_language(part):
    card = Card(**CARDS[0])
    lines = {"en": "a" * 90, "kn": "ಅ" * 90}
    assert is_short(card, lines)
    much = "x" * (LONGEST[part] + 1)
    if part == "line":
        assert not is_short(card, {**lines, "kn": "ಅ" * 91})
    else:
        texts = [{"en": "short", "kn": much}] if part == "point" else {"en": "short", "kn": much}
        assert not is_short(Card(**{**CARDS[0], "points" if part == "point" else part: texts}), lines)


def test_the_longest_of_each_part():
    assert LONGEST == {"question": 64, "title": 32, "point": 60, "line": 90}


def test_the_made_up_cards_are_cards_of_the_made_up_night():
    for card in CARDS:
        assert FIRST <= card["line"] <= LAST and card["drawing"] in DRAWINGS
    assert len(DRAWINGS) == 7
    assert cards_in.__doc__


def test_the_cards_of_the_book_itself_stand_in_every_language_and_have_room():
    path = cards_file(THE_BOOK.part, THE_BOOK.folder)
    if not path.exists():
        pytest.skip("they are not made yet")
    for card in load_cards(path):
        assert THE_BOOK.first <= card.line <= THE_BOOK.last
        for code in ("en", "kn"):
            assert is_short(card, {code: THE_BOOK.lines(code)[card.line]})
    given = [card for card in load_cards(path) if not card.dropped][:GIVEN]
    assert len({card.drawing for card in given}) == len(given), "no two have the same drawing"
