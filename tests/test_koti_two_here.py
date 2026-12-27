"""The third book with both its milestones: who may open the second and what they lose by it, that nothing of it reaches anybody who has not come to the end of the first, whatever is sent by hand,
and that without one of its files everything is as with the first alone. Its own texts, with a sound that is made up."""

import json
import re
import shutil

import pytest

from book.about import about_at
from server.moves import Refused
from server.nights import told
from tests.made_third import KEY, NUMBER, THIRDS_FIRST, THIRDS_LAST, TWOS_FIRST, TWOS_LAST, called, three_books_in, together
from tests.server_alone import MadeReader
from tests.server_web import running


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    return three_books_in(tmp_path_factory.mktemp("both"), nights=2)


@pytest.fixture(scope="module")
def books(made):
    return together(*made)


@pytest.fixture
def reader(tmp_path, books):
    """Somebody who began with the third book."""
    one = MadeReader(tmp_path / "club.db", books)
    one.id, one.secret = one.moves.begin("kn", "eye", "a-page", "2027-01-15", "a-mark", KEY)
    return one


def place(reader):
    row = reader.moves.her(reader.id)
    return row.line, row.furthest


def rows(reader):
    return [(row["number"], row["stage"], row["first"], row["line"], row["called"]) for row in told(reader.night.book_numbered(NUMBER), reader.moves.her(reader.id))]


def reads(reader, first, last):
    """By eye, as many lines at a time as a page may send."""
    for line in range(first, last + 1, 44):
        reader.moves.read_far(reader.id, line, min(line + 43, last))


def finishes_one(reader):
    reads(reader, THIRDS_FIRST, THIRDS_LAST)
    reader.moves.leave(reader.id)


# It is here


def test_both_are_here_each_with_its_own_lines_name_pictures_and_cards(books):
    third = books.book_numbered(NUMBER)
    one, two = third.nights
    assert (one.first, one.last, two.first, two.last) == (20001, 20088, 20089, 20152) and (one.called["en"], two.called["en"], two.called["kn"]) == ("Deyi’s medicine", "The ball game", "ಚೆಂಡಾಟ")
    assert [card.number for card in one.cards()] == [20002, 20005, 20003] and len(two.cards()) == 3 and all(card.number > 20005 for card in two.cards())
    assert (one.pictures().folder, two.pictures().folder) == ("night-01", "night-02") and set(two.pictures().by_ear) & set(one.pictures().by_ear) == set()
    assert all(books.of(card.line) is two for card in two.cards()) and all(books.of(card.line) is one for card in one.cards())
    assert "This app has Milestone One and Milestone Two of the book; Milestone Three is not here yet." in about_at(books, TWOS_FIRST).text()


@pytest.mark.parametrize(
    "lost",
    ["night-02.kn.tsv", "night-02.en.tsv", "night-02.who.txt", "night-02.people.txt", "night-02.called.json", "night-02.en.part-1.times.json", "night-02.part-1.cards.json", "night-02.part-1.pictures.json", "pictures/night-02/14.webp",
     "../third-sounds/night-02/kn/part-1.m4a", "../third-sounds/night-02/en/card-{card}-back.m4a"],
)  # fmt: skip
def test_without_one_of_its_files_all_is_as_with_the_first_alone(made, books, lost, tmp_path):
    first, second, third = made
    path = third.folder / lost.format(card=books.book_numbered(NUMBER).nights[1].cards()[0].number)
    shutil.move(path, tmp_path / "away")
    try:
        book = together(first, second, third)
        its = book.book_numbered(NUMBER)
        assert [night.number for night in its.nights] == [1] and list(its.lines("en")) == list(range(20001, 20089)) and book.line("kn", TWOS_FIRST) is None
        assert "Milestone Two is not here yet." in about_at(book, THIRDS_LAST).text() and [card.number for card in its.nights[0].cards()] == [20002, 20005, 20003]
        assert not book.names_somebody("They live at Eraje.", "en", THIRDS_LAST) and "Okkaliga" not in book.who_up_to(THIRDS_LAST)
    finally:
        shutil.move(tmp_path / "away", path)


def test_what_a_model_is_given_at_the_end_of_the_first_holds_nothing_of_the_second(books):
    """Neither its lines, nor who is who in them, nor its names; and inside it nothing after her line."""
    assert max(books.up_to(THIRDS_LAST, "en")) == THIRDS_LAST and max(books.up_to(20131, "kn")) == 20131
    assert "distant uncle" not in books.who_up_to(THIRDS_LAST) and "distant uncle" in books.who_up_to(TWOS_FIRST)
    assert not {"Anilaje", "Eraje", "Okkaliga"} & {name.spelled["en"] for name in books.people_up_to(THIRDS_LAST)} and "Eraje" not in books.key_terms("en", THIRDS_LAST) and "Eraje" in books.key_terms("en", 20131)


# Who may open it


