"""How the third book is put into Hindi: its names in Devanagari, the words that are the same in every line, and what the model is told for Hindi alone."""

from book import prompts
from book.books import BOOKS
from book.find_names import spelling_fault
from book.names import FIXED_WORDS, lines_of, load_names, names_file
from book.night import lines_of_the_book

BOOK = BOOKS["koti_chennaya"]
KANNADA = lines_of_the_book("kn", book=BOOK)
HINDI_WORDS = FIXED_WORDS[(BOOK.key, "hi")]


def test_every_name_has_one_hindi_spelling_with_its_own_consonants():
    names = load_names(names_file(BOOK))
    assert [name.spelled["kn"] for name in names if spelling_fault(name.spelled["kn"], name.spelled["hi"], "hi", "kn")] == [] and len(names) == 31
    hindi = {name.spelled["en"]: name.spelled["hi"] for name in names}
    assert hindi["Koti"] == "कोटि" and hindi["Deyi"] == "देई" and hindi["Baiditi"] == "बैदिति" and len(set(hindi.values())) == 31
    assert not any("ळ" in spelling for spelling in hindi.values()), "a letter that Hindi does not have"


def test_each_fixed_word_stands_in_the_lines_and_is_no_name():
    """One that stands in none would be given to nobody."""
    assert [word.spelled for word in HINDI_WORDS if not lines_of(word, KANNADA, HINDI_WORDS)] == [] and len(HINDI_WORDS) < 12
    assert all(set(word.spelled) == {"kn", "hi"} for word in HINDI_WORDS)


def test_the_model_is_told_whom_one_says_what_to_in_hindi():
    task = prompts.translate_task("hi", [20001], [], "", from_english=True, book=BOOK)
    assert "The Ballala says तुम to Deyi" in task and "Deyi says आप to the Ballala" in task and "the brothers say आप to the minister" in task
