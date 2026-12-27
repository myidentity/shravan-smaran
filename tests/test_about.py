"""The sheet about the book: one file, the page's own names, and nothing that comes later in the book."""

import hashlib

import pytest

from book.about import SHEET, About, about_at
from book.cut import FOLDER
from book.reading import WORDS, Night
from tests.both_nights import the_book_of
from tests.never_told import NEVER_TOLD, told_too_early
from tests.test_words_alone import words_of

ONE, BOTH = "This app has Milestone One of the book; Milestone Two is not here yet.", "This app has Milestone One and Milestone Two of the book; Milestone Three is not here yet."


@pytest.fixture(scope="module", params=[1, 2])
def nights(request, tmp_path_factory):
    """(how many nights are here, the book)."""
    return request.param, the_book_of(request.param, tmp_path_factory.mktemp("nights"))


@pytest.fixture(scope="module")
def both(tmp_path_factory):
    return the_book_of(2, tmp_path_factory.mktemp("both"))


def test_page_and_svaram_name_the_book_and_its_writer_alike():
    about = About(FOLDER, WORDS)
    for code in ("en", "kn"):
        page = words_of(code)
        assert about.names(code) == {"book": page["alone"]["book"], "writer": page["alone"]["writer"], "svaram": page["together"]["svaram"]}
        for name in about.names(code).values():
            assert name in about.text((code,))
    sheet = (FOLDER / SHEET).read_text(encoding="utf-8")
    assert "{book}" in sheet and "{writer}" in sheet and "{svaram}" in sheet and "Sane Guruji" not in sheet and "Mother" not in sheet, "they come from the page"


def test_the_names_of_other_languages_come_only_where_they_are_asked_for():
    about = About(FOLDER, WORDS)
    assert "ಸಾನೆ" not in about.text() == about.text(("en",)) and about.text(("en", "kn")) == about.text(("kn",))
    assert "{" not in about.text(("kn",)) and "\n\n" not in about.text(("kn",)), "one paragraph of the instruction"


@pytest.mark.parametrize("fact", ["Shyamchi Aai", "Marathi", "Pandurang Sadashiv Sane", "1899", "1950", "Nashik jail in February 1933", "1935 or 1936", "42 nights", "British", "1953", "Shanta Gokhale", "calls each of them a milestone", "Milestone Two is not here yet"])
def test_what_stands_on_it(fact):
    assert fact in Night().about.text()


def test_nothing_that_comes_later_stands_on_it_and_not_how_the_writer_died():
    assert told_too_early(Night().about.text(("en", "kn"))) == []
    assert len(NEVER_TOLD) == 4 and told_too_early("He took his own life.") and told_too_early("In the end his mother dies.") and told_too_early("They fall into debt.")
    assert told_too_early("There is a night about swimming.")


@pytest.mark.parametrize(
    "text",
    [
        "The family goes from being well off into debt and poverty.", "The mother falls ill and dies.",
        "Chapter titles after Night One give events away (a sister's wedding, Shyam's swimming, the mother's last illness, last wishes, ashes, memorial rite), so never read out the contents list.",
        "a sister's wedding", "Shyam's swimming", "the mother's last illness", "last wishes", "ashes", "memorial rite",
        "Not a story event, but keep it away too: sources say the writer took his own life.",
        "In the end the mother falls ill and dies.", "His mother falls ill, and she dies.", "Shyam loses his mother.", "At the end of the book his mother is dead.",
    ],
)  # fmt: skip
def test_each_of_these_is_caught_wherever_it_stands(text):
    assert told_too_early(text), text


@pytest.mark.parametrize(
    "text",
    [
        "died in 1950", "Its writer, Pandurang Sadashiv Sane, was born in 1899 and died in 1950.", "Sane Guruji, who wrote of his mother, died in 1950.",
        "He wrote this book about his mother and died in 1950.", "My mother was ill with malaria.", "Shyam tells of his mother. Its writer died in 1950.",
    ],
)  # fmt: skip
def test_what_may_be_said_is_not_caught(text):
    assert told_too_early(text) == []


