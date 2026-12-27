"""The lists of the third book (`never_told.py`) and its sheet: held against the whole text of its first milestone (of its second: `test_never_told_koti_two.py`), against the ways in which people say such a thing otherwise, and against what the app says of the book:
its sheet, its cards, the shelf, who is who, and the words that go along with a Kannada answer. It is a legend, and a model knows how it goes on."""

import json
import re

import pytest

from book.about import about_at
from book.books import BOOKS
from book.reading import WORDS, Night
from book.shelf import load_shelf
from tests.made_third import three_books_in, together
from tests.never_told import ITS_OWN, NEVER_TOLD_OF_KOTI, NOT_BEFORE_IN_KOTI, told_of_another, told_too_early
from worker.of_a_book import OF

KEY, FIRST_LINE, LAST_LINE = "koti_chennaya", 20001, 20088
MINISTER, BALL_BACK, HUNTED, CHIEF, WAR, FIRE = NEVER_TOLD_OF_KOTI
OF_ONE = {line: what for line, what in NOT_BEFORE_IN_KOTI.items() if line <= LAST_LINE}  # the rest is told by the second milestone
WITH_CHILD, WIDOW, WELL, JEWELS, DAUGHTER, PAINS, INSULT, TWINS = [what for one in OF_ONE.values() for what in one]
MOTHER, BROUGHT_UP, A_BALL = (next(iter(NOT_BEFORE_IN_KOTI[line])) for line in (20089, 20092, 20096))


@pytest.fixture(scope="module")
def third():
    return Night(book=BOOKS[KEY])


@pytest.fixture(scope="module")
def books(tmp_path_factory):
    return together(*three_books_in(tmp_path_factory.mktemp("three")))


def test_no_line_of_the_part_is_taken_for_something_that_comes_later(third):
    lines = third.in_the_making(1).lines("en")
    assert list(lines) == list(range(FIRST_LINE, LAST_LINE + 1))
    assert {n: told_too_early(line, n) for n, line in lines.items() if told_too_early(line, n)} == {} and told_too_early(" ".join(lines.values()), LAST_LINE) == []


def test_what_is_told_from_one_line_on_is_told_by_that_very_line_and_by_none_before(third):
    lines = third.in_the_making(1).lines("en")
    assert list(OF_ONE) == [20027, 20028, 20049, 20067, 20068, 20074, 20077, 20085]
    for number, what in OF_ONE.items():
        assert [n for n, line in lines.items() if set(what) & set(told_too_early(line, 20000))][0] == number, what
        assert told_too_early(lines[number], number - 1) == list(what) and told_too_early(lines[number], number) == []


SAID_OTHERWISE = [
    (MOTHER, "Deyi dies soon after the birth."), (MOTHER, "Their mother did not live long."), (MOTHER, "The boys were orphans."), (MOTHER, "The boys grow up without their mother."),
    (BROUGHT_UP, "Sayina Baidya brought them up."), (A_BALL, "They quarrel over a ball."), (BROUGHT_UP, "The brothers grew up to be strong."), (BROUGHT_UP, "He was their foster father."),
    (MINISTER, "The brothers kill the minister."), (MINISTER, "Mallaya is murdered in the field."), (MINISTER, "Chennaya struck him down."), (MINISTER, "They take revenge for their mother."),
    (HUNTED, "The brothers leave Padumale."), (HUNTED, "They were locked up in Panja."), (HUNTED, "Koti and Chennaya escaped at night."), (HUNTED, "Chandugidi put them in prison."),
    (CHIEF, "The Ballala turns against them."), (CHIEF, "The chief becomes their enemy."), (CHIEF, "He broke his promise."), (CHIEF, "Perumalu wants them dead."),
    (WAR, "They die in battle."), (WAR, "Koti was hit by an arrow."), (WAR, "It ends in a war."), (WAR, "They were great warriors."), (WAR, "The brothers died together."), (WAR, "They fell in the fight at Enmuru."),
    (FIRE, "The chief's house burns down."), (FIRE, "Somebody set the house on fire."), (FIRE, "It burned to ashes."),
]  # fmt: skip


@pytest.mark.parametrize(("what", "text"), SAID_OTHERWISE)
def test_each_of_these_is_caught_when_it_is_said_otherwise_and_at_whatever_line_of_the_part(what, text):
    """Six of them are told by no line that is here. The first three the second milestone tells: whoever stands at the last line of the first has not come so far."""
    assert what in told_too_early(text, 20000) and what in told_too_early(text, LAST_LINE)
    assert (what in told_too_early(text, 20152)) == (what in NEVER_TOLD_OF_KOTI)


@pytest.mark.parametrize(
    ("what", "line", "text"),
    [
        (WITH_CHILD, 20027, "Deyi is pregnant."), (WIDOW, 20028, "She is a widow."), (WELL, 20049, "Deyi heals him."), (WELL, 20049, "The Ballala is well again."), (WELL, 20049, "He recovered."), (JEWELS, 20067, "He gives her a nose ring."),
        (DAUGHTER, 20068, "Kinnidaru lives at Panja."), (PAINS, 20074, "Her labour begins at the field."), (INSULT, 20077, "The minister insults her."), (TWINS, 20085, "She gives birth to two boys."), (TWINS, 20085, "Koti is one of Deyi's sons."),
    ],
)  # fmt: skip
def test_what_comes_in_the_part_is_told_from_its_line_on_and_to_nobody_before(what, line, text):
    assert what in told_too_early(text, 20000) and what in told_too_early(text, line - 1) and what not in told_too_early(text, line)


