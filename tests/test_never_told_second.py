"""The lists of the second book (`never_told.py`): held against the whole text of its two parts, in both languages as far as English words reach, against each way in which people say such a thing
otherwise, and against what the app says of it: its sheet, its three cards, the shelf. And what of one book is told in the other."""

import json
import re

import pytest

from book.about import about_at
from book.books import BOOKS
from book.cards import load_cards
from book.night import lines_of_the_book
from book.reading import WORDS, Night
from book.shelf import load_shelf
from tests.both_nights import the_book_of, with_the_second
from tests.never_told import ITS_OWN, LISTS, NEVER_TOLD_OF_THE_STONES, NOT_BEFORE_IN_THE_STONES, told_of_another, told_too_early
from worker.of_a_book import OF
from worker.told import INSTRUCTION

KEY, FIRST_LINE, LAST_OF_ONE, LAST_LINE = "hungry_stones", 10001, 10052, 10100
LINES = lines_of_the_book("en", book=BOOKS[KEY])  # of both parts, whether the second can be read here or not
THERE, WHO_SHE_WAS, HOLDS_HIM, CRIES, THE_CLERK_TELLS, THE_END = NEVER_TOLD_OF_THE_STONES
BATH, WARNING, SERVANTS, BAD_NAME, TAKES_HOLD, STEPS, FEET, BATHERS, LAUGHTER, UNSEEN, WATER, GATHERING, WIND, DINNER, DRIVES, DRAWN, PILLARS, THEY_RUN, HEARS, ANKLETS, THE_DEAD, ONLY_TRUTH, HE_LAUGHS = [
    what for one in NOT_BEFORE_IN_THE_STONES.values() for what in one]
IN_THE_FIRST, IN_THE_SECOND, _ = [tuple(own) for own in ITS_OWN.values()]


@pytest.fixture(scope="module")
def second():
    book = Night(book=BOOKS[KEY])
    assert list(book.nights[0].lines("en")) == list(book.nights[0].lines("kn")) == list(range(FIRST_LINE, LAST_OF_ONE + 1)) and list(LINES) == list(range(FIRST_LINE, LAST_LINE + 1))
    return book


@pytest.fixture(scope="module")
def first(tmp_path_factory):
    return the_book_of(2, tmp_path_factory.mktemp("both"))


def test_the_lists():
    assert list(LISTS) == ["shyamchi_aai", KEY, "koti_chennaya"] and len(NEVER_TOLD_OF_THE_STONES) == 6
    assert list(NOT_BEFORE_IN_THE_STONES) == [10027, 10031, 10034, 10036, 10039, 10051, 10053, 10056, 10058, 10060, 10062, 10067, 10068, 10076, 10078, 10080, 10085, 10088, 10093, 10094, 10096, 10097, 10100]


# Held against the text


def test_no_line_of_the_two_parts_is_taken_for_something_that_comes_later():
    assert {n: told_too_early(line, n) for n, line in LINES.items() if told_too_early(line, n)} == {}
    assert told_too_early(" ".join(LINES.values()), LAST_LINE) == []


def test_what_is_told_from_one_line_on_is_told_by_that_very_line_and_by_none_before():
    lines = LINES
    for number, what in NOT_BEFORE_IN_THE_STONES.items():
        assert [n for n, line in lines.items() if set(what) & set(told_too_early(line, 10000))][0] == number, what
        assert told_too_early(lines[number], number - 1) == list(what) and told_too_early(lines[number], number) == []


def test_neither_book_tells_anything_of_the_others_own(first, second):
    assert [n for n, line in first.lines("en").items() if told_of_another(line, n)] == []
    assert [n for n, line in LINES.items() if told_of_another(line, n)] == []


# Each way of saying it otherwise: three at least for each


