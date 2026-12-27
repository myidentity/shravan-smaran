"""The cards of two books: each part's three on the day it is finished, whichever book is open; five a day that come back over both; and a card says its book. The numbers in the files are written out:
the first book has 1, 3 and 4 and 11 to 13, the second 10001 to 10003."""

import pytest

from book.reading import Night
from server.moves import Refused
from server.places import Places
from tests.made_night import LAST, LINES
from tests.made_second import SECOND_CALLED, SECOND_LINES
from tests.server_cards import NIGHT, OF_TWO, MadeCards
from tests.server_web import running

FIRST, SECOND = "shyamchi_aai", "hungry_stones"
OF_THE_SECOND = [10001, 10002, 10003]


class TwoBooks(MadeCards):
    def reads_second(self, line, person=None):
        """They come to this line of the second book, which is the one they have open."""
        person = person or self.her
        places = Places(self.store, self.night)
        places.open(person, self.night.books[1])
        before = places.her(person)
        places.write(person, line, line)
        self.cards.reached(before, person)


@pytest.fixture
def made(tmp_path, two_books):
    return TwoBooks(tmp_path, two_books)


def files_numbers(made, person=None):
    return [made.row(card["number"]).card for card in made.shown(person)["cards"]]


def test_the_second_books_three_come_on_the_day_it_is_finished_and_not_a_line_earlier(made):
    made.reads_second(10005)
    assert made.rows() == [] and made.shown()["finished"] is False
    made.reads_second(10006)
    assert files_numbers(made) == OF_THE_SECOND
    assert {(card["book"], card["night"], card["given"]) for card in made.shown()["cards"]} == {(SECOND, 1, True)}


def test_the_end_of_one_book_gives_no_card_of_the_other(made):
    made.finish()
    assert files_numbers(made) == NIGHT and {(card["book"], card["night"]) for card in made.shown()["cards"]} == {(FIRST, 1)}
    made.days_pass(1)
    made.reads_second(10006)
    assert [row.card for row in made.rows()] == [*NIGHT, *OF_THE_SECOND] and OF_TWO[0] not in [row.card for row in made.rows()]


def test_whoever_finishes_the_first_book_in_a_club_gets_its_cards_also_with_the_second_open_at_home(tmp_path, two_books):
    made = TwoBooks(tmp_path, two_books, alone=False)
    made.reads_second(10003)
    assert made.store.person(made.her).book == 2
    made.comes_to(LAST)
    assert [row.card for row in made.rows()] == NIGHT


def test_a_card_has_the_words_and_the_line_of_its_own_book(made):
    made.reads_second(10006)
    made.finish()
    cards = {made.row(card["number"]).card: card for card in made.shown()["cards"]}
    assert cards[10002]["quote"] == SECOND_LINES["en"][10003] and cards[1]["quote"] == LINES["en"][5]
    assert cards[10002]["sounds"]["front"] == "/card-sound/en/10002/front.m4a" and cards[1]["sounds"]["front"] == "/card-sound/en/1/front.m4a"


def test_five_a_day_come_back_over_both_books(made):
    made.finish()
    made.finish_two()
    made.reads_second(10006)
    assert len(made.numbers()) == 9, "on their day the three of each part stand outside of the five"
    made.days_pass(1)
    assert len(made.numbers()) == 5
    for number in made.numbers()[:2]:
        made.cards.remembered(made.her, number)
    assert len(made.numbers()) == 3


def test_a_press_on_a_card_of_one_book_moves_no_day_of_the_other(made):
    made.finish()
    made.reads_second(10006)
    others = [(row.card, row.due, row.rung, row.pressed) for row in made.rows() if row.card in NIGHT]
    for card in [card for card in made.shown()["cards"] if card["book"] == SECOND]:
        made.cards.remembered(made.her, card["number"])
    assert [(row.card, row.due, row.rung, row.pressed) for row in made.rows() if row.card in NIGHT] == others


