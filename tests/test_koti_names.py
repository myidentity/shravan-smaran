"""The names of the third book, which was written in Kannada: how an English spelling of a Kannada name is judged, and what the model is told of the names."""

import hashlib
import json
import re

import pytest

from book import text
from book.books import BOOKS
from book.cut import frozen_file
from book.find_names import list_of, listed, spell_task, spelling_fault
from book.names import lines_of, load_names, names_file
from book.night import lines_in, lines_of_the_book
from book.prompts import TOLD
from tests.stand_in import never_called

BOOK = BOOKS["koti_chennaya"]
KANNADA, BOTH = lines_in("kn", book=BOOK), lines_of_the_book("kn", book=BOOK)
THE_FIRST_28 = "6de055ea10a9df64a1769c0759f2c235f06453cf1b9fc3ab6126eda37b304c5e"  # as they were spelled while the book had one milestone
RIGHT = {
    "ಕೋಟಿ": "Koti", "ಚೆನ್ನಯ": "Chennaya", "ದೇಯಿ": "Deyi", "ಬಲ್ಲಾಳ": "Ballala", "ಮಲ್ಲಯ": "Mallaya", "ಪೆರುಮಾಳು": "Perumalu", "ಪಡುಮಲೆ": "Padumale",
    "ಉಪ್ಪಿನಂಗಡಿ": "Uppinangadi", "ಕಿನ್ನಿದಾರು": "Kinnidaru", "ಎಣ್ಮೂರು": "Enmuru", "ಕಾಂತಣ್ಣ": "Kantanna", "ಕೋಟೇಶ್ವರ": "Koteshvara", "ಬೈದ್ಯ": "Baidya",
}  # fmt: skip


@pytest.mark.parametrize(("name", "spelling"), RIGHT.items())
def test_a_right_english_spelling_of_a_kannada_name_is_taken(name, spelling):
    """Every one was refused, for "it does not have the consonants of", because the letters were moved to Devanagari for a Bengali name alone."""
    assert spelling_fault(name, spelling, "en", "kn") is None


@pytest.mark.parametrize(
    ("name", "wrong"),
    [("ಕೋಟಿ", "Kodi"), ("ಚೆನ್ನಯ", "Chandaya"), ("ದೇಯಿ", "Devi Bai"), ("ಬಲ್ಲಾಳ", "Ballava"), ("ಮಲ್ಲಯ", "Nullaya"), ("ಪಡುಮಲೆ", "Padumane"), ("ಕಿನ್ನಿದಾರು", "Kinnigaru"), ("ಪೆರುಮಾಳು", "Peruma")],
)
def test_one_with_other_consonants_is_refused(name, wrong):
    assert "consonants" in spelling_fault(name, wrong, "en", "kn")


def test_the_a_at_the_end_of_a_kannada_name_is_said():
    """In Marathi a name that ends in a bare consonant is said without one, so there "Khota" has an A too many. In Kannada it is said: Chennaya, Ballala."""
    assert spelling_fault("ಚೆನ್ನಯ", "Chennaya", "en", "kn") is None and spelling_fault("ಬಲ್ಲಾಳ", "Ballala", "en", "kn") is None
    assert "A too many" in spelling_fault("ಬಲ್ಲಾಳ", "Ballaala", "en", "kn")
    assert "A too many" in spelling_fault("खोत", "Khota", "en") and "A too many" in spelling_fault("বরীচ", "Baricha", "en", "bn")


def test_a_kannada_name_in_kannada_letters_is_no_english_spelling():
    assert "Latin" in spelling_fault("ಕೋಟಿ", "ಕೋಟಿ", "en", "kn")


def test_what_the_model_is_told_of_the_names_that_are_words_too():
    told = spell_task("en", [1], BOOK)
    assert "names from a Kannada book" in told and "ಕೋಟಿ is what a boy is called" in told and "never the number" in told


def test_every_word_that_the_model_is_told_stands_in_the_lines_and_nothing_of_later():
    """One that is spelled otherwise would be given to nobody. And the model hears nothing of what the rest of the book tells."""
    lines, told = "\n".join(BOTH.values()), TOLD[BOOK.key]
    assert [word for word in told.words if word not in lines] == [] and len(told.words) > 60
    everything = " ".join([told.story, *told.of_the_night.values(), told.to_mind, *told.words.values(), told.not_plain])
    assert not re.search(r"Shyam|Marathi|Tagore|Bengali|\bkill|\bmurder|\bpoison|\bEnmur|\bbattle|\bwarrior|\bhero|\bhunted|\bprison|\bflee|\brevenge", everything, re.IGNORECASE)


def test_the_words_of_the_second_part_stand_in_no_line_of_the_first():
    """So nothing that is told of them was ever told of a line of the first, nor of what happens after it: its own row says no more than it did."""
    first, told = "\n".join(KANNADA.values()), TOLD[BOOK.key]
    of_the_first = " ".join([told.story, told.of_the_night[1], told.to_mind, *(meaning for word, meaning in told.words.items() if word in first)])
    assert sum(word in first for word in told.words) == 102 and len(told.words) == 196 and not re.search(r"\bball\b|\bdie[sd]?\b|\bspell on\b|\boxen\b|\buncle\b", of_the_first)


def test_the_list_holds_31_names_and_each_stands_in_the_lines_the_first_28_as_they_were():
    names = listed(list_of(BOOK), BOTH, "kn")
    assert len(names) == 31 and [name.spelled["kn"] for name in names][24:] == ["ಕೋಟೇಶ್ವರ", "ಕೋಟಿ", "ಚೆನ್ನಿಗ", "ಚೆನ್ನಯ", "ಒಕ್ಕಲಿಗ", "ಅನಿಲಜೆ", "ಏರಜೆ"]
    assert [name.spelled["en"] for name in load_names(names_file(BOOK))][28:] == ["Okkaliga", "Anilaje", "Eraje"]
    rows = json.loads(names_file(BOOK).read_text(encoding="utf-8"))[:28]
    assert all(list(row["spelled"]) == ["kn", "en", "hi"] and row["spelled"].pop("hi") for row in rows)  # Hindi came later, and beside them
    before = json.dumps(rows, ensure_ascii=False)
    assert hashlib.sha256(before.encode("utf-8")).hexdigest() == THE_FIRST_28
    assert {number for name in names if name.spelled["kn"] == "ಕೋಟಿ" for number in lines_of(name, KANNADA, names)} == {20087}


def test_no_command_puts_the_book_into_its_own_kannada(capsys):
    """Its Kannada is what was printed: nothing translates it, reads it a second time or writes it again."""
    before = frozen_file(1, BOOK).read_bytes()
    assert text.main(["--book", "koti_chennaya", "--lang", "kn", "--part", "1", "--yes", "--limit", "9999"], env={}, make_client=never_called) == 1
    assert "is put into English and Hindi only" in capsys.readouterr().err and frozen_file(1, BOOK).read_bytes() == before
