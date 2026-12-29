"""The presses of somebody who reads alone on every screen of the book, in the order in which they stand: the one place that says which there are.
Each keeps its name and its word. A test goes through them all (`test_page_alone_walk_through.py`)."""

BOOK = "leave listen_on read"
PAPER = {
    # the book is read to her, or stands still
    "listening": f"{BOOK} again ask pause",
    "listening_to_a_long_line": f"{BOOK} again ask pause",
    "no_connection": f"{BOOK} again ask pause",
    "no_more_questions_while_listening": f"{BOOK} again ask pause",
    "held_back": f"{BOOK} listen",
    "stopped": f"{BOOK} ask enough go_on",
    "stopped_at_a_long_line": f"{BOOK} ask enough go_on",
    "the_end": "leave read restart ask shelf",
    # she reads herself; "From the beginning" comes under the text with its end, or where the line is dead: before that the next milestone may come there
    "reading_myself": f"{BOOK} ask",
    "listened_up_to_here": f"{BOOK} ask",
    "reading_without_a_connection": f"{BOOK} restart ask",
    "reading_ahead": f"{BOOK} read_far ask",
    "the_end_of_the_text": f"{BOOK} restart ask",  # its sheet comes when the last line has stood there for a second
    # a question aloud
    "about_to_ask": "back type hold",
    "held_too_short": "back type hold",
    "phone_asks": "back type hold",
    "asking_aloud_before_a_word": "back type hold",
    "not_heard": "back type hold",
    "asking_aloud": "back type hold",
    "a_long_question_aloud": "back type hold",
    "about_to_ask_ahead": "back read_far type hold",
    "asking_aloud_ahead": "back read_far type hold",
    "thinking": "back go_on",
    "a_long_question_that_is_thought_about": "back go_on",
    "no_answer_yet": "back retry go_on",
    "answered_aloud": "back go_on hold",
    "a_long_answer_aloud": "back go_on hold",
    "not_yet": "back go_on hold",
    # and in writing
    "typing": "back speak send",
    "typing_at_length": "back speak send",
    "typing_that_did_not_work": "back speak send",
    "typing_ahead": "back speak read_far send",
    "typed_while_listening": "back hear_it type go_on",
    "a_long_answer_while_listening": "back hear_it type go_on",
    "asked_on_the_page": "back hear_it type go_on",
    "a_long_answer_on_the_page": "back hear_it type go_on",
    "asked_on_the_page_not_yet": "back type go_on",
    "the_books_line_alone": "back type go_on",
    "asked_ahead": "back hear_it read_far type go_on",
    # it cannot be asked
    "no_microphone": "back speak send",
    "talking_is_over": "back go_on type",
    "talking_does_not_work": "back go_on type",
    "talking_is_over_by_eye": "back send",
    "talking_does_not_work_by_eye": "back speak send",
    "no_more_questions": "back go_on",
}
WITH_CARDS = f"{BOOK} restart share_kept ask shelf cards"  # the last line stands before her eyes, and the night's cards have come
