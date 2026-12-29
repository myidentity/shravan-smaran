"""The cards of whoever reads Hindi: the same three of the night, and what they asked themselves, all of it in Hindi and nothing in another language. Of what lacks its Hindi nothing is shown to them, and it
stays as it was for everybody else."""

import json
import re

import pytest

from book.cards import SIDES, cards_file
from server.moves import Refused
from tests.made_cards import CARDS
from tests.made_hindi import opened, with_hindi
from tests.made_night import LAST, LINES, night_in
from tests.server_cards import NIGHT, MadeCards
from tests.test_cards_own import own, the_next_day
from worker.smaran.own import read_aloud

WHERE, UNDER = "चाबी कहाँ है?", "चटाई के नीचे।"
OTHER_LETTERS = re.compile("[A-Za-z\u0c80-\u0cff]")


@pytest.fixture
def files(tmp_path):
    book = night_in(tmp_path / "book")
    return book, with_hindi(tmp_path, book)


@pytest.fixture
def made(tmp_path, files):
    made = MadeCards(tmp_path, opened(*files))
    made.her = made.somebody("hi")
    return made


def test_the_nights_three_come_in_hindi_with_the_books_line_and_both_sounds(made):
    made.finish()
    cards = made.shown()["cards"]
    assert [made.row(card["number"]).card for card in cards] == NIGHT
    for card, its in zip(cards, [CARDS[0], *CARDS[2:4]], strict=True):
        assert (card["question"], card["title"], card["quote"]) == (its["question"]["hi"], its["title"]["hi"], LINES["hi"][its["line"]])
        assert card["points"] == [point["hi"] for point in its["points"]]
        assert set(card["sounds"]) == set(SIDES) and all(address.startswith("/card-sound/hi/") for address in card["sounds"].values())
    assert [card["title"] for card in made.cards.kept(made.her, 1)["cards"]] == [card["title"] for card in cards]


def test_what_was_asked_in_hindi_comes_back_in_hindi_with_the_sentence_of_the_hindi_book_and_is_said_so(made):
    made.ask(WHERE, answer=UNDER, line=5)
    made.finish()
    the_next_day(made)
    (card,) = own(made)
    assert (card["question"], card["answer"], card["quote"]) == (WHERE, UNDER, LINES["hi"][5])
    assert not OTHER_LETTERS.search(card["question"] + card["answer"] + card["quote"])
    word = card["sounds"]["front"].split("/")[2]
    assert read_aloud(made.store.db, made.night, word, "front") == (made.her, WHERE, "hi")
    assert read_aloud(made.store.db, made.night, word, "back") == (made.her, f"{UNDER} {LINES['hi'][5]}", "hi")


def test_the_same_words_with_another_stop_are_one_card(made):
    for question in ("चाबी कहाँ है?", "चाबी  कहाँ है", "चाबी कहाँ है।"):
        made.ask(question, answer=UNDER, line=5)
    made.finish()
    the_next_day(made)
    assert len(own(made)) == 1


def test_a_question_about_the_shelf_makes_no_card_in_hindi_either(made):
    made.ask("शेल्फ़ पर और कौन-सी किताबें हैं?", answer="गोदान भी है।", line=None)
    made.finish()
    the_next_day(made)
    assert own(made) == []


def test_who_changes_the_language_sees_what_they_asked_in_the_one_they_read_now(made):
    made.ask(WHERE, answer=UNDER, line=5)
    made.finish()
    made.store.set_language(made.her, "en")
    the_next_day(made)
    assert own(made) == [] and made.shown()["cards"] == []
    made.store.set_language(made.her, "hi")
    assert [card["question"] for card in own(made)] == [WHERE]


def test_a_card_that_lacks_a_text_in_hindi_is_shown_to_nobody_who_reads_it_and_to_all_others(tmp_path, files):
    """As it stands while the cards are put into it: the file is there, and one title did not come right."""
    book, words = files
    path = cards_file(book.part, book.folder)
    whole = json.loads(path.read_text(encoding="utf-8"))
    del whole["cards"][0]["title"]["hi"]
    path.write_text(json.dumps(whole, ensure_ascii=False), encoding="utf-8")
    night = opened(book, words)
    assert "hi" not in night.ready() and [card.number for card in night.cards()] == NIGHT
    made = MadeCards(tmp_path, night)
    hers = made.finish(made.somebody("hi"))  # who chose Hindi while it was whole
    assert [made.row(card["number"]).card for card in made.shown(hers)["cards"]] == NIGHT[1:]
    made.finish()
    assert [made.row(card["number"]).card for card in made.shown()["cards"]] == NIGHT


def test_nobody_is_told_what_they_kept_of_a_night_whose_cards_lack_it(tmp_path, files):
    book, words = files
    path = cards_file(book.part, book.folder)
    path.write_text(json.dumps(json.loads(path.read_text(encoding="utf-8"), object_hook=lambda one: {key: said for key, said in one.items() if key != "hi"})), encoding="utf-8")
    made = MadeCards(tmp_path, opened(book, words))
    hers = made.somebody("hi")
    made.store.set_numbers(hers, LAST, LAST)
    with pytest.raises(Refused):
        made.cards.kept(hers, 1)
