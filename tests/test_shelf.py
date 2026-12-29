"""The shelf of books, as `book/shelf.py` reads it: a book stands there only with its right and its source, and says itself whether it can be read. On rows that are made up."""

import copy
import json

import pytest

from book.reading import Night
from book.sarvam import Plain
from book.shelf import WORDS, can_be_read, load_shelf
from tests.both_nights import the_book_of
from tests.made_second import two_books_in

LANGUAGES = {"mr": {"en": "Marathi", "kn": "ಮರಾಠಿ", "hi": "मराठी"}, "bn": {"en": "Bengali", "kn": "ಬಂಗಾಳಿ", "hi": "बांग्ला"}, "en": {"en": "English", "kn": "ಇಂಗ್ಲಿಷ್", "hi": "अंग्रेज़ी"}}
FIRST = {
    "id": "shyamchi_aai", "also": ["Shyamchi Aai"], "years": {"en": "1899 to 1950", "kn": "1899 ರಿಂದ 1950", "hi": "1899 से 1950"}, "died": 1950, "language": "mr", "moods": "a mother and her son",
    "free": {"says": "Its writer died in 1950.", "address": "https://example.org/sane"},
    "source": {"site": "Marathi Wikibooks", "page": "श्यामची आई", "address": "https://mr.wikibooks.org/wiki/x", "revision": 36413, "seen": "2026-12-25", "lies_there": "whole, 42 nights"},
}  # fmt: skip
SECOND = {
    **FIRST, "id": "the_well", "name": {"en": "The Well", "kn": "ಬಾವಿ", "hi": "कुआँ"}, "also": ["A Well"], "writer": {"en": "A Writer", "kn": "ಒಬ್ಬ ಲೇಖಕ", "hi": "एक लेखक"}, "language": "bn", "died": "ancient",
    "years": {"en": "more than two thousand years ago", "kn": "ಎರಡು ಸಾವಿರ ವರ್ಷಗಳ ಹಿಂದೆ", "hi": "दो हज़ार साल से भी पहले"}, "says": {"en": "A village has one well, and two families.", "kn": "ಒಂದು ಹಳ್ಳಿ, ಒಂದೇ ಬಾವಿ, ಎರಡು ಮನೆಗಳು.", "hi": "एक गाँव में एक कुआँ है, और दो घर।"},
}  # fmt: skip
EXAMPLES = [{"id": "the_well", "says": {"en": "Something about water", "kn": "ನೀರಿನ ಬಗ್ಗೆ ಏನಾದರೂ", "hi": "पानी के बारे में कुछ"}}]


@pytest.fixture
def shelf_of(tmp_path):
    def write(*rows, examples=EXAMPLES):
        path = tmp_path / "shelf.json"
        path.write_text(json.dumps({"languages": LANGUAGES, "examples": examples, "books": rows}, ensure_ascii=False), encoding="utf-8")
        return load_shelf(path)

    return write


def changed(row, *way, to=None):
    """The same row with one thing in it changed, or taken out."""
    row = copy.deepcopy(row)
    *before, last = way
    place = row
    for one in before:
        place = place[one]
    if to is None:
        del place[last]
    else:
        place[last] = to
    return row


# The right, and the source


@pytest.mark.parametrize(("died", "stands"), [(1965, True), (1941, True), ("ancient", True), (1966, False), (2024, False), ("1941", False), ("long ago", False), (True, False)])
def test_only_a_book_whose_writer_died_in_1965_or_earlier_or_an_ancient_one_stands_there(shelf_of, died, stands):
    row = changed(SECOND, "died", to=died)
    if stands:
        assert [book.id for book in shelf_of(FIRST, row).books] == ["shyamchi_aai", "the_well"]
    else:
        with pytest.raises(Plain, match="the_well"):
            shelf_of(FIRST, row)


@pytest.mark.parametrize(
    "way", [("died",), ("free", "says"), ("free", "address"), ("source",), ("source", "site"), ("source", "page"), ("source", "address"), ("source", "revision"), ("source", "seen"), ("source", "lies_there"), ("years",),
            ("moods",), ("language",), ("says", "kn"), ("says", "hi"), ("name", "en"), ("name", "hi"), ("writer", "kn")],
)  # fmt: skip
def test_a_row_that_lacks_a_part_of_its_proof_or_of_its_words_does_not_stand_there(shelf_of, way):
    with pytest.raises(Plain, match="the_well"):
        shelf_of(FIRST, changed(SECOND, *way))
    with pytest.raises(Plain, match="the_well"):
        shelf_of(FIRST, changed(SECOND, *way, to=""))


@pytest.mark.parametrize(
    ("way", "to"),
    [
        (("says", "en"), "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen"),
        (("moods",), " ".join(["mood"] * 31)),
        (("language",), "fr"),
        (("source", "address"), "ftp://example.org"),
        (("id",), "The Well"),
    ],
)
def test_nor_one_that_says_too_much_or_what_nobody_knows(shelf_of, way, to):
    with pytest.raises(Plain):
        shelf_of(FIRST, changed(SECOND, *way, to=to))


COMES_FROM = {code: {"short": "From a well", "says": ["Somebody wrote it down."]} for code in ("en", "kn", "hi")}


def test_where_a_book_comes_from_is_told_where_its_row_says_it(shelf_of):
    first, second = shelf_of(FIRST, changed(SECOND, "comes_from", to=COMES_FROM)).told("kn", {})["books"]
    assert "comes_from" not in first and second["comes_from"] == COMES_FROM["kn"]