def test_what_she_kept_is_asked_for_by_the_book_and_only_of_a_night_that_she_has_finished(made):
    made.reads_second(10006)
    kept = made.cards.kept(made.her, 1, SECOND)
    assert (kept["book"], kept["night"], kept["called"]) == (SECOND, 1, SECOND_CALLED["en"])
    assert [(card["number"], card["quote"]) for card in kept["cards"]] == [(10001, SECOND_LINES["en"][10001]), (10002, SECOND_LINES["en"][10003]), (10003, SECOND_LINES["en"][10006])]
    for asked in ((1, None), (1, FIRST), (2, SECOND), (1, "godaan"), (1, 2), (True, SECOND)):
        with pytest.raises(Refused):
            made.cards.kept(made.her, *asked)
    made.finish()
    assert made.cards.kept(made.her, 1, None) == made.cards.kept(made.her, 1, FIRST) and made.cards.kept(made.her, 1)["book"] == FIRST
    assert [card["number"] for card in made.cards.kept(made.her, 1)["cards"]] == NIGHT


def test_what_she_asked_in_the_second_book_comes_back_as_a_card_of_that_book_with_its_line(made):
    made.reads_second(10006)
    made.finish()
    made.ask("Who was there?", answer="Nobody.", line=10006, at=10006)
    made.ask("Where was it?", answer="Under the mat.", line=5, at=LAST)
    made.ask("What is a stair?", answer="Steps.", line=None, at=10006)
    for number in made.numbers():
        made.cards.remembered(made.her, number)
    made.days_pass(1)
    made.cards.look(made.her)
    told = [(card["from"], card["question"], card["book"], card["quote"]) for card in made.shown()["cards"]]
    assert told == [("own", "Who was there?", SECOND, SECOND_LINES["en"][10006]), ("own", "Where was it?", FIRST, LINES["en"][5]), ("own", "What is a stair?", SECOND, None)]


def test_the_same_words_asked_in_each_book_are_two_cards(made):
    made.reads_second(10006)
    made.finish()
    made.ask("Who was there?", answer="Nobody.", line=10006, at=10006)
    made.ask("Who was there?", answer="Shyam.", line=4, at=LAST)
    made.days_pass(1)
    made.cards.look(made.her)
    assert len([row for row in made.rows() if row.question]) == 2


def test_where_the_second_book_is_gone_its_cards_are_not_shown_and_the_first_ones_are_given_as_ever(made, two_books):
    made.reads_second(10006)
    made.night = Night(folder=two_books.folder, sounds=two_books.sounds, part=two_books.part)
    made.again()
    assert made.numbers() == []
    made.finish()
    made.finish_two()
    assert files_numbers(made) == [*NIGHT, *OF_TWO] and [row.card for row in made.rows()] == [*OF_THE_SECOND, *NIGHT, *OF_TWO]


def test_an_evening_after_another_book_is_finished_is_still_an_evening(made):
    """She has come to the end of the second book, and of the first she has heard no more than the evening read: no page may say that she reached its milestone."""
    made.reads_second(10006)
    assert made.shown()["evening"] is False
    made.cards.evening_is_over(made.her)
    assert files_numbers(made) == [*OF_THE_SECOND, *NIGHT] and made.shown()["evening"] is True
    made.finish()
    assert made.shown()["evening"] is False, "now she has come to it herself"


def test_who_has_finished_the_second_book_alone_has_what_she_asked_from_the_day_after(made):
    made.ask("Who was there?", answer="Nobody.", line=10006, at=10006)
    made.reads_second(10006)
    assert [card["from"] for card in made.shown()["cards"]] == ["night"] * 3 and made.shown()["evening"] is False
    made.days_pass(1)
    made.cards.look(made.her)
    assert "own" in [card["from"] for card in made.shown()["cards"]]


async def test_over_the_line_her_page_asks_by_the_book(tmp_path, two_books):
    async with running(tmp_path, two_books) as server:
        page = await server.reader("eye")
        await page.press("go_on", way="eye", book=SECOND)
        assert (await page.press("night_cards", night=1, book=SECOND))["t"] == "sorry"
        await page.view(10001, 10006)
        await page.until(lambda state: state["you"]["finished"])
        kept = await page.press("night_cards", night=1, book=SECOND)
        assert (kept["t"], kept["book"], kept["called"]) == ("night_cards", SECOND, SECOND_CALLED["en"])
        assert (await page.press("night_cards", night=1))["t"] == "sorry", "without a book it is the first one, and that she has not finished"
