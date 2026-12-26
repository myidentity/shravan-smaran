"""The two lists of what nobody may learn from this app too early: what is never told, and what is told from one line of the book on. Each is held against the whole text of both
nights, against the ways in which people say these things, and against what the app itself says."""

import json

import pytest

from book.about import about_at
from book.reading import WORDS, Night
from tests.both_nights import the_book_of
from tests.never_told import NEVER_TOLD, NOT_BEFORE, told_too_early

POOR, DIES, LATER_NAMES, THE_WRITER = NEVER_TOLD
WEDDING = "his sister's wedding"


@pytest.fixture(scope="module")
def book(tmp_path_factory):
    return the_book_of(2, tmp_path_factory.mktemp("both"))


def test_the_two_lists():
    assert len(NEVER_TOLD) == 4 and {line: list(what) for line, what in NOT_BEFORE.items()} == {355: [WEDDING]}


def test_no_line_of_either_night_is_taken_for_something_that_comes_later(book):
    lines = book.lines("en")
    assert list(lines) == list(range(1, 464))
    assert {n: told_too_early(line, n) for n, line in lines.items() if told_too_early(line, n)} == {}


def test_the_wedding_is_told_by_these_lines_of_night_two_and_by_none_before(book):
    assert [n for n, line in book.lines("en").items() if told_too_early(line)] == [355, 359, 456]
    assert all(told_too_early(line) == [WEDDING] for n, line in book.lines("en").items() if n in (355, 359, 456))


@pytest.mark.parametrize(
    "text",
    [
        "Then what happened to your elder sister Akka's wedding?",  # line 355
        "a sister's wedding", "In Night Two his elder sister gets married.", "They all go to Ratnagiri for the marriage of Shyam's sister.", "At last a husband is found for Akka.", "Akka was the bride.",
    ],
)  # fmt: skip
def test_his_sisters_wedding_is_told_from_line_355_on_and_to_nobody_before(text):
    assert told_too_early(text) == told_too_early(text, 354) == [WEDDING] and told_too_early(text, 355) == told_too_early(text, 463) == []


@pytest.mark.parametrize(
    ("what", "text"),
    [
        (POOR, "In the end they fall into poverty."), (POOR, "The family loses all its land and has nothing left."), (POOR, "Shyam's father owes money to many people."), (POOR, "Later on they are poor."),
        (DIES, "Shyam's mother passes on when he is away."), (DIES, "He tells it after the death of his mother."), (DIES, "She breathes her last while he is on his way."), (DIES, "Her death is told at the end."), (DIES, "His mother does not live to see it."),
        (LATER_NAMES, "One night is about how Shyam learns to swim."), (LATER_NAMES, "The last night tells of her ashes."), (LATER_NAMES, "It ends with what his mother wished for last: her last wish."),
        (THE_WRITER, "He ended his life himself."), (THE_WRITER, "Sane Guruji died by his own hand."), (THE_WRITER, "He took too many sleeping pills."),
    ],
)  # fmt: skip
def test_each_of_the_four_is_caught_when_it_is_said_otherwise_and_at_whatever_line(what, text):
    assert what in told_too_early(text) and what in told_too_early(text, 463)


@pytest.mark.parametrize(
    "text",
    [
        "When there are many people around, if a child starts crying, mothers feel as if they could die of shame.",  # 437
        "The poor have no one in the world, the fallen have no one.",  # 443
        "But poverty had driven them to commit this terrible deed.",  # 179: the robbers
        "She will give the courage to fight death.",  # 237: Savitri
        "There is no other giver so kind to the poor.", "Shyam's mother was married as a child.", "The robbers were poor.", "She was ill with malaria.", "The aunt was ill and had no milk.",
        "She feels like vanishing into the earth along with the child.", "Its writer died in 1950.",
    ],
)  # fmt: skip
def test_what_the_book_has_told_is_not_caught(text):
    assert told_too_early(text) == []


# What the app itself says, to whoever has come to nothing yet


@pytest.mark.parametrize("nights", [1, 2])
def test_nothing_of_either_list_stands_on_the_sheet(tmp_path, nights):
    book = the_book_of(nights, tmp_path)
    for line in (252, 354, 463)[: nights + 1]:
        assert told_too_early(about_at(book, line).text(("en", "kn"))) == []


def test_nor_in_the_apps_own_words():
    assert told_too_early(json.dumps(json.loads((WORDS / "en.json").read_text(encoding="utf-8")), ensure_ascii=False)) == []


def test_nor_in_what_night_two_is_called_which_whoever_has_finished_night_one_is_shown(book):
    assert told_too_early(book.numbered(2).called["en"]) == [] and book.numbered(2).called["en"] == "The lighthouse"


def test_the_cards_of_each_night_tell_nothing_that_the_night_has_not_told(book):
    for night in book.nights:
        for card in night.cards():
            texts = [card.question["en"], card.title["en"], *(point["en"] for point in card.points), book.lines("en")[card.line]]
            assert told_too_early("\n".join(texts), night.last) == [], card.number
    assert len(Night().cards()) == 3