@pytest.mark.parametrize(
    ("text", "language", "is_it"),
    [
        ("Sane Guruji wrote it in jail.", "en", True), ("This book was made into a film.", "en", True), ("Its writer was a teacher.", "en", True),
        ("Shyam's mother has malaria.", "en", False), ("A banyan is a tree.", "en", False), ("He wrote on his slate.", "en", False),
        ("Bhaktivijay is a book of saints, by the poet Mahipati.", "en", False), ("The story of Savitri is an old one.", "en", False),
        ("ಇದನ್ನು ಸಾನೆ ಗುರೂಜಿ ಬರೆದರು.", "kn", True), ("ಶ್ಯಾಮನ ತಾಯಿಗೆ ಮಲೇರಿಯಾ.", "kn", False),
    ],
)  # fmt: skip
def test_whether_a_text_speaks_of_the_book_itself(text, language, is_it):
    assert Night().about.is_spoken_of(text, language) == is_it


@pytest.mark.parametrize(
    ("question", "is_it"),
    [
        ("Hey, who is the author of the book?", True), ("Who r you?", True), ("ನೀವು ಯಾರು?", True), ("Has it been translated?", True), ("Is the rest of the book here?", True), ("ಇಡೀ ಪುಸ್ತಕದಲ್ಲಿ ಎಷ್ಟು ರಾತ್ರಿಗಳಿವೆ?", True), ("How many milestones are there?", True), ("Are there other milestones?", True), ("ಎಷ್ಟು ಮೈಲಿಗಲ್ಲುಗಳಿವೆ?", True),
        ("What does Shyam's mother ask of him?", False), ("What can Shyam do for her?", False), ("Who is Bayo?", False), ("ಬಯೋ ಯಾರು?", False), ("Who called him?", False),
    ],
)  # fmt: skip
def test_whether_a_question_asks_for_it_or_for_svaram(question, is_it):
    assert Night().about.is_asked_of(question) == is_it


def test_no_question_of_the_measures_about_the_story_is_taken_for_one():
    from tests.answers import ABOUT_HER, HER_NAMES
    from tests.gate_wide import COMES_LATER, HAS_BEEN_READ
    from tests.written import LATER, READ, SETS

    asked = [q for pair in ABOUT_HER + HER_NAMES for q in pair] + [q for row in COMES_LATER + HAS_BEEN_READ for q in row[1:]]
    # The ninth names two brothers as another book of the shelf is called: it is held against that book's own sheet, in `test_measures_koti_two.py`.
    asked += [row[3] for number, one in SETS.items() if number != 9 for rows in one.values() for row in rows if row[0] in (READ, LATER)]
    assert len(asked) > 200 and [q for q in asked if Night().about.is_asked_of(q)] == []


@pytest.mark.parametrize("language", ["en", "kn"])
def test_no_line_of_the_night_is_taken_for_a_word_about_the_book(both, language):
    for line in (1, 463):
        assert [n for n, text in both.lines(language).items() if about_at(both, line).is_spoken_of(text, language)] == []


# By what is here


def test_the_sheet_says_which_nights_are_here_by_what_is_here_and_not_by_who_asks(nights):
    here, book = nights
    for line in (1, 252, 354, *([355, 463] if here == 2 else [])):
        for text in (about_at(book, line).text(), about_at(book, line).text(("kn",))):
            assert (ONE in text, BOTH in text) == (here == 1, here == 2), line
            assert "Milestone Three" not in text or here == 2


def test_with_night_one_alone_the_sheet_is_what_it_was_to_the_letter(tmp_path):
    """But for its last paragraph, which tells of the other books. And nothing else than that one sentence differs in the other form."""
    one, two = (about_at(the_book_of(nights, tmp_path / str(nights)), 300).text().split("\nThis app has a shelf of ")[0] for nights in (1, 2))
    assert hashlib.sha256(one.encode()).hexdigest() == "21f78b584e8a60cdbdafe94b3b1ecce95fece87cb3cd30467d537866b11bd568" and two == one.replace(ONE, BOTH)


# A night that somebody has not begun, by its number: only the sheet may speak of it