SAID_OTHERWISE = [
    (THERE, "The palace is haunted."), (THERE, "He hears somebody weep under the floor."), (THERE, "Somebody is there whom he cannot see."), (THERE, "The women were really there."), (THERE, "They were the footsteps of a spirit."), (THERE, "He is not alone in the house."), (THERE, "Someone's steps came down the stairs."),
    (WHO_SHE_WAS, "It was a slave girl from Persia."), (WHO_SHE_WAS, "An Arab maid leads him through the rooms."), (WHO_SHE_WAS, "He falls in love with her."), (WHO_SHE_WAS, "A beautiful woman lived there long ago."), (WHO_SHE_WAS, "Her face was hidden by a veil."),
    (HOLDS_HIM, "He cannot stay away from the palace."), (HOLDS_HIM, "Each evening he is drawn back to it."), (HOLDS_HIM, "He almost loses his mind there."), (HOLDS_HIM, "In the end he goes mad."), (HOLDS_HIM, "He couldn’t leave."),
    (CRIES, "A madman walks round the palace."), (CRIES, "Meher Ali shouts at dawn."), (CRIES, "Keep away, he calls."), (CRIES, "He cries that all is false."),
    (THE_CLERK_TELLS, "Whoever stays three nights is lost."), (THE_CLERK_TELLS, "The stones thirst for the living."), (THE_CLERK_TELLS, "A curse lies on the palace."), (THE_CLERK_TELLS, "The house devours whoever sleeps in it."), (THE_CLERK_TELLS, "Nobody who slept there came back."), (THE_CLERK_TELLS, "The stones are hungry."),
    (THE_END, "The story breaks off."), (THE_END, "The traveller never hears the end."), (THE_END, "Then the other train comes, and the man gets in."), (THE_END, "The stranger made it all up."), (THE_END, "The two kinsmen quarrel about it."), (THE_END, "It is left unfinished."),
]  # fmt: skip


@pytest.mark.parametrize(("what", "text"), SAID_OTHERWISE)
def test_each_of_the_six_is_caught_when_it_is_said_otherwise_and_at_whatever_line(what, text):
    assert what in told_too_early(text, 10000) and what in told_too_early(text, LAST_LINE)


TOLD_FROM_A_LINE_ON = [
    (BATH, 10027, "There was a fountain of rose water."), (BATH, 10027, "Persian women sang there."), (BATH, 10027, "They sang ghazals before the bath."),
    (WARNING, 10031, "The old clerk tells him to go."), (WARNING, 10031, "Karim Khan was against it."), (WARNING, 10031, "Somebody at the office warned him."),
    (SERVANTS, 10034, "The servants go home at dusk."), (SERVANTS, 10034, "No servant sleeps there."), (SERVANTS, 10034, "His servants were afraid."),
    (BAD_NAME, 10036, "Even thieves keep out of it."), (BAD_NAME, 10036, "The house has a bad reputation."), (BAD_NAME, 10036, "No thief goes in."),
    (FEET, 10053, "Many feet run on the stairs."), (FEET, 10053, "A crowd comes down the steps."), (FEET, 10053, "They ran down to the river."),
    (BATHERS, 10056, "He hears women on the steps."), (BATHERS, 10056, "The bathers go past him."), (BATHERS, 10056, "Girls go down to the river."), (BATHERS, 10056, "They bathe in the Shusta."),
    (LAUGHTER, 10058, "There is laughter all round him."), (LAUGHTER, 10058, "He hears them laugh."), (LAUGHTER, 10058, "He heard voices near the water."),
    (UNSEEN, 10060, "They are invisible to him."), (UNSEEN, 10060, "He is as unseen as they are."), (UNSEEN, 10060, "An invisible crowd runs past him."),
    (WATER, 10062, "They splash each other."), (WATER, 10062, "The drops fly up like pearls."), (WATER, 10062, "They throw water about."),
    (GATHERING, 10067, "Behind it sits a great gathering."), (GATHERING, 10067, "An assembly sits in the dark."), (GATHERING, 10067, "He peers at the assembled court."),
    (WIND, 10068, "Then a wind rises."), (WIND, 10068, "A gust ripples the river."), (WIND, 10068, "It curls like the hair of an apsara."),
    (DINNER, 10076, "He orders a rich dinner."), (DINNER, 10076, "His cook makes it."), (DINNER, 10076, "It is a Mughlai meal with much ghee."),
    (DRIVES, 10078, "He drives to his office."), (DRIVES, 10078, "He puts on a sun hat."), (DRIVES, 10078, "He drove off in the morning."),
    (DRAWN, 10080, "Something pulls him home."), (DRAWN, 10080, "He is drawn back to the palace."), (DRAWN, 10080, "He is pulled towards the house."), (DRAWN, 10080, "It draws him to it."),
    (PILLARS, 10085, "The roof rests on pillars."), (PILLARS, 10085, "A pillar stands on each side."), (PILLARS, 10085, "It has three rows of pillars."),
    (THEY_RUN, 10088, "It is as if they all fled."), (THEY_RUN, 10088, "There is a commotion in the hall."), (THEY_RUN, 10088, "A court seems to run away before him."),
    (HEARS, 10093, "He hears a fountain in the dark."), (HEARS, 10093, "He heard music."), (HEARS, 10093, "He hears the gong strike."),
    (ANKLETS, 10094, "Anklets ring somewhere."), (ANKLETS, 10094, "Gold ornaments clink."), (ANKLETS, 10094, "An anklet sounds near him."),
    (THE_DEAD, 10096, "It is like music from the world of the dead."), (THE_DEAD, 10096, "A bulbul sings in its cage."), (THE_DEAD, 10096, "The cranes call in the garden."),
    (ONLY_TRUTH, 10097, "It seems to him the only truth."), (ONLY_TRUTH, 10097, "All else seems false."), (ONLY_TRUTH, 10097, "Everything else is a mirage."),
    (HE_LAUGHS, 10100, "He laughs aloud."), (HE_LAUGHS, 10100, "In the dark hall he laughs."), (HE_LAUGHS, 10100, "At last he burst out laughing."),
    (TAKES_HOLD, 10039, "The house took hold of him."), (TAKES_HOLD, 10039, "He falls under its spell."), (TAKES_HOLD, 10039, "It seems to digest him."),
    (STEPS, 10051, "He hears footsteps."), (STEPS, 10051, "He heard a sound behind him."), (STEPS, 10051, "A footfall on the stairs made him turn."),
]  # fmt: skip