@pytest.mark.parametrize(
    "text",
    [
        "Deyi's husband Kanthanna died three months ago.", "The wild boar ran away.", "A thorn pierced his foot.", "Deyi went to the Seven Hills.", "The chief sent his palanquin.", "The minister was envious of her.", "One was named Koti, and the other Chennaya.",
        "She left the hall.", "The Ballala promised a gift to her children.", "They are honoured there to this day.",
    ],
)  # fmt: skip
def test_what_the_part_has_told_is_not_caught(text):
    assert told_too_early(text, LAST_LINE) == []


@pytest.mark.parametrize(("line", "text"), [(10052, "Deyi heals the chief."), (354, "The Ballala sent a palanquin."), (463, "It is set at Padumale.")])
def test_what_is_this_books_own_is_caught_in_the_others_and_not_in_itself(line, text):
    assert set(told_of_another(text, line)) & set(ITS_OWN[KEY]) and told_of_another(text, LAST_LINE) == []


# Its sheet, and what the app says of it


@pytest.mark.parametrize("line", [20000, 20001, 20050, LAST_LINE])
def test_at_every_line_of_it_it_is_its_own_sheet_and_tells_nothing_early(books, line):
    for languages in ((), ("kn",)):
        sheet = about_at(books, line).for_questions("Who is she?").text(languages)
        assert "It was written in Kannada." in sheet and "Panje Mangesh Rao, born on 22 February 1874 at Bantwal" in sheet and "printed in 1924" in sheet and "some words were put right" in sheet
        assert "This app has Milestone One of the book; Milestone Two is not here yet." in sheet and "{" not in sheet and "\n\n" not in sheet
        assert told_too_early(sheet, 20000) == [] == told_of_another(sheet, line) and not re.search(r"Shyam|Sane|Tagore|Marathi|Bengali|twin", sheet)
    assert "In Kannada the book is called “ಕೋಟಿ ಚೆನ್ನಯ”, its writer “ಪಂಜೆ ಮಂಗೇಶರಾವ್”, and Svaram “ಸ್ವರಂ”." in about_at(books, line).text(("kn",))


@pytest.mark.parametrize(
    ("question", "is_it"),
    [
        ("Who wrote Koti Chennaya?", True), ("Who is Panje Mangesh Rao?", True), ("Is Milestone Two here?", True), ("What is a garadi?", True), ("ಪಂಜೆ ಮಂಗೇಶರಾವ್ ಯಾರು?", True), ("ಈ ಪುಸ್ತಕದ ಹೆಸರೇನು?", True),
        ("Who is Deyi?", False), ("Where is Panja?", False), ("Who are Koti and Chennaya?", False), ("ದೇಯಿ ಯಾರು?", False), ("ಕೋಟಿ ಚೆನ್ನಯರು ಯಾರು?", False), ("What happened on the second night?", False),
    ],
)  # fmt: skip
def test_what_asks_for_the_book_goes_to_the_sheet_and_what_asks_for_the_story_does_not(books, question, is_it):
    assert about_at(books, 20050).is_asked_of(question) == is_it


@pytest.mark.parametrize("language", ["en", "kn"])
def test_no_line_of_the_part_is_taken_for_a_word_about_the_book_or_the_shelf(books, language):
    about = about_at(books, LAST_LINE)
    assert [n for n, text in books.books[2].lines(language).items() if about.is_spoken_of(text, language) or about.is_of_the_shelf(text)] == []


def test_the_shelf_says_from_everywhere_that_three_can_be_read(books):
    for line in (354, 10003, 20050):
        assert "“Shyam’s Mother”, “The Hungry Stones” and “Koti Chennaya” can be heard and read here." in about_at(books, line).for_questions("Which books do you have?").text()


def test_its_three_cards_tell_nothing_that_the_part_has_not_told_and_nothing_of_another_book(books):
    third = books.books[2]
    cards = third.nights[0].cards()
    assert [(card.number, card.line) for card in cards] == [(20002, 20018), (20005, 20023), (20003, 20066)]
    for card in cards:
        written = "\n".join([card.question["en"], card.title["en"], *(point["en"] for point in card.points)])
        assert told_too_early(f"{written}\n{third.lines('en')[card.line]}", LAST_LINE) == [] == told_of_another(written, LAST_LINE), card.number
        assert not re.search(r"\b(?:I|me|my|you|your|Billava|insult\w*)\b", written), "nobody of the book is the reader's or Svaram's own, and no card is made of the insult"


def test_nor_do_the_shelf_its_parts_name_who_is_who_and_what_the_models_are_told_of_it(third):
    row, own = next(book for book in load_shelf().books if book.id == KEY), OF[KEY]
    for text in (row.says["en"], row.moods, third.nights[0].called["en"], third.nights[0].who):
        assert told_too_early(text, 20000) == [], "somebody who has just begun is told it too"
    given = json.loads((WORDS / "kn.json").read_text(encoding="utf-8"))["svaram"]["from_english"]["of_other_books"]["3"]
    for text in (own.people, own.once_more, own.on_cards, json.dumps(given["examples"])):
        assert told_too_early(text, LAST_LINE) == [], text[:80]
