"""The second part of The Hungry Stones over the real server, with its real texts and cards and a sound that is made up: nobody who has not reached the end of the first part gets a word of it, whatever is
sent by hand; it never comes by itself; and beginning it, reading it and finishing it move nothing in another book, nor what the first part has left her."""

import json
import shutil

import pytest

from book.cards import load_cards
from book.reading import Night
from server.alone import AloneMoves
from server.moves import Refused
from tests.made_night import night_in
from tests.made_stones import KEY, NUMBER, ONES_FIRST, ONES_LAST, STONES, TWOS_FIRST, TWOS_LAST, beside_the_first, called, stones_in
from tests.server_alone import MadeReader
from tests.server_web import running

FIRST = "shyamchi_aai"
CARDS = [card for card in load_cards(STONES.folder / "night-02.part-1.cards.json") if not card.dropped][:3]


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    folder = tmp_path_factory.mktemp("stones")
    return night_in(folder / "first"), stones_in(folder)


@pytest.fixture
def books(made):
    return beside_the_first(*made)


@pytest.fixture(scope="module")
def its_own(made):
    """Everything by which it could be known: its lines, its cards, what it is called, the addresses of what belongs to it."""
    two = beside_the_first(*made).books[1].numbered(2)
    lines = [line for code in ("en", "kn") for line in two.lines(code).values()]
    said = [text for card in CARDS for part in (card.question, card.title, *card.points) for text in part.values()]
    return [*lines, *said, *called().values(), "/night/2/", "/sound/2/", "night-02"]


def told_of_it(page, its_own):
    everything = json.dumps(page.told, ensure_ascii=False)
    return [word for word in its_own if word in everything]


# Nobody who has not come so far


def test_it_is_here_whole_and_right_after_the_first_part(books):
    one, two = books.books[1].nights
    assert (one.first, one.last, two.first, two.last) == (10001, 10052, 10053, 10100) and [card.number for card in two.cards()] == [card.number for card in CARDS]
    assert len(CARDS) == 3 and min(card.number for card in CARDS) > max(card.number for card in load_cards(STONES.folder / "night-01.part-1.cards.json")), "no number that a card of the first part has"
    assert all(TWOS_FIRST <= card.line <= TWOS_LAST for card in CARDS)


async def test_whoever_has_not_finished_the_first_part_gets_no_word_of_it_whatever_is_sent(tmp_path, books, its_own):
    async with running(tmp_path, books) as server:
        page = await server.alone()
        await page.hello()
        await page.press("begin", code="en", way="eye", book=KEY)
        await page.view(ONES_FIRST, ONES_LAST - 1)
        for t, what in (
            ("go_on", {"way": "ear", "night": 2}), ("go_on", {"way": "eye", "night": 2, "book": KEY}), ("restart", {"way": "ear", "night": 2}), ("read_far", {"first": TWOS_FIRST, "last": TWOS_LAST}),
            ("read_far", {"first": ONES_LAST, "last": TWOS_FIRST}), ("night_cards", {"night": 2}), ("night_cards", {"night": 2, "book": KEY}),
        ):  # fmt: skip
            assert (await page.press(t, **what))["t"] == "sorry", (t, what)
        for t, what in (("view", {"first": TWOS_FIRST, "last": TWOS_FIRST + 2}), ("view", {"first": ONES_LAST, "last": TWOS_FIRST}), ("at", {"line": TWOS_FIRST})):
            await page.send(t=t, **what)
        await page.press("go_on", way="ear")
        for line in (TWOS_FIRST, TWOS_LAST):
            await page.send(t="at", line=line)
        await page.press("here")
        assert page.you["furthest"] == ONES_LAST - 1 and told_of_it(page, its_own) == [] and [row["number"] for row in page.state["nights"]] == [1]


