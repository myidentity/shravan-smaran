"""What code puts beside the models' choice at the shelf of books (`worker/shelf.py`): an example brings its own book first, and where nothing that was brought can be read here the nearest that can is
named. Over stand-ins."""

import asyncio

import pytest

from book.shelf import load_shelf
from server.limits import Limits
from tests.shelf_stand_ins import HERE, AtTheShelf, Wire, beside, chose, held
from tests.stand_in import written
from tests.worker_stand_ins import play, purse_in
from worker import spending
from worker.shelf import Asking
from worker.spending import Spending
from worker.suits import ABOUT_WORDS
from worker.turns import Turns

SHELF = load_shelf()
ROWS = {book.id: book for book in SHELF.books}
READ_HERE = ("shyamchi_aai", "hungry_stones", "koti_chennaya")
MEERA = spending.AtTheShelf("entry-x-own-1", "mark-1")
EXAMPLES = [(one["id"], code, says) for one in SHELF.examples for code, says in one["says"].items() if code in ABOUT_WORDS]  # the languages in which it can be asked
WROTE = {  # what a model may write of each: of two of them there is much that no sentence may say (`worker/kept_back.py`)
    "shyamchi_aai": {"en": "To hear with your own mother.", "kn": "ನಿಮ್ಮ ಅಮ್ಮನ ಜೊತೆ ಕೇಳಲು.", "hi": "अपनी माँ के साथ सुनने के लिए।"}, "hungry_stones": {"en": "A ghost story in an old white palace.", "kn": "ಹಳೆಯ ಬಿಳಿ ಅರಮನೆ, ಒಂದು ದೆವ್ವದ ಕಥೆ.", "hi": "पुराने सफ़ेद महल की एक भूत की कहानी।"},
    "koti_chennaya": {"en": "An old folk tale about a woman who can heal.", "kn": "ಪಂಜೆ ಮಂಗೇಶರಾವ್ ಬರೆದ ಹಳೆಯ ಜನಪದ ಕಥೆ.", "hi": "पंजे मंगेश राव की लिखी पुरानी लोककथा।"},
}  # fmt: skip
RHYME, SONGS = ("alice", "Rhymes and a white rabbit."), ("gitanjali", "Quiet songs full of rain.")


class Desk:
    def __init__(self, folder, near, *books, here=READ_HERE, sure=None, language="en"):
        into = [] if language == "en" else [written("In English")]
        self.sarvam, self.wire = AtTheShelf(writings=[*into, chose(*books)], checks=[sure] if sure else []), Wire({"query: ": beside(*near)})
        self.language, self.told = language, []
        self.asking = Asking(self.sarvam, self.wire.way(), Turns(5), Spending(purse_in(folder), Limits(), lambda: 1_798_000_000.0), 20, vectors=HERE, here={language: here})

    def asks(self, text="A rhyme"):
        async def whole():
            self.asking.take(text, self.language, MEERA, self.told.append)
            await asyncio.sleep(20)
            await self.asking.close()

        play(whole())
        return self.told[-1]

    @property
    def sent(self):
        return len(self.wire.asked) + len(self.sarvam.asked_to_write) + len(self.sarvam.asked_to_check)


@pytest.fixture
def desk(tmp_path):
    return lambda *what, **more: Desk(tmp_path, *what, **more)


# An example


@pytest.mark.parametrize("brings", [(SONGS,), (SONGS, RHYME, ("godaan", "A farmer.")), ()], ids=["another one", "three others", "nothing"])
@pytest.mark.parametrize(("book", "language", "text"), EXAMPLES)
def test_an_example_brings_its_own_book_first_also_when_the_model_has_left_it_out(desk, brings, book, language, text):
    told = desk(("gitanjali", "alice", "godaan", "devdas", "indulekha"), *brings, language=language).asks(f" {text} ")
    assert told["how"] == "found" and told["books"][0] == {"id": book, "why": ROWS[book].says[language]}
    assert [one["id"] for one in told["books"][1:]] == [one for one, _ in brings][:2] and "near" not in told


