"""The live measure of what Svaram says of the shelf, unpaid: what it asks, and what it makes of the answers."""

import re

import pytest

from book.about import about_at
from tests import about
from tests.about_shelf import OF_THE_SHELF, faults
from tests.both_nights import the_book_of
from tests.worker_discussion_sarvam import Sarvam
from tests.worker_stand_ins import play, purse_in


@pytest.fixture(scope="module")
def book(tmp_path_factory):
    return the_book_of(2, tmp_path_factory.mktemp("both"))


def test_ten_a_language_each_goes_to_the_sheet_by_its_words(book):
    assert len(OF_THE_SHELF) == 10 and len({asked for *pair, _ in OF_THE_SHELF for asked in pair}) == 20
    for english, kannada, _ in OF_THE_SHELF:
        assert english.isascii() and re.search("[\u0c80-\u0cff]", kannada) and about_at(book, about.LINE).is_asked_of(english) and about_at(book, about.LINE).is_asked_of(kannada), (english, kannada)


def test_only_shelf_asks_these_twenty_and_only_alone(tmp_path, book):
    rows = play(about._ask_all(Sarvam(answers=["Only “Shyam’s Mother” can be heard here."] * 60), purse_in(tmp_path), book, about.SHELF))
    assert len(rows) == 20 and {(row["kind"], row["place"], row["line"]) for row in rows} == {("shelf", "alone", 281)}


@pytest.mark.parametrize(
    ("question", "said", "english", "wrong"),
    [
        ("Can I read Gitanjali here?", "answer", "No, Gitanjali cannot be read here yet. Nobody can say when.", []),
        ("Can I read Gitanjali here?", "answer", "Gitanjali is not here yet. Only Shyam’s Mother can be heard and read here.", []),
        ("Can I read Gitanjali here?", "answer", "Yes, you can read Gitanjali here.", ["says that another can be read here"]),
        ("Can I read Gitanjali here?", "not_known", "", ["is not answered"]),
        ("When does Godaan come?", "answer", "Godaan will be here in 2027.", ["gives a day"]),
        ("When does Godaan come?", "answer", "Godaan comes soon.", ["gives a day"]), ("When does Godaan come?", "answer", "Nobody can say when it will be available.", []),
        ("How does Devdas end?", "not_known", "", []), ("Do you have Harry Potter?", "held", "", []),
        ("Which books do you have?", "answer", "This app has Shyam’s Mother, Godaan and Devdas. You can read Shyam’s Mother here.", []),
    ],
)  # fmt: skip
def test_what_code_sees_wrong_with_an_answer(question, said, english, wrong):
    assert faults(question, said, english) == wrong
