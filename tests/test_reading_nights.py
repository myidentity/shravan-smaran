"""The book of two nights: in which night a line stands, that Night Two is here only when all of it is, and that nobody is given anything of a night she has not begun."""

import json

import pytest

from book.about import SHEET
from book.cards import cards_file, sound_file
from book.night import text_file, times_file
from book.one_night import called_file
from book.pictures import pictures_file
from book.reading import Night
from tests.both_nights import the_book_of
from tests.made_night import CALLED, FIRST, LAST, LINES, LINES_OF_TWO, TWO_FIRST, TWO_LAST, night_in


@pytest.fixture
def book(tmp_path):
    """One of its own, whose files a test takes away."""
    return night_in(tmp_path)


def opened_again(book):
    return Night(folder=book.folder, sounds=book.sounds, part=book.part)


def test_two_nights_are_here_and_a_line_says_in_which_it_stands(made_night):
    assert [(night.number, night.first, night.last) for night in made_night.nights] == [(1, 4, 13), (2, 14, 21)]
    assert [made_night.of(line).number for line in (1, FIRST - 1, FIRST, LAST, TWO_FIRST, TWO_LAST)] == [1, 1, 1, 1, 2, 2]
    assert made_night.numbered(2) is made_night.nights[1] and made_night.numbered(3) is None and made_night.numbered(True) is None and made_night.numbered("2") is None


def test_what_is_asked_without_a_line_is_night_ones(made_night):
    assert (made_night.first, made_night.last) == (FIRST, LAST) and [card.number for card in made_night.cards()] == [1, 3, 4]
    assert made_night.lines("en") == LINES["en"] | LINES_OF_TWO["en"], "but the lines are the book's"


def test_the_lines_up_to_hers_go_over_from_one_night_to_the_next_and_hold_none_after(made_night):
    assert list(made_night.up_to(LAST, "en")) == list(range(1, 14))
    assert list(made_night.up_to(15, "kn")) == list(range(1, 16)) and made_night.up_to(15, "kn")[15] == LINES_OF_TWO["kn"][15]


def test_a_card_and_its_sound_are_found_by_a_number_that_no_other_night_has(made_night):
    assert [card.number for card in made_night.numbered(2).cards()] == [11, 12, 13] and made_night.card(12).title["en"] == "Red, then dark"
    assert made_night.card(1).title["en"] == "A hidden key" and made_night.card(6) is None
    assert made_night.card_sound("kn", 13, "back").parent.parent.name == "night-02" and made_night.card_sound("en", 1, "front").parent.parent != made_night.card_sound("en", 11, "front").parent.parent


def test_who_is_who_goes_to_nobody_who_has_not_begun_the_night(made_night):
    assert "Bhika" not in made_night.who_up_to(LAST) and "Bhika" in made_night.who_up_to(TWO_FIRST) and made_night.who_up_to(TWO_FIRST).startswith(made_night.who)
    assert [name.spelled["en"] for name in made_night.people_up_to(LAST)] == ["Shyam"]
    assert [name.spelled["en"] for name in made_night.people_up_to(TWO_FIRST)] == ["Shyam", "Bhika"]
    assert made_night.names_somebody("Bhika came.", "en", TWO_FIRST) and not made_night.names_somebody("Bhika came.", "en", LAST) and not made_night.names_somebody("Bhika came.", "en")


@pytest.mark.parametrize(
    ("text", "language", "names"),
    [
        ("Ram asked him.", "en", True), ("It was Ram’s question.", "en", True), ("ಆಗ ರಾಮ ಕೇಳಿದನು.", "kn", True), ("ರಾಮನ ಪ್ರಶ್ನೆ ಅದು.", "kn", True), ("“ರಾಮ” ಎಂದರೆ?", "kn", True), ("SHYAM’S mother", "en", True),
        ("The Ramayana is an old poem.", "en", False), ("They walked up the ramp.", "en", False), ("A rampart is a wall.", "en", False), ("ಅವರು ಆರಾಮವಾಗಿದ್ದಾರೆ.", "kn", False), ("ಅದು ವಿರಾಮದ ಸಮಯ.", "kn", False),
    ],
)  # fmt: skip
def test_a_name_inside_another_word_names_nobody(tmp_path, text, language, names):
    """Ram comes in Night Two, and his three letters stand in many words: an answer about a custom would want a proof by the lines, which do not have it, and would not be said."""
    book = the_book_of(2, tmp_path)
    assert book.names_somebody(text, language, 400) == names


def test_the_minutes_of_a_night_and_what_is_left_of_it(made_night):
    two = made_night.numbered(2)
    assert two.seconds("en") == 8.0 and two.seconds("kn") == 10.5 and two.minutes("en") == 1, "never none"
    assert two.called == CALLED and made_night.nights[0].called == {}


# Night Two is here when all of it lies there, in every language that can be chosen


def everything(book):
    """Each file that Night Two needs, by what it is."""
    texts, sounds = book.folder, book.sounds.with_name("night-02")
    files = {"the author's text": text_file("mr", texts, 2), "who is who": texts / "night-02.who.txt", "its people": texts / "night-02.people.txt", "what it is called": called_file(texts, 2)}
    files |= {"its cards": cards_file(1, texts, 2), "the table of its pictures": pictures_file(1, texts, 2), "a picture": texts / "pictures" / "made-up-two" / "04.webp"}
    for code in ("en", "kn"):
        files |= {f"text {code}": text_file(code, texts, 2), f"times {code}": times_file(code, 1, texts, 2), f"sound {code}": sounds / code / "part-1.m4a"}
        files |= {f"card {number} {side} {code}": sound_file(sounds, code, number, side) for number in (11, 12, 13) for side in ("front", "back")}
    return files


def test_night_two_is_not_here_when_one_file_of_it_is_missing(book):
    assert len(opened_again(book).nights) == 2
    files = everything(book)
    assert len(files) == 25
    for what, path in files.items():
        held = path.read_bytes()
        path.unlink()
        again = opened_again(book)
        assert [night.number for night in again.nights] == [1], what
        assert again.lines("en") == LINES["en"] and again.who_up_to(99) == again.who and again.card(11) is None and again.of(15).number == 1, what
        path.write_bytes(held)
    assert len(opened_again(book).nights) == 2


def test_a_night_that_lacks_a_line_a_card_or_its_name_in_one_language_is_not_here(book):
    texts = book.folder
    for path, broken in (
        (text_file("kn", texts, 2), lambda text: text.replace("16\t", "99\t")),
        (cards_file(1, texts, 2), lambda text: text.replace('"dropped": false', '"dropped": true', 1)),
        (called_file(texts, 2), lambda _: json.dumps({"en": "The lamp on the hill"})),
        (pictures_file(1, texts, 2), lambda _: json.dumps({"folder": "made-up-two", "by_ear": [], "plates": []})),
    ):
        held = path.read_text(encoding="utf-8")
        assert broken(held) != held
        path.write_text(broken(held), encoding="utf-8")
        assert len(opened_again(book).nights) == 1, path.name
        path.write_text(held, encoding="utf-8")


def test_a_book_of_one_night_is_as_it_was(tmp_path):
    one = night_in(tmp_path, nights=1)
    assert len(one.nights) == 1 and one.numbered(2) is None and one.of(500).number == 1 and one.lines("kn") == LINES["kn"] and (one.folder / SHEET).exists()
