"""The cards of the third book: what the models are given for them, what whoever reads them is shown, and the three that are there. It is the first book here whose own language is one of the two that
can be chosen."""

import re
from dataclasses import replace

import pytest

from book.books import BOOKS
from book.cards import LONGEST, Card
from book.night import lines_in
from book.one_night import OneNight
from book.reading import WORDS
from tests.made_cards import CARDS
from tests.made_second import second_in
from tests.made_third import third_in
from tests.test_words_alone import words_of
from worker.into_language import _fault_of, asked_to_put, names_in_it
from worker.of_a_book import from_english, takes_for_ours
from worker.smaran.given import for_the_part, with_room
from worker.smaran.shown import shown

BOOK = BOOKS["koti_chennaya"]


@pytest.fixture
def written_in_kannada(tmp_path):
    """The made-up second book as if it had been written in Kannada."""
    second = second_in(tmp_path)
    return OneNight(1, second.folder, second.sounds, 1, WORDS, replace(second.book, original="kn"))


def test_the_line_of_a_book_that_was_written_in_kannada_is_shown_once_in_kannada(written_in_kannada):
    line = written_in_kannada.first
    in_two = {part: {code: CARDS[0][part][code] for code in ("en", "kn")} for part in ("question", "title")}  # as a card comes from its making
    points = [{code: point[code] for code in ("en", "kn")} for point in CARDS[0]["points"]]
    card = Card(**{**CARDS[0], **in_two, "points": points, "number": 10001, "line": line})
    rows = [{"language": "kn", "back": "x", "same": None, "found": False}] * (2 + len(card.points))
    text = shown([card], {card.number: rows}, written_in_kannada)
    there = [row for row in text[1 : text.index("  question")] if row.startswith("    ")]
    assert [row.split()[0] for row in there] == ["en", "kn"] and written_in_kannada.lines("kn")[line] in there[1]


def test_the_writer_is_told_which_lines_have_room_and_to_make_no_card_of_the_insult(tmp_path):
    night = third_in(tmp_path).in_the_making(1)  # with a sound of its own: which languages can be chosen is asked of the sound, and git carries none
    assert night.ready() == ["en", "kn"]
    given, room = for_the_part(night), with_room(night)
    told = given.to_write[0]["content"]
    assert len(room) == 52 and all(max(len(night.lines(code)[n]) for code in ("en", "kn")) <= LONGEST["line"] for n in room)
    assert "copied letter for letter\nfrom the Kannada" in told and "the author's Kannada" in told
    assert "Make no card of what the minister shouts at Deyi" in told and "rests on one of the lines that follow" in told
    assert not re.search(r"Shyam|Bengali|Marathi|traveller", told)


def test_no_word_of_the_book_brings_a_name_into_the_kannada_that_the_english_has_not():
    """ "The chief" was to be written as the Ballala; then the check of the names found one who was not named, and threw out every question about the chief."""
    given = from_english(words_of("kn")["svaram"], BOOK)
    for english, theirs, found in given["words"]:
        assert names_in_it(theirs, "kn", BOOK) == names_in_it(english, "en", BOOK) == [], english
        assert re.search(found, theirs), english
    assert [row[1] for row in given["of_the_book"] if row[0] == "milestone"] == ["ಮೈಲಿಗಲ್ಲು"], "else a model writes the English word in Kannada letters"
    asked, came = "How did the chief reward Deyi for saving his life?", "ತನ್ನ ಪ್ರಾಣ ಉಳಿಸಿದ್ದಕ್ಕೆ ಅಧಿಕಾರಿಯು ದೇಯಿಗೆ ಏನು ಬಹುಮಾನ ಕೊಟ್ಟನು?"
    assert "chief = ಅಧಿಕಾರಿ" in asked_to_put(asked, "kn", given, book=BOOK)[0]["content"]
    assert _fault_of(came, asked, "kn", given, BOOK) is None and _fault_of(came.replace("ಅಧಿಕಾರಿಯು", "ಅವನು"), asked, "kn", given, BOOK) == "a word of the book"
    assert _fault_of(came.replace("ಅಧಿಕಾರಿಯು", "ಬಲ್ಲಾಳನು"), asked, "kn", given, BOOK) == "names"


def test_the_chief_is_said_with_the_word_by_which_the_book_explains_a_ballala():
    """Line 20004. "ನಾಯಕ", which was given before, reads as the hero of a story; where a model writes it all the same no answer is lost by it."""
    assert "ಮತ್ತೊಬ್ಬ ಅಧಿಕಾರಿ ಇದ್ದನು; ಇವನಿಗೆ ಬಲ್ಲಾಳ ಎಂದು ಹೆಸರು" in lines_in("kn", book=BOOK)[20004]
    given = from_english(words_of("kn")["svaram"], BOOK)
    [(_, theirs, found)] = [row for row in given["words"] if row[0] == "chief"]
    assert theirs == "ಅಧಿಕಾರಿ" and "ನಾಯಕ" not in "".join(same for _, same in given["examples"])
    assert _fault_of("ನಾಯಕನು ದೇಯಿಗೆ ಒಡವೆ ಕೊಟ್ಟನು.", "The chief gave Deyi ornaments.", "kn", given, BOOK) is None
    assert takes_for_ours("ನಮ್ಮ ಅಧಿಕಾರಿ ಅವಳನ್ನು ಕರೆಸಿದನು.", "kn", BOOK) and takes_for_ours("ನಮ್ಮ ನಾಯಕ ಅವಳನ್ನು ಕರೆಸಿದನು.", "kn", BOOK) and not takes_for_ours("ಅಧಿಕಾರಿ ಅವಳನ್ನು ಕರೆಸಿದನು.", "kn", BOOK)