def test_it_opens_at_the_last_line_of_the_first_and_not_before(reader):
    reads(reader, THIRDS_FIRST, THIRDS_LAST - 1)
    before = place(reader)
    assert before[1] == 20087
    for move, what in ((reader.moves.go_on, ("ear", None, 2)), (reader.moves.go_on, ("eye", None, 2)), (reader.moves.restart, ("eye", 2)), (reader.moves.view, (THIRDS_LAST, TWOS_FIRST)), (reader.moves.read_far, (TWOS_FIRST, TWOS_FIRST + 9))):
        with pytest.raises(Refused):
            move(reader.id, *what)
    assert place(reader) == before
    assert [row[0] for row in rows(reader)] == [1], "and no word of it is told"
    reader.moves.view(reader.id, THIRDS_LAST - 3, THIRDS_LAST)
    reader.moves.leave(reader.id)
    assert rows(reader)[1] == (2, "not_begun", TWOS_FIRST, TWOS_FIRST, called(2)["kn"])


def test_the_first_ends_at_its_own_last_line_and_never_runs_on(reader):
    reader.moves.leave(reader.id)
    reader.moves.go_on(reader.id, "ear")
    reader.moves.at(reader.id, THIRDS_LAST)
    with pytest.raises(Refused):
        reader.moves.at(reader.id, TWOS_FIRST)  # the page of somebody whose sound went on
    assert place(reader) == (THIRDS_LAST, THIRDS_LAST)


def test_whoever_finished_the_first_before_the_second_was_here_finds_begin_and_has_lost_nothing(made, tmp_path, books):
    first, second, third = made
    away, sound = tmp_path / "away", third.sounds.with_name("night-02") / "kn" / "part-1.m4a"
    shutil.move(sound, away)
    try:
        one = MadeReader(tmp_path / "club.db", together(first, second, third))
        one.id, one.secret = one.moves.begin("kn", "eye", "a-page", "2027-01-15", "a-mark", KEY)
        finishes_one(one)
        assert [row[:2] for row in rows(one)] == [(1, "finished")]
        was = place(one)
    finally:
        shutil.move(away, sound)
    one.night = books
    one.again()
    assert [row[:3] for row in rows(one)] == [(1, "finished", THIRDS_FIRST), (2, "not_begun", TWOS_FIRST)] and place(one) == was and was[1] == THIRDS_LAST


def test_reading_the_second_to_its_end_moves_nothing_in_the_other_books_nor_the_first_milestone(reader):
    finishes_one(reader)
    before = [(one.book.key, row.line, row.furthest) for one, row in reader.moves.places.in_each(reader.id) if one.book.key != KEY]
    reader.moves.go_on(reader.id, "eye", None, 2)
    assert place(reader) == (TWOS_FIRST, THIRDS_LAST)
    reads(reader, TWOS_FIRST, TWOS_LAST)
    reader.moves.leave(reader.id)
    assert [row[:2] for row in rows(reader)] == [(1, "finished"), (2, "finished")] and place(reader)[1] == TWOS_LAST
    assert [(one.book.key, row.line, row.furthest) for one, row in reader.moves.places.in_each(reader.id) if one.book.key != KEY] == before


# Over the real server


def of_the_second(books):
    """Everything by which it could be known: its lines, its cards, its name, the places in it, its addresses."""
    two = books.book_numbered(NUMBER).nights[1]
    lines = [line for code in ("en", "kn") for line in two.lines(code).values() if len(line) > 12]
    cards = [text for card in two.cards() for part in (card.question, card.title, *card.points) for text in part.values()]
    return [*lines, *cards, *two.called.values(), "Eraje", "ಏರಜೆ", "night-02", "/night/2/"]


async def test_whoever_has_not_reached_the_first_gets_no_word_of_it_whatever_is_sent(tmp_path, books):
    async with running(tmp_path, books) as server:
        page = await server.alone()
        await page.hello()
        assert (await page.press("begin", code="en", way="eye", book=KEY))["t"] == "ok"
        for first in (THIRDS_FIRST, THIRDS_FIRST + 44):
            await page.view(first, min(first + 43, 20087))
        for t, what in (
            ("go_on", {"way": "ear", "night": 2}), ("go_on", {"way": "eye", "night": 2}), ("restart", {"way": "eye", "night": 2}), ("read_far", {"first": TWOS_FIRST, "last": TWOS_FIRST + 9}), ("night_cards", {"night": 2}),
        ):  # fmt: skip
            assert (await page.press(t, **what)) == {"t": "sorry", "n": page.told[-1]["n"]}, "and no word on why"
        for t, what in (("view", {"first": TWOS_FIRST, "last": TWOS_FIRST + 1}), ("view", {"first": THIRDS_LAST, "last": TWOS_FIRST}), ("at", {"line": TWOS_FIRST})):
            await page.send(t=t, **what)
        await page.press("here")
        everything = json.dumps(page.told, ensure_ascii=False)
        assert page.you["furthest"] == 20087 and [word for word in of_the_second(books) if word in everything] == [] and len(page.state["nights"]) == 1


async def test_its_addresses_give_its_own_lines_and_seconds(tmp_path, books):
    async with running(tmp_path, books) as server:
        for code in ("en", "kn"):
            async with server.http.get(f"{server.address}/book/{KEY}/night/2/{code}.json") as answer:
                assert answer.status == 200
                its = json.loads(await answer.read())
            assert (its["first"], its["last"]) == (TWOS_FIRST, TWOS_LAST) and set(map(int, its["lines"])) == set(range(TWOS_FIRST, TWOS_LAST + 1)) and re.search(rf"/book/{KEY}/sound/2/{code}\.m4a", its["sound"])
        async with server.http.get(f"{server.address}/book/{KEY}/night/3/en.json") as answer:
            assert answer.status == 404