async def test_at_the_end_of_the_first_part_it_waits_and_does_not_begin_by_itself(tmp_path, books, its_own):
    async with running(tmp_path, books) as server:
        page = await server.alone()
        await page.hello()
        await page.press("begin", code="kn", way="ear", book=KEY)
        for line in range(ONES_FIRST, ONES_LAST + 1):
            await page.send(t="at", line=line)
        for line in (TWOS_FIRST, TWOS_FIRST + 1):
            await page.send(t="at", line=line)
        await page.press("ended")
        assert (page.you["line"], page.you["furthest"], page.you["place"]) == (ONES_LAST, ONES_LAST, "ended"), "10053 does not come after 10052 by itself"
        row = page.state["nights"][1]
        assert (row["number"], row["stage"], row["first"], row["called"]) == (2, "not_begun", TWOS_FIRST, "ದೊಡ್ಡ ಸಭಾಂಗಣ")
        assert set(told_of_it(page, its_own)) == {"ದೊಡ್ಡ ಸಭಾಂಗಣ"}, "that it is here and what it is called, and no more"
        assert (await page.press("go_on", way="ear", night=2, book=KEY))["t"] == "ok" and page.you["line"] == TWOS_FIRST and page.you["furthest"] == ONES_LAST


async def test_its_address_says_its_own_lines_and_the_first_parts_says_what_it_always_said(tmp_path, made):
    whole, alone = beside_the_first(*made), None
    async with running(tmp_path / "two", whole) as server:
        two, one = [json.loads(await (await server.http.get(f"{server.address}/book/{KEY}/night/{night}/en.json")).read()) for night in (2, 1)]
    assert (two["first"], two["last"], two["called"], two["book"]) == (TWOS_FIRST, TWOS_LAST, "The great hall", KEY) and list(two["lines"]) == [str(line) for line in range(10053, 10101)]
    assert list(two["pictures"]["by_ear"])[0] == "10053" and all("/picture/night-02/" in address for address in two["pictures"]["by_ear"].values())
    stones = made[1]
    lost = stones.folder / "night-02.who.txt"
    lost.rename(lost.with_suffix(".away"))
    try:
        alone = beside_the_first(*made)
        assert [night.number for night in alone.books[1].nights] == [1]
        async with running(tmp_path / "one", alone) as server:
            assert json.loads(await (await server.http.get(f"{server.address}/book/{KEY}/night/1/en.json")).read()) == one, "one file of the second part is missing, and all is as with the first alone"
            assert (await server.http.get(f"{server.address}/book/{KEY}/night/2/en.json")).status == 404
    finally:
        lost.with_suffix(".away").rename(lost)


ITS_FILES = [
    "night-02.bn.tsv", "night-02.en.tsv", "night-02.kn.tsv", "night-02.who.txt", "night-02.people.txt", "night-02.called.json", "night-02.part-1.cards.json", "night-02.part-1.pictures.json",
    "night-02.en.part-1.times.json", "night-02.kn.part-1.times.json", "pictures/night-02/07.webp",
]  # fmt: skip


@pytest.mark.parametrize("lost", ITS_FILES)
def test_without_one_of_its_files_it_is_not_here_and_the_first_part_is_as_it_was(made, tmp_path, lost):
    path = made[1].folder / lost
    shutil.move(path, tmp_path / "away")
    try:
        second = beside_the_first(*made).books[1]
        assert [night.number for night in second.nights] == [1] and list(second.lines("en")) == list(range(ONES_FIRST, ONES_LAST + 1))
        assert max(second.up_to(ONES_LAST, "kn")) == ONES_LAST and second.card(CARDS[0].number) is None and second.line("en", TWOS_FIRST) is None
        assert "same stranger" not in second.who_up_to(TWOS_FIRST)
    finally:
        shutil.move(tmp_path / "away", path)


@pytest.mark.parametrize("lost", ["kn/part-1.m4a", "en/part-1.m4a"])
def test_nor_without_its_sound_in_one_of_the_two_languages(made, tmp_path, lost):
    path = made[1].sounds.with_name("night-02") / lost
    shutil.move(path, tmp_path / "away")
    try:
        assert [night.number for night in beside_the_first(*made).books[1].nights] == [1]
    finally:
        shutil.move(tmp_path / "away", path)