@pytest.mark.parametrize(("way", "to"), [(("kn",), None), (("hi",), None), (("kn", "short"), " "), (("hi", "says"), []), (("en", "says"), []), (("en", "says"), ["", "It has a rope."]), (("en", "says"), "One sentence.")])
def test_and_is_never_half_there(shelf_of, way, to):
    with pytest.raises(Plain, match="the_well may not stand on the shelf: where it comes from"):
        shelf_of(FIRST, changed(changed(SECOND, "comes_from", to=COMES_FROM), "comes_from", *way, to=to))


def test_an_example_is_said_in_every_language_too(shelf_of):
    with pytest.raises(Plain, match="every language"):
        shelf_of(FIRST, SECOND, examples=[changed(EXAMPLES[0], "says", "hi")])


def test_the_first_row_is_called_in_hindi_what_the_pages_own_words_say(tmp_path):
    for code in ("en", "kn"):
        (tmp_path / f"{code}.json").write_text((WORDS / f"{code}.json").read_text(encoding="utf-8"), encoding="utf-8")
    (tmp_path / "hi.json").write_text(json.dumps({"alone": {"book": "श्याम की माँ", "writer": "साने गुरुजी", "about": "एक लड़का और उसकी माँ।"}}), encoding="utf-8")
    path = tmp_path / "shelf.json"
    path.write_text(json.dumps({"languages": LANGUAGES, "examples": EXAMPLES, "books": [FIRST, SECOND]}, ensure_ascii=False), encoding="utf-8")
    first, second = load_shelf(path, tmp_path).told("hi", {})["books"]
    assert (first["name"], first["language"], second["says"]) == ("श्याम की माँ", "मराठी", SECOND["says"]["hi"])


def test_no_book_stands_there_twice_and_an_example_brings_one_that_is_there(shelf_of):
    with pytest.raises(Plain, match="twice"):
        shelf_of(FIRST, SECOND, SECOND)
    with pytest.raises(Plain, match="godaan"):
        shelf_of(FIRST, SECOND, examples=[{**EXAMPLES[0], "id": "godaan"}])


# What the page is told


def test_the_first_row_takes_its_name_its_writer_and_its_sentence_from_the_pages_own_words(shelf_of):
    words = {code: json.loads(open(f"page/words/{code}.json", encoding="utf-8").read())["alone"] for code in ("en", "kn")}
    shelf = shelf_of(FIRST, SECOND)
    for code in ("en", "kn"):
        first = shelf.told(code, {})["books"][0]
        assert (first["name"], first["writer"], first["says"]) == (words[code]["book"], words[code]["writer"], words[code]["about"])


def test_a_page_is_told_what_it_shows_and_nothing_else_of_a_row(shelf_of):
    told = shelf_of(FIRST, SECOND, examples=[{"id": "shyamchi_aai", "says": EXAMPLES[0]["says"]}]).told("kn", {"shyamchi_aai": 2})
    assert told == {
        "books": [
            {**told["books"][0], "id": "shyamchi_aai", "language": "ಮರಾಠಿ", "years": "1899 ರಿಂದ 1950", "nights": 2},
            {"id": "the_well", "name": "ಬಾವಿ", "writer": "ಒಬ್ಬ ಲೇಖಕ", "years": "ಎರಡು ಸಾವಿರ ವರ್ಷಗಳ ಹಿಂದೆ", "language": "ಬಂಗಾಳಿ", "says": "ಒಂದು ಹಳ್ಳಿ, ಒಂದೇ ಬಾವಿ, ಎರಡು ಮನೆಗಳು.", "nights": None},
        ],
        "examples": ["ನೀರಿನ ಬಗ್ಗೆ ಏನಾದರೂ"],
    }
    assert set(told["books"][0]) == {"id", "name", "writer", "years", "language", "says", "nights"}


@pytest.mark.parametrize(("here", "says"), [({}, []), ({"the_well": 1}, ["Something about water"]), ({"shyamchi_aai": 2}, ["A mother"]), ({"shyamchi_aai": 2, "the_well": 1}, ["Something about water", "A mother"])])
def test_an_example_is_told_only_while_its_book_can_be_read(shelf_of, here, says):
    shelf = shelf_of(FIRST, SECOND, examples=[*EXAMPLES, {"id": "shyamchi_aai", "says": {"en": "A mother", "kn": "ಒಬ್ಬ ತಾಯಿ", "hi": "एक माँ"}}])
    assert shelf.told("en", here)["examples"] == says


# Which can be read


@pytest.mark.parametrize("here", [1, 2])
def test_which_books_can_be_read_is_found_from_what_is_here(tmp_path, here):
    assert can_be_read(the_book_of(here, tmp_path)) == {"shyamchi_aai": here}


def test_a_book_of_whose_first_part_anything_is_missing_cannot_be_read(tmp_path):
    book = the_book_of(2, tmp_path)
    next((book.sounds / "kn").glob("card-*-back.m4a")).unlink()
    assert can_be_read(Night(folder=book.folder, sounds=book.sounds, part=2)) == {}


def test_a_second_book_of_whose_first_part_everything_is_here_can_be_read_too(tmp_path):
    book = two_books_in(tmp_path)
    for file in book.nights[0].missing(book.ready()):
        file.touch()  # the voices that the made-up cards of the first one lack
    assert can_be_read(book) == {"shyamchi_aai": 2, "hungry_stones": 1}
    sound = book.beside[0].sounds / "kn" / "card-10003-back.m4a"
    sound.unlink()
    alone = Night(folder=book.folder, sounds=book.sounds, part=book.part, beside=(Night(folder=book.beside[0].folder, sounds=book.beside[0].sounds, book=book.beside[0].book),))
    assert can_be_read(alone) == {"shyamchi_aai": 2}, "with one voice missing it is not here"
