"""A part of a book is a milestone in every sentence of the app's own. Every built screen is held to it where its words are read (`everything`, in `page_alone_browser.py` and
`page_together_fits.py`)."""

import pytest

from book.about import HAS, about_at
from tests.both_nights import the_book_of
from tests.milestones import NIGHT_BY_NUMBER, says_no_night
from tests.test_words_alone import said, words_of

CODES = pytest.mark.parametrize("code", ["en", "kn"])
WORD = {"en": "Milestone", "kn": "ಮೈಲಿಗಲ್ಲು"}


@CODES
def test_no_sentence_of_the_page_calls_a_part_of_a_book_a_night(code):
    sentences = says_no_night(list(said(words_of(code))))
    assert len(sentences) > 300
    assert [one.split()[0] for one in words_of(code)["alone"]["nights"]] == [WORD[code]] * 3


@CODES
def test_the_words_about_the_time_of_day_and_the_names_of_the_parts_stay(code):
    words = words_of(code)
    sentences = list(said(words))
    assert words["alone"]["part"] == {"en": "The banyan tree", "kn": "ಆಲದ ಮರ"}[code]
    assert {"en": "Tonight at {clock}", "kn": "ಇಂದು {clock}ಕ್ಕೆ"}[code] in sentences and {"en": "Before sleep", "kn": "ಮಲಗುವ ಮುಂಚೆ"}[code] in sentences


@pytest.mark.parametrize("here", [1, 2])
def test_the_sheet_says_milestone(tmp_path, here):
    text = about_at(the_book_of(here, tmp_path), 300).text(("en", "kn"))
    says_no_night(text.split("\n"))
    assert HAS[here] in text and "The book has 42 nights, and this app calls each of them a milestone." in text


@pytest.mark.parametrize(
    ("sentence", "is_one"),
    [
        ("You finished Night One.", True), ("ರಾತ್ರಿ 2 ಮುಗಿಯಿತು.", True), ("the second night", True), ("ಮೂರನೇ ರಾತ್ರಿ", True),
        ("Tonight at 8 pm", False), ("One memory each night.", False), ("ರಾತ್ರಿ 8 ಗಂಟೆಗೆ", False), ("ಭಾನುವಾರ, ರಾತ್ರಿ 8", False), ("ರಾತ್ರಿ 2 ಗಂಟೆ", False), ("You reached Milestone One.", False), ("On to Milestone Two", False),
    ],
)  # fmt: skip
def test_what_counts_as_such_a_name(sentence, is_one):
    assert bool(NIGHT_BY_NUMBER.search(sentence)) == is_one
