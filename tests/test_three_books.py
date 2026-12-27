"""Three books at hand, the third with its own texts and with files that stand for its sound: each line is answered by its own book alone, also where one of them lacks a file."""

import shutil
from dataclasses import replace

import pytest

from book.books import BOOKS
from book.cards import GIVEN, SIDES, load_cards, sound_file
from book.reading import Night
from tests.made_night import TWO_LAST, night_in
from tests.made_second import second_in
from tests.never_told import told_of_another

THIRD = BOOKS["koti_chennaya"]


def third_in(folder):
    """The third book's own files, copied, and a file for each sound that it needs."""
    texts, sounds = folder / "third-texts", folder / "third-sounds"
    shutil.copytree(THIRD.folder, texts)
    given = [card for card in load_cards(texts / "night-01.part-1.cards.json") if not card.dropped]
    assert len(given) == GIVEN
    for language in ("en", "kn"):
        (sounds / language).mkdir(parents=True)
        for path in (sounds / language / "part-1.m4a", *(sound_file(sounds, language, card.number, side) for card in given for side in SIDES)):
            path.write_bytes(b"stands for a sound")
    return Night(folder=texts, sounds=sounds, part=1, book=replace(THIRD, folder=texts))


def with_three(folder):
    first, second, third = night_in(folder / "first"), second_in(folder / "beside"), third_in(folder)
    return first, second, third


def together(first, *beside):
    """Opened anew: a book keeps what it has once found of its files."""
    fresh = [Night(folder=one.folder, sounds=one.sounds, part=one.part, book=one.book) for one in beside]
    return Night(folder=first.folder, sounds=first.sounds, part=first.part, beside=fresh)


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    return with_three(tmp_path_factory.mktemp("three"))


def test_each_line_and_each_card_is_answered_by_its_own_book(made):
    book = together(*made)
    first, second, third = book.books
    for line, one in ((0, first), (TWO_LAST, first), (9999, first), (10000, second), (10006, second), (19999, second), (20000, third), (20001, third), (20088, third)):
        assert book.book_at(line) is one, line
    assert book.line("kn", 20005).startswith("ಬಂಗರು, ಚೌಟರು") and book.line("en", 10003) == "Karim Khan said: do not sleep there."
    assert min(book.up_to(20005, "en")) == 20001 and max(book.up_to(20005, "en")) == 20005 and book.up_to(20000, "kn") == {}
    assert book.card(20002).line == 20018 and book.card(10002).line == 10003 and book.card(20001) is None, "one that was dropped is given to nobody"


@pytest.mark.parametrize("lost", ["about.txt", "names.json", "night-01.kn.tsv", "night-01.en.tsv", "night-01.called.json", "night-01.part-1.cards.json", "pictures/night-01/22.webp"])
def test_without_one_file_of_the_third_its_lines_are_nobodys_and_not_the_seconds(made, lost, tmp_path):
    """The second book was taken for that of line 20005 then: it is the last that begins before it."""
    first, second, third = made
    path = third.folder / lost
    shutil.move(path, tmp_path / "away")
    try:
        book = together(first, second, third)
        assert [one.book.key for one in book.books] == ["shyamchi_aai", "hungry_stones"]
        assert book.book_at(20005) is book and book.of(20005) is book.nights[-1], "as if nobody had ever heard of it: as it is where the second is not here"
        assert book.line("en", 20005) is None and book.card(20002) is None and book.book_at(10003) is book.books[1]
        assert "Karim Khan" not in [name.spelled["en"] for name in book.people_up_to(20005)]
    finally:
        shutil.move(tmp_path / "away", path)


def test_where_the_second_is_not_here_the_third_is_and_answers_for_itself_alone(made):
    first, second, third = made
    lost = second.folder / "about.txt"
    lost.rename(lost.with_suffix(".away"))
    try:
        book = together(first, second, third)
        assert [one.book.key for one in book.books] == ["shyamchi_aai", "koti_chennaya"]
        assert book.book_at(10003) is book and book.book_at(20005) is book.books[1]
    finally:
        lost.with_suffix(".away").rename(lost)


def test_who_lives_in_one_is_nobody_in_another(made):
    book = together(*made)
    assert book.names_somebody("Deyi heals him.", "en", 20050) and not book.names_somebody("Deyi heals him.", "en", 10003) and not book.names_somebody("Deyi heals him.", "en", 5)
    assert "ದೇಯಿ" in book.key_terms("kn", 20005) and "ದೇಯಿ" not in book.key_terms("kn", 10003) and "ಶ್ಯಾಮ" not in " ".join(book.key_terms("kn", 20005))
    assert "Deyi" in book.who_up_to(20001) and "Shyam" not in book.who_up_to(20001) and "Deyi" not in book.who_up_to(10003)


def test_no_line_of_one_book_tells_anything_of_anothers_own():
    for key, book in BOOKS.items():
        night = Night(book=book)
        assert [n for n, line in night.lines("en").items() if told_of_another(line, n)] == [], key