# What it moves, and what not


def finished_the_first_part(tmp_path, books):
    """Somebody in the middle of the first book who has finished the first part of this one."""
    made = MadeReader(tmp_path / "club.db", books, way="ear")
    made.moves.at(made.id, 8)
    made.moves.go_on(made.id, "eye", None, None, KEY)
    made.moves.view(made.id, ONES_FIRST, ONES_LAST)
    made.moves.leave(made.id)
    return made


def places(made):
    row = made.store.person(made.id)
    return (row.line, row.furthest, row.in_book), [(one.book, one.line, one.furthest) for one in made.store.all("SELECT * FROM places WHERE person = ?", made.id)]


def test_who_finished_the_first_part_before_it_was_here_finds_begin_and_nothing_of_hers_has_changed(tmp_path, made):
    first, stones = made
    lost = stones.folder / "night-02.called.json"
    lost.rename(lost.with_suffix(".away"))
    try:
        her = finished_the_first_part(tmp_path, beside_the_first(*made))
        before = places(her)
        assert her.moves.has_finished(her.moves.her(her.id))
        with pytest.raises(Refused):
            her.moves.go_on(her.id, "ear", None, 2, KEY)
    finally:
        lost.with_suffix(".away").rename(lost)
    moves = AloneMoves(her.store, beside_the_first(*made), her.clock)
    assert places(her) == before == ((8, 8, 1), [(NUMBER, ONES_FIRST, ONES_LAST)])
    moves.go_on(her.id, "ear", None, 2, KEY)
    assert places(her) == ((8, 8, 1), [(NUMBER, TWOS_FIRST, ONES_LAST)])


def test_beginning_reading_and_finishing_it_moves_no_place_in_the_first_book(tmp_path, books):
    her = finished_the_first_part(tmp_path, books)
    her.moves.go_on(her.id, "ear", None, 2, KEY)
    for line in range(TWOS_FIRST, TWOS_LAST + 1):
        her.moves.at(her.id, line)
    her.moves.ended(her.id)
    assert places(her) == ((8, 8, 1), [(NUMBER, TWOS_LAST, TWOS_LAST)]) and her.moves.has_finished(her.moves.her(her.id))
    her.moves.go_on(her.id, "ear", None, None, FIRST)
    assert her.store.person(her.id).line == 8


def test_no_line_after_its_last_can_be_reached(tmp_path, books):
    her = finished_the_first_part(tmp_path, books)
    her.moves.go_on(her.id, "ear", None, 2, KEY)
    her.moves.at(her.id, TWOS_LAST)
    for line in (TWOS_LAST + 1, 20001):
        with pytest.raises(Refused):
            her.moves.at(her.id, line)
    assert Night(book=STONES).book_at(TWOS_LAST + 1).line("en", TWOS_LAST + 1) is None


# What the models are given


def test_a_model_is_given_the_lines_up_to_hers_and_who_is_who_of_as_much(books):
    second = books.book_at(ONES_LAST)
    assert max(books.up_to(ONES_LAST, "en")) == ONES_LAST and "same stranger from its first line" not in books.who_up_to(ONES_LAST) and "same stranger from its first line" in books.who_up_to(TWOS_FIRST)
    assert "he seemed to hear" in books.who_up_to(TWOS_FIRST) and "he seemed to hear" not in books.who_up_to(ONES_LAST), "that he hears more than he sees is told from there on"
    assert list(books.up_to(TWOS_FIRST + 3, "kn"))[-1] == TWOS_FIRST + 3 and [name.spelled["en"] for name in second.people_up_to(TWOS_LAST)] == ["Karim Khan"]
    assert "Shusta" in books.key_terms("en", TWOS_FIRST)