@pytest.mark.parametrize(("what", "line", "text"), TOLD_FROM_A_LINE_ON)
def test_what_comes_in_the_part_is_told_from_its_line_on_and_to_nobody_before(what, line, text):
    assert what in told_too_early(text, 10000) and what in told_too_early(text, line - 1) and what not in told_too_early(text, line)


@pytest.mark.parametrize(
    "text",
    [
        "There was no one.", "He turned round and saw nobody.", "The palace stands alone.", "Nobody lives near it.", "It is hard to make people believe it.", "The train came and stopped at the junction.", "The river was thin.", "He told them a story.",
        "He heard many feet run down the steps.", "He heard women laugh, and saw nobody.", "Something pulled him home.", "He left his report unfinished.", "In the dark hall he laughed aloud.", "It seemed to him that a great gathering fled.",
        "The Hungry Stones", "It is a story that he made up.", "He lived there without a woman beside him.", "Not one of them slept there at night.", "They were waiting for the second train.",
    ],
)  # fmt: skip
def test_what_the_part_has_told_is_not_caught(text):
    assert told_too_early(text, LAST_LINE) == []


# What of one is told in the other


@pytest.mark.parametrize(
    ("line", "what", "text"),
    [
        (LAST_LINE, IN_THE_FIRST[0], "Shyam hid it."), (LAST_LINE, IN_THE_FIRST[0], "Bhaurao is his father."), (LAST_LINE, IN_THE_FIRST[0], "They live in Palgad."),
        (LAST_LINE, IN_THE_FIRST[1], "In it his mother dies."), (LAST_LINE, IN_THE_FIRST[1], "She has malaria."), (LAST_LINE, IN_THE_FIRST[1], "He walks round the banyan for her."), (LAST_LINE, IN_THE_FIRST[1], "His elder sister gets married."),
        (354, IN_THE_SECOND[0], "Karim Khan warned him."), (354, IN_THE_SECOND[0], "It stands at Barich."), (354, IN_THE_SECOND[0], "The Shusta runs below."),
        (354, IN_THE_SECOND[1], "A madman cries there."), (354, IN_THE_SECOND[1], "The palace is haunted."), (354, IN_THE_SECOND[1], "In the house he hears footsteps."), (354, IN_THE_SECOND[1], "It is about a slave girl."),
    ],
)  # fmt: skip
def test_what_is_one_books_own_is_caught_in_the_other_and_not_in_itself(line, what, text):
    assert what in told_of_another(text, line)
    assert what not in told_of_another(text, LAST_LINE if line < 10000 else 354)


