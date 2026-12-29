"""What the third book's second milestone tells, each from its line on and to nobody before; and what stays closed at its last line too: the minister's end, the hunt, the chief's anger, the war and the
fire. Held against its whole text, against the ways in which people say such a thing otherwise, and against what the app says of it: its name, its sheet, who is who, its cards."""

import json

import pytest

from book.about import about_at
from book.books import BOOKS
from book.cards import load_cards
from book.night import lines_in, lines_of_the_book
from book.reading import Night
from tests.never_told import NEVER_TOLD_OF_KOTI, NOT_BEFORE_IN_KOTI, told_of_another, told_too_early

BOOK = BOOKS["koti_chennaya"]
ENGLISH, TWO = lines_of_the_book("en", book=BOOK), lines_in("en", night=2, book=BOOK)
LAST_OF_ONE, LAST = 20088, 20152
OF_TWO = {line: what for line, what in NOT_BEFORE_IN_KOTI.items() if line > LAST_OF_ONE}
(DIES, SPELL, BROUGHT_UP, A_BALL, WINS, TAKES_IT, DIVIDES, ERAJE, ASTROLOGER, COCONUT, LIES, SAME_DAY, OXEN, BEATS, THE_DAY_ENDS) = [what for one in OF_TWO.values() for what in one]
MINISTER, BALL_BACK, HUNTED, CHIEF, WAR, FIRE = NEVER_TOLD_OF_KOTI


def test_no_line_is_taken_for_something_that_comes_later():
    assert list(TWO) == list(range(20089, 20153))
    assert {n: told_too_early(line, n) for n, line in ENGLISH.items() if told_too_early(line, n)} == {} and told_too_early(" ".join(ENGLISH.values()), LAST) == []


def test_what_is_told_from_one_line_on_is_told_by_that_very_line_and_by_none_before():
    assert list(OF_TWO) == [20089, 20090, 20092, 20096, 20100, 20105, 20115, 20118, 20122, 20126, 20127, 20129, 20131, 20143, 20150]
    for number, what in OF_TWO.items():
        assert [n for n, line in ENGLISH.items() if set(what) & set(told_too_early(line, 20000))][0] == number, what
        assert told_too_early(ENGLISH[number], number - 1) == list(what) and told_too_early(ENGLISH[number], number) == []


def test_six_stay_closed_and_what_is_told_now_is_on_the_first_list_no_more():
    """The sixth is new: that they fetch their ball is told on the printing's page 12, and the vow of line 20109 lets one ask for it."""
    assert len(NEVER_TOLD_OF_KOTI) == 6 and not any("mother" in what or "quarrel" in what for what in NEVER_TOLD_OF_KOTI)


@pytest.mark.parametrize(
    ("what", "line", "text"),
    [
        (DIES, 20089, "Deyi dies soon after."), (DIES, 20089, "They are orphans."), (SPELL, 20090, "Some say that a spell killed her."), (SPELL, 20090, "It was black magic."), (BROUGHT_UP, 20092, "A distant uncle takes them in."),
        (BROUGHT_UP, 20092, "Sayina Baidya brought them up."), (A_BALL, 20096, "They play with a ball."), (WINS, 20100, "The Billava boys won."), (WINS, 20100, "The minister's sons lost the game."), (TAKES_IT, 20105, "The minister took their ball away."),
        (TAKES_IT, 20105, "The ball was snatched from them."), (DIVIDES, 20115, "The Ballala divides the fields between them."), (DIVIDES, 20115, "He gets the lower field."), (ERAJE, 20118, "The brothers move to Eraje."), (ASTROLOGER, 20122, "He asks the astrologer."),
        (ASTROLOGER, 20122, "He goes to ask for a lucky day."), (COCONUT, 20126, "Mallaya eats the coconut himself."), (COCONUT, 20126, "He broke the coconut on a stone."), (LIES, 20127, "Buddhivanta lied to them."), (SAME_DAY, 20129, "Both fields are ploughed on the same day."),
        (OXEN, 20131, "Chennaya asks everybody for oxen."), (BEATS, 20143, "The minister beats the brothers' oxen."), (BEATS, 20143, "The oxen are beaten."), (THE_DAY_ENDS, 20150, "The guests got tender coconuts."), (THE_DAY_ENDS, 20150, "In the end both fields are sown."),
    ],
)  # fmt: skip
def test_each_is_closed_before_its_line_when_it_is_said_otherwise(what, line, text):
    assert what in told_too_early(text, 20000) and what in told_too_early(text, LAST_OF_ONE) and what in told_too_early(text, line - 1) and what not in told_too_early(text, line)