@pytest.mark.parametrize(("book", "language", "text"), EXAMPLES)
def test_with_the_sentence_that_was_written_for_it_where_the_model_put_it_second(desk, book, language, text):
    why = WROTE[book][language]
    told = desk((book, "gitanjali"), ("gitanjali", "?"), (book, why), language=language).asks(text)
    assert why != ROWS[book].says[language] and [one["id"] for one in told["books"]] == [book, "gitanjali"] and told["books"][0]["why"] == why


def test_an_example_whose_book_cannot_be_read_here_puts_nothing_first(desk):
    book, _, text = next(one for one in EXAMPLES if one[0] == "koti_chennaya" and one[1] == "en")
    told = desk(("gitanjali", book), SONGS, here=("shyamchi_aai",)).asks(text)
    assert [one["id"] for one in told["books"]] == ["gitanjali"]


def test_other_words_keep_the_order_that_the_model_gave(desk):
    told = desk(("gitanjali", "shyamchi_aai"), SONGS, ("shyamchi_aai", "A boy and his mother.")).asks("Something about a mother")
    assert [one["id"] for one in told["books"]] == ["gitanjali", "shyamchi_aai"]


# The nearest that can be read


def test_where_nothing_that_came_can_be_read_the_nearest_that_can_is_named_and_what_came_stays_as_it_was(desk):
    """It lies seventh: also one that was not among the five that the model was given."""
    one = desk(("alice", "gitanjali", "godaan", "devdas", "indulekha", "panchatantra", "koti_chennaya", "shyamchi_aai"), RHYME, SONGS)
    assert one.asks() == {"how": "found", "books": [{"id": book, "why": why} for book, why in (RHYME, SONGS)], "near": "koti_chennaya"}
    assert one.sent == 3, "no request more"


@pytest.mark.parametrize("first", [True, False])
def test_where_one_of_them_can_be_read_none_is_named_beside_them(desk, first):
    here = ("hungry_stones", "A palace that everybody avoids.")
    told = desk(("shyamchi_aai", "alice", "hungry_stones"), *([here, RHYME] if first else [RHYME, here])).asks()
    assert "near" not in told and len(told["books"]) == 2


def test_a_book_that_was_chosen_and_is_not_of_that_kind_counts_as_not_brought(desk):
    told = desk(("shyamchi_aai", "alice"), ("shyamchi_aai", "A boy and his mother."), RHYME, sure=held({"shyamchi_aai": 0.1}, shyamchi_aai=0.9, alice=0.9)).asks()
    assert [one["id"] for one in told["books"]] == ["alice"] and told["near"] == "shyamchi_aai"


def test_what_can_be_read_is_asked_of_the_language_of_whoever_asks(desk):
    """A book that lacks something in Hindi is not here for whoever reads Hindi, and is for the others."""
    book, _, text = next(one for one in EXAMPLES if one[0] == "koti_chennaya" and one[1] == "hi")
    asks = desk(("gitanjali", book), SONGS, language="hi")
    asks.asking._here = {"en": READ_HERE, "hi": ("shyamchi_aai",)}
    told = asks.asks(text)
    assert [one["id"] for one in told["books"]] == ["gitanjali"] and told["near"] == "shyamchi_aai"


def test_where_nothing_suits_none_is_named(desk):
    assert desk(("shyamchi_aai", "alice")).asks("Harry Potter") == {"how": "none", "books": []}


@pytest.mark.parametrize("here", [(), ("shyamchi_aai",)])
def test_only_a_book_that_can_be_read_here_is_ever_named(desk, here):
    told = desk(("alice", "hungry_stones", "koti_chennaya", "gitanjali", "shyamchi_aai"), RHYME, here=here).asks()
    assert told.get("near") == (here[0] if here else None) and [one["id"] for one in told["books"]] == ["alice"]