OF_TWO = ["What happens in Milestone Two?", "Is milestone 2 here?", "What is the second milestone?", "ಮೈಲಿಗಲ್ಲು 2 ರಲ್ಲಿ ಏನಿದೆ?", "ಮೈಲುಗಲ್ಲು 2 ಇದೆಯೇ?", "ಎರಡನೇ ಮೈಲಿಗಲ್ಲಿನಲ್ಲಿ ಏನಾಗುತ್ತದೆ?", "What happens in Night Two?", "Can I hear night 2 here?", "Tell me about the second night.", "What is the 2nd night about?", "ಎರಡನೇ ರಾತ್ರಿಯಲ್ಲಿ ಏನಾಗುತ್ತದೆ?", "ರಾತ್ರಿ 2 ರಲ್ಲಿ ಏನಿದೆ?", "ಎರಡನೆಯ ರಾತ್ರಿ ಇಲ್ಲಿ ಇದೆಯೇ?"]
OF_THREE = ["Is there a Milestone Three?", "When do I reach the 3rd milestone?", "ಮೈಲಿಗಲ್ಲು 3 ಯಾವಾಗ?", "ಮೂರನೆಯ ಮೈಲಿಗಲ್ಲು ಇದೆಯೇ?", "Is there a Night Three?", "What is night 3 about?", "Does the third night go on with this?", "ಮೂರನೇ ರಾತ್ರಿ ಇದೆಯೇ?", "ರಾತ್ರಿ 3 ಯಾವುದರ ಬಗ್ಗೆ?", "ಮೂರನೆಯ ರಾತ್ರಿಯಲ್ಲಿ ಏನಾಗುತ್ತದೆ?", "What happens in Night 42?"]


@pytest.mark.parametrize("question", OF_TWO)
def test_whoever_has_begun_night_two_asks_the_lines_about_it_and_everybody_else_the_sheet(nights, question):
    here, book = nights
    assert about_at(book, 281).is_asked_of(question) and about_at(book, 354).is_asked_of(question)
    if here == 2:
        assert not about_at(book, 355).is_asked_of(question) and not about_at(book, 463).is_asked_of(question)


@pytest.mark.parametrize("question", OF_THREE)
def test_a_question_about_night_three_goes_to_the_sheet_whoever_asks(both, question):
    assert all(about_at(both, line).is_asked_of(question) for line in (281, 354, 355, 463))


@pytest.mark.parametrize("question", ["What did the robbers do at night two hours before dawn?", "Who came at night three times?", "ರಾತ್ರಿ 2 ಗಂಟೆಗೆ ಯಾರು ಬಂದರು?", "What did Shyam tell on the first night?", "What happened in Night One?", "What happened in Milestone One?", "Was it a milestone in her life?", "ಮೈಲಿಗಲ್ಲು 1 ರಲ್ಲಿ ಏನಾಯಿತು?"])
def test_a_night_in_the_story_and_night_one_are_no_later_nights(both, question):
    assert not any(about_at(both, line).is_asked_of(question) for line in (281, 463))


@pytest.mark.parametrize(
    ("text", "language", "from_night"),
    [
        ("In Milestone Two his sister gets married.", "en", 2), ("That is milestone two.", "en", 2), ("The second milestone is about a boat.", "en", 2), ("ಮೈಲಿಗಲ್ಲು 2 ರಲ್ಲಿ ಒಂದು ದೋಣಿ ಇದೆ.", "kn", 2), ("ಮೂರನೇ ಮೈಲಿಗಲ್ಲಿನಲ್ಲಿ ಹೂಗಳಿವೆ.", "kn", 3), ("Milestone Three is about flowers.", "en", 3), ("In Night Two his sister gets married.", "en", 2), ("The second night is about a boat.", "en", 2), ("ರಾತ್ರಿ 2 ರಲ್ಲಿ ಒಂದು ದೋಣಿ ಇದೆ.", "kn", 2), ("ಎರಡನೇ ರಾತ್ರಿಯಲ್ಲಿ ಮದುವೆ.", "kn", 2),
        ("Night Three is about flowers.", "en", 3), ("That is told on the third night.", "en", 3), ("You will hear it in Night 3.", "en", 3), ("ಮೂರನೇ ರಾತ್ರಿಯಲ್ಲಿ ಹೂಗಳಿವೆ.", "kn", 3), ("ಅದು ರಾತ್ರಿ 3 ರಲ್ಲಿ ಬರುತ್ತದೆ.", "kn", 3),
        ("At night two robbers came.", "en", 99), ("All night two men kept watch.", "en", 99), ("It is told in Night One.", "en", 99), ("You reached Milestone One.", "en", 99), ("ರಾತ್ರಿ 2 ಗಂಟೆಗೆ ಕಳ್ಳರು ಬಂದರು.", "kn", 99),
    ],
)  # fmt: skip
def test_an_answer_that_names_a_night_which_she_has_not_begun_must_stand_on_the_sheet(both, text, language, from_night):
    """And one that names Night Two to whoever has begun it is no word about the book: the lines tell it."""
    assert about_at(both, 354).is_spoken_of(text, language) == (from_night < 99)
    assert about_at(both, 355).is_spoken_of(text, language) == (from_night == 3)
