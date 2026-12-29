"""The names of the second book: one spelling for each, in the languages it is put into, and none that is an everyday word where somebody looks for names."""

import re

import pytest

from book.books import BOOKS
from book.find_names import list_of, listed, spelling_fault
from book.names import JOINERS, lines_of, load_names, names_file, names_for, names_in, spelling_pattern
from book.night import lines_in, lines_of_the_book
from book.prompts import TOLD, second_read_task, translate_task
from book.prompts_stones import FOR_HINDI
from book.rows import as_rows, batches

BOOK = BOOKS["hungry_stones"]
NAMES, BENGALI = load_names(names_file(BOOK)), lines_in("bn", book=BOOK)
WHERE = {  # each name, and the lines in which it stands
    "Kolkata": [10001], "Junagadh": [10020], "Hyderabad": [10020], "Nizam": [10020], "Barich": [10021, 10022, 10025], "Shusta": [10023, 10045],
    "Swachchhatoya": [10023], "Mahmud": [10026], "Karim Khan": [10031],
}  # fmt: skip


def test_there_are_nine_and_each_stands_in_its_lines():
    assert {name.spelled["en"]: lines_of(name, BENGALI, NAMES) for name in NAMES} == WHERE and len(NAMES) == 9
    assert all(set(name.spelled) == {"bn", "en", "kn", "hi"} for name in NAMES)
    assert [name.spelled["bn"] for name in listed(list_of(BOOK), BENGALI, "bn")] == [name.spelled["bn"] for name in NAMES]


def test_every_spelling_passes_the_check_of_the_spellings():
    assert [fault for name in NAMES for code in ("en", "kn", "hi") if (fault := spelling_fault(name.spelled["bn"], name.spelled[code], code, "bn"))] == []


@pytest.mark.parametrize(
    ("name", "wrong", "language"),
    [
        ("শুস্তা", "Shukta", "en"), ("শুস্তা", "ಶುಕ್ತಾ", "kn"), ("বরীচ", "Barik", "en"), ("জুনাগড়", "ಜುನಾಗರ್ಹ್", "kn"), ("করিম খাঁ", "Karim", "en"), ("করিম খাঁ", "ಕರೀಮ್", "kn"),
        ("কলিকাতা", "Calcutta", "en"), ("কলিকাতা", "কলকাতা", "kn"), ("মামুদ", "ಮಹಮೂದ್ ರಾಜ", "kn"), ("বরীচ", "Bariicha", "en"),
        ("শুস্তা", "शुक्ता", "hi"), ("করিম খাঁ", "करीम", "hi"), ("নিজাম", "নিজাম", "hi"), ("বরীচ", "बरीक", "hi"),
    ],
)  # fmt: skip
def test_a_spelling_with_another_consonant_or_in_another_script_is_refused(name, wrong, language):
    assert spelling_fault(name, wrong, language, "bn")


def test_bengali_has_one_letter_for_b_and_v_and_its_own_for_the_z_of_the_nizam():
    """স্বচ্ছতোয়া was refused four times over, because its ব was taken for a B."""
    right = [("স্বচ্ছতোয়া", "Swachchhatoya"), ("নিজাম", "Nizam"), ("জুনাগড়", "Junagadh"), ("মামুদ", "Mahmud"), ("করিম খাঁ", "Karim Khan")]
    assert [spelling_fault(name, spelling, "en", "bn") for name, spelling in right] == [None] * 5


EVERYDAY = {
    "en": "The parish harbour was cold in the horizon; he misses the shoes, the carnival, the khaki coat, the nice woman and the mahogany table of Hydra.",
    "kn": "ನಿಜಾಂಶ ಏನೆಂದರೆ ಕಾರ್ಖಾನೆಯಲ್ಲಿ ಸುಸ್ತಾದವರು ಬರೀ ಸ್ವಚ್ಛ ನೀರು ಕುಡಿದರು, ಮದುವೆಗೆ ಬರೀಗಾಲಿನಲ್ಲಿ ಹೋದರು, ಜೂನ್ ತಿಂಗಳಲ್ಲಿ ಕರಿಮೆಣಸು ಬೆಳೆದರು, ಹೈರಾಣಾದರು.",
    "hi": "जून में महमान बारी-बारी से आए, करीने से बैठे, सुस्ताए, स्वच्छ पानी पिया; निजी काम से निकला हैरान आदमी बरामदे में खाँसता रहा और बारिश थमने पर कोल्हू देखने गया।",
}


@pytest.mark.parametrize("language", ["en", "kn", "hi"])
def test_no_name_is_found_in_everyday_words(language):
    """ನಿಜಾಂ, as Kannada also writes the Nizam, is the beginning of ನಿಜಾಂಶ, "the truth"."""
    assert [name.spelled["en"] for name in NAMES if spelling_pattern(name, language).search(JOINERS.sub("", EVERYDAY[language]))] == []
    assert re.search("ನಿಜಾ", EVERYDAY["kn"])


@pytest.mark.parametrize("language", ["en", "kn", "hi"])
def test_no_name_of_the_second_book_stands_in_a_line_of_the_first(language):
    seen = [
        (name.spelled["en"], number)
        for night in (1, 2)
        for number, line in lines_in(language, night=night).items()
        for name in NAMES
        if spelling_pattern(name, language).search(JOINERS.sub("", line))
    ]
    assert seen == []


def test_every_word_that_the_model_is_told_stands_in_the_lines():
    """One that is spelled otherwise would be given to nobody."""
    text = "\n".join(lines_of_the_book("bn", book=BOOK).values())
    assert [word for word in TOLD[BOOK.key].words if word not in text] == [] and len(TOLD[BOOK.key].words) > 60


def test_what_the_model_is_told_says_who_speaks_and_nothing_of_the_first_book():
    told = TOLD[BOOK.key]
    everything = " ".join([told.story, *told.of_the_night.values(), told.to_mind, *told.words.values(), told.not_plain, *told.in_language.values()])
    assert "10001 to 10019" in everything and "From row 10020 on" in everything and BENGALI[10020].startswith("রাজ্যচালনা সম্বন্ধে")
    assert not re.search(r"Shyam|Marathi|Sane|ghost|spirit|woman of|haunt|mad\b", everything, re.IGNORECASE)


def told_for(language):
    """Everything the model is told for this book in a language: each batch of both parts."""
    for night in BOOK.nights:
        bengali = lines_in("bn", night=night, book=BOOK)
        for some in batches(bengali, BOOK.at_once):
            given, names = as_rows(bengali, some), names_in(some, bengali, names_for(language, BOOK))
            yield translate_task(language, some, names, given, from_english=language != "en", night=night, book=BOOK)
            yield from (second_read_task(language, names, given, doubted=doubted, night=night, book=BOOK) for doubted in (False, True))


def test_only_for_the_hindi_it_is_told_who_is_a_man_and_who_a_woman():
    assert all(FOR_HINDI in task for task in told_for("hi")) and not any(FOR_HINDI in task for language in ("en", "kn") for task in told_for(language))
    assert "'I' is a man in every row" in FOR_HINDI and "bathers and swimmers are women" in FOR_HINDI
