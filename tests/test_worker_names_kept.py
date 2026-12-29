"""A name of the book stands in a Hindi answer as the book spells it, or the answer is not shown (`worker/names_kept.py`). The first two cases are answers that came so when "Koti Chennaya" was asked twenty questions in Hindi."""

import re
from types import SimpleNamespace

import pytest

from book.books import BOOKS, FIRST
from book.hindi import finds
from book.names import load_names, names_file
from book.night import lines_in, text_file
from tests.test_words_alone import words_of
from worker import into_language
from worker.into_language import _fault_of, put_into
from worker.names_kept import NO_ROW, a_name_apart
from worker.of_a_book import from_english

STONES, KOTI = BOOKS["hungry_stones"], BOOKS["koti_chennaya"]
CAME_SO = [
    (
        "The servants went into the hill forest, cut poles, tied them into a litter, gently placed the Ballala on it, carried him to Budi Bommaya's hall and set him down.",
        "नौकर पहाड़ी जंगल में गए, डंडे काटे, उन्हें जोड़कर एक डोली बनाई, बल्लाल को धीरे से उस पर लिटाया, उसे उठाकर बूढ़ी बोम्मय्या के दालान में ले गए और वहाँ उतार दिया।",
        "Budi Bommaya",
    ),
    (
        "Deyi Baiditi washed off the medicine that Ammanna had first applied, then she ground her own medicine and smeared it on the Ballala, stilled it with spells, and cooled it with leaves.",
        "देई ने बैदिति से अम्मण्ण द्वारा लगाई गई दवा धो दी, फिर उसने अपनी दवा पीसकर बल्लाल पर लगा दी, मंत्रों से उसे शांत किया, और पत्तों से ठंडा किया।",
        "Deyi Baiditi",
    ),
]
NOT_IN_THE_MEASURE = [
    (KOTI, "Payya Baidya of Panja married her.", "पंज के पय्य ने बैद्य की बेटी से ब्याह किया।", "पंज के पय्य बैद्य ने उससे ब्याह किया।", "Payya Baidya"),
    (KOTI, "Perumalu Ballala divided the land.", "पेरुमालु और बल्लाल ने ज़मीन बाँटी।", "पेरुमालु बल्लाल ने ज़मीन बाँटी।", "Perumalu Ballala"),
    (KOTI, "She will come for Ayana.", "वह उत्सव पर आएगी।", "वह अयन संक्रांति पर आएगी।", "Ayana"),
    (STONES, "Mahmud the Second built the palace.", "महल महमूद दूसरे ने बनवाया था।", "महल महमूद द्वितीय ने बनवाया था।", "Mahmud the Second"),
    (FIRST, "It is Akka's wedding.", "यह बड़ी बहन की शादी है।", "यह अक्का की शादी है।", "Akka"),
]
OF_NO_NAME = {  # with a capital inside a sentence of the English, and nobody's name
    "God", "Moon", "British", "English", "India", "Puja", "Muslim", "Maker", "Russians", "There", "Vedas", "Persian", "Sanskrit", "Mughlai", "Report", "Mr", "So", "Seven", "Three", "Hills", "Tuesday", "King", "Maharashtra", "Mother", "Second", "Friends", "Report",
}  # fmt: skip


@pytest.mark.parametrize(("english", "hindi", "apart"), CAME_SO)
def test_an_answer_that_came_so_is_refused(english, hindi, apart):
    given = from_english(words_of("hi")["svaram"], KOTI)
    assert a_name_apart(hindi, english, KOTI) == apart and _fault_of(hindi, english, "hi", given, KOTI) == "a name"


@pytest.mark.parametrize(("book", "english", "wrong", "right", "apart"), NOT_IN_THE_MEASURE)
def test_so_is_one_with_a_name_that_was_not_in_the_measure(book, english, wrong, right, apart):
    assert a_name_apart(wrong, english, book) == apart and a_name_apart(right, english, book) is None


@pytest.mark.parametrize("key", list(BOOKS))
def test_every_name_of_every_book_may_stand_beside_every_other(key):
    """By every row, and not by those that were seen to go wrong."""
    names = [name for name in load_names(names_file(BOOKS[key])) if "hi" in name.spelled]
    assert len(names) > 8
    for one, other in zip(names, [*names[1:], names[0]]):
        english, hindi = f"{one.spelled['en']} {other.spelled['en']} came.", f"{one.spelled['hi']} {other.spelled['hi']} आए।"
        assert a_name_apart(hindi, english, BOOKS[key]) is None, english
        assert a_name_apart(f"{one.spelled['hi']} ने {other.spelled['hi']} को देखा।", english, BOOKS[key]), english
        assert a_name_apart(f"{one.spelled['hi']} ने {other.spelled['hi']} को देखा।", f"{one.spelled['en']} saw {other.spelled['en']}.", BOOKS[key]) is None, "two people are two"


@pytest.mark.parametrize("key", list(BOOKS))
def test_no_name_of_an_english_line_is_without_a_row(key):
    """A word with a capital inside a sentence is a name with a row, or one of those that have none, or stands above among those that are nobody's."""
    book = BOOKS[key]
    rows = {word for name in load_names(names_file(book)) for word in name.spelled["en"].split()} | {word for name in NO_ROW[key] for word in name.split()}
    left = set()
    for night in (night for night in book.nights if text_file("hi", folder=book.folder, night=night).exists()):
        hindi = lines_in("hi", night=night, book=book)
        for number, line in lines_in("en", night=night, book=book).items():
            left |= {word for word in re.findall(r"(?<=[a-z,;] )[A-Z][a-z]+", line) if number in hindi and word not in rows and word.removesuffix("s") not in rows}
    assert left - OF_NO_NAME == set()


@pytest.mark.parametrize("key", list(BOOKS))
def test_those_without_a_row_stand_in_the_hindi_text_as_they_are_written_here(key):
    book = BOOKS[key]
    text = [line for night in book.nights if text_file("hi", folder=book.folder, night=night).exists() for line in lines_in("hi", night=night, book=book).values()]
    assert [hindi for hindi in NO_ROW[key].values() if not any(finds(SimpleNamespace(spelled={"hi": hindi}), "hi").search(line) for line in text)] == []


@pytest.mark.parametrize("language", ["en", "kn"])
def test_no_answer_in_english_or_kannada_passes_through_it(monkeypatch, language):
    """An answer in English is never put into another language at all; one in Kannada is looked at as it always was."""
    monkeypatch.setattr(into_language, "a_name_apart", lambda *_: pytest.fail("this one reads Hindi alone"))
    english, kannada = "Deyi Baiditi came.", "ದೇಯಿ ಬೈದಿತಿ ಬಂದಳು."
    given = from_english(words_of("kn")["svaram"], KOTI)
    text = english if language == "en" else kannada
    assert _fault_of(text, english, language, given, KOTI) is None


async def test_what_is_refused_twice_is_not_shown_and_nothing_new_is_asked_of_the_model():
    english, hindi, _ = CAME_SO[1]
    asked = []

    async def write(messages):
        asked.append(messages)
        return hindi

    async def check(state, questions):
        pytest.fail("no check is paid for one that code refuses")

    assert await put_into(english, "hi", from_english(words_of("hi")["svaram"], KOTI), "", write, check, book=KOTI) is None
    assert len(asked) == 2 and asked[0] == asked[1] and "Deyi Baiditi" not in asked[0][0]["content"] and "Deyi = देई, " in asked[0][0]["content"]
