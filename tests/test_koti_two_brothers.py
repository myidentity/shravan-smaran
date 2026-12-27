"""The two names together are the book's name and the two heroes. What is asked, or said, of the book goes to the sheet, on which nothing of the story stands; what is asked of the brothers goes
to the lines. In the first milestone that made no difference, for the two are born at its end; the second one is about them."""

import pytest

from book.about import about_at
from book.books import BOOKS
from book.reading import Night
from tests.never_told import told_too_early

BOOK = Night(book=BOOKS["koti_chennaya"], beside=())
LINES = (20062, 20088, 20131, 20152)

OF_THE_BOOK = [
    "Who wrote Koti Chennaya?", "What is Koti Chennaya?", "What’s Koti Chennaya about?", "When was Koti Chennaya printed?", "Is Koti Chennaya a true story?", "In which language was Koti Chennaya written?",
    "Is there a film of Koti Chennaya?", "Was the book Koti-Chennaya translated?", "Tell me about Koti Chennayya.", "Who sings Koti Chennaya as an epic?", "Are there shrines of Koti Chennaya?",
    "ಕೋಟಿ ಚೆನ್ನಯ ಬರೆದವರು ಯಾರು?", "ಕೋಟಿ ಚೆನ್ನಯ ಅಂದರೆ ಏನು?", "ಕೋಟಿ ಚೆನ್ನಯ ಪುಸ್ತಕ ಯಾವಾಗ ಪ್ರಕಟವಾಯಿತು?", "ಕೋಟಿ-ಚೆನ್ನಯ ಯಾವ ಭಾಷೆಯಲ್ಲಿದೆ?", "ಕೋಟಿ ಚೆನ್ನಯ ಸಿನಿಮಾ ಇದೆಯಾ?", "ಕೋಟಿ ಚೆನ್ನಯ ಬಗ್ಗೆ ಹೇಳಿ.",
]  # fmt: skip
OF_THE_BROTHERS = [
    "Who are Koti and Chennaya?", "What did Koti Chennaya do when he took the ball?", "Did Koti Chennaya hit him back?", "In whose house did Koti Chennaya grow up?", "What is Koti Chennaya's field called?",
    "How many oxen did Koti Chennaya send?", "Where do Koti Chennaya live now?", "What happens to Koti Chennaya in the story?", "What do Koti Chennaya say in this book when he beats the oxen?",
    "ಕೋಟಿ ಚೆನ್ನಯರು ಯಾರು?", "ಕೋಟಿ ಚೆನ್ನಯ ಯಾರ ಮನೆಯಲ್ಲಿ ಬೆಳೆದರು?", "ಕೋಟಿ ಚೆನ್ನಯ ಏನು ಮಾಡಿದರು?", "ಕೋಟಿ-ಚೆನ್ನಯ ಎಷ್ಟು ಎತ್ತು ಕಳುಹಿಸಿದರು?", "ಕೋಟಿ ಚೆನ್ನಯ ಅವನನ್ನು ಹೊಡೆದರಾ?", "ಕೋಟಿಚೆನ್ನಯರ ಗದ್ದೆ ಎಲ್ಲಿದೆ?", "ಈ ಕಥೆಯಲ್ಲಿ ಕೋಟಿ ಚೆನ್ನಯ ಎಲ್ಲಿಗೆ ಹೋದರು?",
]  # fmt: skip


@pytest.mark.parametrize("question", OF_THE_BOOK)
def test_a_question_about_the_book_goes_to_the_sheet_at_whatever_line(question):
    assert all(about_at(BOOK, line).is_asked_of(question) for line in LINES)


@pytest.mark.parametrize("question", OF_THE_BROTHERS)
def test_a_question_about_the_two_brothers_goes_to_the_lines(question):
    assert not any(about_at(BOOK, line).is_asked_of(question) for line in LINES)


@pytest.mark.parametrize(
    ("language", "text", "is_it"),
    [
        ("en", "Koti Chennaya grew up in Sayina Baidya's house.", False), ("en", "The minister struck their hands. Koti Chennaya did not raise a hand.", False), ("en", "Koti Chennaya was printed in 1924.", True),
        ("en", "The film “Koti Chennaya” came in 2007.", True), ("en", "Koti Chennaya is an old story of the Tulu country.", True), ("en", "Koti Chennaya sent four oxen. He told the story later.", False),
        ("kn", "ಕೋಟಿ ಚೆನ್ನಯ ಸಾಯಿನ ಬೈದ್ಯನ ಮನೆಯಲ್ಲಿ ಬೆಳೆದರು.", False), ("kn", "ಕೋಟಿ ಚೆನ್ನಯ ಕೈಯೆತ್ತಲಿಲ್ಲ.", False), ("kn", "ಕೋಟಿ ಚೆನ್ನಯ ಒಂದು ಹಳೆಯ ಕಥೆ.", True), ("kn", "ಕೋಟಿ ಚೆನ್ನಯ 1924ರಲ್ಲಿ ಪ್ರಕಟವಾಯಿತು.", True),
    ],
)  # fmt: skip
def test_an_answer_is_proved_by_the_sheet_where_it_speaks_of_the_book_and_by_the_lines_where_it_speaks_of_the_two(language, text, is_it):
    assert about_at(BOOK, 20152).is_spoken_of(text, language) == is_it


def test_the_writer_and_whatever_else_is_the_books_alone_is_it_without_any_other_word():
    assert all(about_at(BOOK, 20131).is_asked_of(question) for question in ("Who is Panje?", "What is a garadi?", "ಪಂಜೆ ಮಂಗೇಶರಾವ್ ಯಾರು?"))


@pytest.mark.parametrize("language", ["en", "kn"])
def test_no_line_of_the_book_is_taken_for_a_word_about_it(language):
    lines = BOOK.lines(language)
    assert [n for n, text in lines.items() if about_at(BOOK, 20152).is_spoken_of(text, language)] == []


def test_the_sheet_tells_nothing_of_the_second_milestone_to_anybody():
    """It is the same for everybody, however far they have come."""
    sheet = about_at(BOOK, 20152).text(("kn",))
    assert told_too_early(sheet, 20000) == [] and "“ಕೋಟಿ ಚೆನ್ನಯ”" in sheet