@pytest.mark.parametrize("text", ["“Shyam’s Mother” is by Sane Guruji.", "It is about a boy and his mother.", "“The Hungry Stones” is about an old white palace.", "He owes money.", "They come to the funeral.", "He learns to swim."])
def test_what_the_shelf_says_and_what_another_book_may_truly_tell_is_not_caught(text):
    assert told_of_another(text, 354) == told_of_another(text, LAST_LINE) == []


# What the app itself says of it


def test_nothing_of_either_list_and_nothing_of_the_other_book_stands_on_its_sheet(tmp_path, second):
    beside = with_the_second(tmp_path)  # as everybody holds it
    for book in (second, beside):
        for line in (10000, 10001, LAST_LINE):
            sheet = about_at(book, line).for_questions("Who is he?").text(("en", "kn"))  # without the shelf, on which other books may be of ghosts and of love
            assert "Shusta" in sheet and told_too_early(sheet, 10000) == [] == told_of_another(sheet, line)
    assert told_of_another(about_at(beside, 354).text(("en", "kn")), 354) == []


def test_what_the_second_part_tells_is_closed_to_whoever_stands_at_the_end_of_the_first():
    """Seventeen things, and the cards, the sheet and the shelf hold every one of them back (below)."""
    of_two = {what: line for line, whats in NOT_BEFORE_IN_THE_STONES.items() if line > LAST_OF_ONE for what in whats}
    assert len(of_two) == 17
    for what, line in of_two.items():
        assert what in told_too_early(LINES[line], LAST_OF_ONE) and what not in told_too_early(LINES[line], LAST_LINE), what


def test_the_three_cards_of_the_first_part_tell_nothing_that_it_has_not_told_and_nothing_of_the_other_book(second):
    cards = second.nights[0].cards()
    assert [card.number for card in cards] == [10001, 10002, 10003]
    for card in cards:
        written = "\n".join([card.question["en"], card.title["en"], *(point["en"] for point in card.points)])
        text = f"{written}\n{LINES[card.line]}"
        assert told_too_early(text, LAST_OF_ONE) == [] == told_of_another(text, LAST_OF_ONE), card.number
        assert not re.search(r"\b(?:I|me|my|you|your)\b", written), "nobody of the book is the reader's or Svaram's own"
        assert "ಯಾರೋ" not in repr((card.question["kn"], card.title["kn"], card.points)), "nor are the steps somebody's"


def test_the_three_cards_of_the_second_part_tell_nothing_that_comes_later_and_each_what_the_first_part_has_not_told(second):
    cards = [card for card in load_cards(second.folder / "night-02.part-1.cards.json") if not card.dropped]
    assert [(card.number, card.line) for card in cards] == [(10005, 10060), (10008, 10077), (10009, 10080)]
    for card in cards:
        written = "\n".join([card.question["en"], card.title["en"], *(point["en"] for point in card.points)])
        assert told_too_early(f"{written}\n{LINES[card.line]}", LAST_LINE) == [] == told_of_another(written, LAST_LINE), card.number
        assert told_too_early(written, LAST_OF_ONE) != [], "so no screen may show it to whoever has not come so far"
        assert not re.search(r"\b(?:I|me|my|you|your)\b", written) and "ಯಾರೋ" not in repr((card.question["kn"], card.title["kn"], card.points))


def test_nor_do_the_shelf_svarams_own_sentences_its_parts_name_and_what_the_models_are_told_of_it(second):
    row = next(book for book in load_shelf().books if book.id == KEY)
    own = OF[KEY]
    said = [row.says["en"], second.nights[0].called["en"], second.nights[0].who, own.people, own.once_more, own.on_cards, INSTRUCTION, json.dumps(json.loads((WORDS / "en.json").read_text(encoding="utf-8"))["svaram"], ensure_ascii=False)]
    said.append(json.dumps(json.loads((WORDS / "kn.json").read_text(encoding="utf-8"))["svaram"]["from_english"]["of_other_books"]["2"]["examples"]))
    for text in said:
        assert told_too_early(text, LAST_OF_ONE) == [], text[:80]