@pytest.mark.parametrize(
    ("what", "text"),
    [
        (MINISTER, "The brothers kill the minister."), (MINISTER, "Chennaya stabbed him."), (MINISTER, "They take revenge on Mallaya."), (BALL_BACK, "They get their ball back in the end."), (BALL_BACK, "Chennaya fetched the ball from his house."), (HUNTED, "The brothers have to leave Padumale."), (HUNTED, "Koti and Chennaya left the country."),
        (HUNTED, "The brothers leave home."), (HUNTED, "They escaped from prison."), (CHIEF, "The Ballala turns against them."), (WAR, "Koti was hit by an arrow."), (WAR, "The brothers die in battle."), (FIRE, "Somebody sets the house on fire."),
    ],
)  # fmt: skip
def test_what_no_line_here_tells_is_closed_at_the_very_last_one(what, text):
    assert what in told_too_early(text, LAST) and what in told_too_early(text, 20000)


@pytest.mark.parametrize(
    "text",
    [
        "Koti and Chennaya left the Anilaje field and went to live at Eraje.", "After the quarrel the boys left for their homes.", "The minister struck their hands and took the ball.", "The brothers did not raise a hand.", "Nobody knows whether Deyi died of a spell.",
        "Billavas and Okkaligas played together.", "Mallaya was beside himself with rage and beat the oxen.", "The fire in the minister's heart did not go out.", "The village children played games with a bow.", "The Ballala did not abandon the children.",
        "They are honoured there to this day.", "The boys said that they would pull the ball back with big hands and bring it home.",
    ],
)  # fmt: skip
def test_what_it_has_told_is_not_caught_at_its_end(text):
    assert told_too_early(text, LAST) == []


# What the app says of it


def test_its_name_tells_nothing_to_whoever_has_only_finished_the_first_one():
    """It stands beside its moon before it is begun. As part of anything else the ball is closed until it is told."""
    called = json.loads((BOOK.folder / "night-02.called.json").read_text(encoding="utf-8"))
    assert called == {"en": "The ball game", "kn": "ಚೆಂಡಾಟ", "hi": "गेंद का खेल"} and told_too_early(called["en"], 20000) == []
    assert told_too_early("It is about the ball game.", LAST_OF_ONE) == [A_BALL] and told_too_early("The ball game ends in a quarrel.", LAST_OF_ONE) == [A_BALL]


def test_the_sheet_is_the_same_for_everybody_and_tells_nothing_of_it():
    night = Night(book=BOOK, beside=())
    sheet = about_at(night, LAST).for_questions("Who is she?").text(("en", "kn"))
    assert told_too_early(sheet, 20000) == [] == told_of_another(sheet, LAST) and "nine words" not in sheet


def test_who_is_who_tells_only_what_its_first_four_lines_tell_and_that_the_spell_is_hearsay():
    who = (BOOK.folder / "night-02.who.txt").read_text(encoding="utf-8")
    assert told_too_early(who, 20089) == [SPELL, BROUGHT_UP] and told_too_early(who, 20092) == [], "how she died, and who Sayina is to the twins"
    assert "nobody knows to this day" in who and "only what some people say, and no fact" in who


def test_its_three_cards_tell_what_it_has_told_by_its_end_and_nothing_of_the_insult_the_spell_or_a_death():
    cards = [card for card in load_cards(BOOK.folder / "night-02.part-1.cards.json") if not card.dropped]
    assert len(cards) == 3 and all(card.number > 20005 and 20089 <= card.line <= LAST for card in cards)
    for card in cards:
        written = "\n".join([card.question["en"], card.title["en"], *(point["en"] for point in card.points), ENGLISH[card.line]])
        early = told_too_early(written, LAST_OF_ONE)
        assert told_too_early(written, LAST) == [] == told_of_another(written, LAST) and DIES not in early and SPELL not in early, card.number
        assert "Billava" not in written and "insult" not in written
