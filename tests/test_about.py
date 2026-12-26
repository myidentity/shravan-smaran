"""The sheet about the book: one file, the page's own names, and nothing that comes later in the book."""

import pytest

from book.about import SHEET, About
from book.cut import FOLDER
from book.reading import WORDS, Night
from tests.never_told import NEVER_TOLD, told_too_early
from tests.test_words_alone import words_of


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


@pytest.mark.parametrize("fact", ["Shyamchi Aai", "Marathi", "Pandurang Sadashiv Sane", "1899", "1950", "Nashik jail in February 1933", "1935 or 1936", "42 nights", "British", "1953", "Shanta Gokhale", "Night Two is not here yet"])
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
        ("Hey, who is the author of the book?", True), ("Who r you?", True), ("ನೀವು ಯಾರು?", True), ("Has it been translated?", True), ("Is the rest of the book here?", True), ("ಇಡೀ ಪುಸ್ತಕದಲ್ಲಿ ಎಷ್ಟು ರಾತ್ರಿಗಳಿವೆ?", True),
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
    asked += [row[3] for one in SETS.values() for rows in one.values() for row in rows if row[0] in (READ, LATER)]
    assert len(asked) > 200 and [q for q in asked if Night().about.is_asked_of(q)] == []


@pytest.mark.parametrize("language", ["en", "kn"])
def test_no_line_of_the_night_is_taken_for_a_word_about_the_book(language):
    night = Night()
    assert [n for n, line in night.lines(language).items() if night.about.is_spoken_of(line, language)] == []
