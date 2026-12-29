"""A letter into Hindi, or out of it: what the model is asked, which words of the book and which names go along, and what code sees in what comes. The Hindi was written by the AI that builds this app
and read by no reader of it."""

import json
import re
from types import SimpleNamespace

import pytest

from book.books import FIRST
from book.languages import LANGUAGES, foreign_letter
from worker.gender import man_or_woman, with_both_ends
from worker.letter import EXAMPLES, NOT_TOLD, asked_to_put_a_letter, once_more, words_given, words_in_it
from worker.letters import TELLS, fault_of

ROADS = [("en", "hi"), ("hi", "en"), ("hi", "kn"), ("kn", "hi")]
ROWS = {  # a small words file for each of the two
    "hi": {"words": [["banyan", "बरगद", "बरगद|वट"], ["vow", "व्रत", "व्रत"], ["new moon", "अमावस्या", "अमावस"], ["no moon", "अमावस्या", "अमावस"], ["aunt", "बुआ", "बुआ"], ["sister-in-law", "भाभी", "भाभी|ननद"],
                     ["rowboat", "नाव", "नाव"]], "on_cards": [["shame", "शर्म", "शर्म"], ["fed", "दूध पिलाया", "दूध"]]},
    "kn": {"words": [["banyan", "ಆಲದ ಮರ", "ಆಲದ|ವಟ"], ["vow", "ವ್ರತ", "ವ್ರತ"], ["new moon", "ಅಮಾವಾಸ್ಯೆ", "ಅಮಾವಾಸ್ಯೆ"], ["no moon", "ಅಮಾವಾಸ್ಯೆ", "ಅಮಾವಾಸ್ಯೆ"], ["aunt", "ಅತ್ತೆ", "ಅತ್ತೆ"], ["sister-in-law", "ಅತ್ತಿಗೆ", "ಅತ್ತಿಗೆ|ನಾದಿನಿ"],
                     ["lighthouse", "ದೀಪಸ್ತಂಭ", "ದೀಪಸ್ತಂಭ"]], "on_cards": [["shame", "ನಾಚಿಕೆ", "ನಾಚಿಕೆ"]]},
}  # fmt: skip


@pytest.fixture
def night(tmp_path):
    for code, rows in ROWS.items():
        (tmp_path / f"{code}.json").write_text(json.dumps({"svaram": {"from_english": rows}}, ensure_ascii=False), encoding="utf-8")
    return SimpleNamespace(words=tmp_path, book=FIRST)


def task(text, source, target, words=(), friends=()):
    return asked_to_put_a_letter(text, source, target, words, friends)[0]["content"]


def handed(night, text, source, target):
    said = task(text, source, target, words_given(night, source, target))
    line = next((line for line in said.splitlines() if line.startswith("These are written so")), "")
    return line.removeprefix("These are written so: ").removesuffix(".").split(", ") if line else []


# What is asked


@pytest.mark.parametrize(("source", "target"), ROADS)
def test_each_of_the_four_roads_has_examples_of_its_own_in_the_letters_of_each_language(source, target):
    system, *examples, letter = asked_to_put_a_letter("x", source, target, [])
    assert f"from {LANGUAGES[source].name} into {LANGUAGES[target].name}" in system["content"] and letter["content"] == "x"
    assert len(EXAMPLES[source, target]) >= 3
    for one, same in EXAMPLES[source, target]:
        for words, code in ((one, source), (same, target)):
            assert foreign_letter(words, LANGUAGES[code]) is None and (code == "en" or not re.search("[A-Za-z]", words))


@pytest.mark.parametrize("source", ["en", "kn"])
def test_into_hindi_nobody_is_made_a_man_or_a_woman_and_no_example_does_it(source):
    assert NOT_TOLD in task("x", source, "hi")
    assert not [same for _, same in EXAMPLES[source, "hi"] if man_or_woman(same)]


@pytest.mark.parametrize(("source", "target"), [("hi", "en"), ("hi", "kn"), ("en", "kn"), ("kn", "en")])
def test_where_no_verb_tells_it_nothing_is_said_of_it(source, target):
    assert "man or a woman" not in task("x", source, target)


# The book's words


def test_into_hindi_and_out_of_it_the_books_words_go_along(night):
    assert handed(night, "We had a banyan too.", "en", "hi") == ["banyan = बरगद"]
    assert handed(night, "हमारे यहाँ भी बरगद था।", "hi", "en") == ["बरगद = banyan"]


def test_between_hindi_and_kannada_the_rows_of_the_two_are_joined_by_their_english(night):
    assert handed(night, "वहाँ एक बरगद था, और माँ का व्रत।", "hi", "kn") == ["बरगद = ಆಲದ ಮರ", "व्रत = ವ್ರತ"]
    assert handed(night, "ಅಲ್ಲಿ ಒಂದು ಆಲದ ಮರ ಇತ್ತು. ಅಮಾವಾಸ್ಯೆ.", "kn", "hi") == ["ಆಲದ ಮರ = बरगद", "ಅಮಾವಾಸ್ಯೆ = अमावस्या"], "two rows in English, one word in both: once"


def test_a_word_that_one_of_the_two_files_lacks_is_not_handed_over(night):
    assert handed(night, "नाव", "hi", "kn") == [] and handed(night, "ದೀಪಸ್ತಂಭ", "kn", "hi") == []


@pytest.mark.parametrize(("text", "source", "target"), [("ನಮ್ಮ ಅತ್ತಿಗೆ ಬಂದರು.", "kn", "hi"), ("ನನ್ನ ಅತ್ತೆ ಬಂದರು.", "kn", "hi"), ("मेरी ननद आई थीं।", "hi", "kn"), ("मेरी बुआ आई थीं।", "hi", "kn")])
def test_an_aunt_and_a_sister_in_law_are_not_joined_by_their_english(night, text, source, target):
    """Both languages tell apart what English has one word for: a husband's sister would become a brother's wife."""
    assert handed(night, text, source, target) == []


@pytest.mark.parametrize("text", ["मुझे मंच पर बोलने में शर्म आती है।", "मैंने बिल्ली को दूध पिलाया।", "इतनी थकावट थी।", "मुझे बहुत तनाव था।"])
def test_out_of_hindi_no_everyday_word_is_taken_for_one_of_the_books(night, text):
    """Neither those that only a card needs, nor a word in which one of the book's stands as a part: "थकावट" is no banyan and "तनाव" no boat."""
    assert handed(night, text, "hi", "en") == []


def test_who_vows_to_finish_it_is_not_handed_the_word_for_a_fast(night):
    assert handed(night, "She kept her vow.", "en", "hi") == ["vow = व्रत"]
    for text in ("I vow to finish it tonight!", "He vowed it.", "I vowed to come."):
        assert handed(night, text, "en", "hi") == []
        assert handed(night, text, "en", "kn") == ["vow = ವ್ರತ"], "into Kannada as it was measured"


def test_what_is_said_aloud_is_looked_through_in_the_same_way(night):
    rows = words_given(night, "hi", "kn")
    assert all(len(row) == 3 for row in rows) and words_in_it("बरगद", "hi", rows) == ["बरगद = ಆಲದ ಮರ"]


# The names


def test_names_go_as_the_names_file_has_them(night):
    assert handed(night, "Shyam was right.", "en", "hi") == ["Shyam = श्याम"] and handed(night, "श्याम सही था।", "hi", "en") == ["श्याम = Shyam"]
    assert handed(night, "श्याम सही था।", "hi", "kn") == ["श्याम = ಶ್ಯಾಮ್"] and handed(night, "ಶ್ಯಾಮನ ತಾಯಿ.", "kn", "hi") == ["ಶ್ಯಾಮ್ = श्याम"]


@pytest.mark.parametrize("text", ["बड़ा आराम मिला।", "यह मेरा धर्म है।", "उनकी एक ही मांग थी।", "उसने पानी मांगा।", "हम महाराष्ट्र के हैं।"])
def test_an_everyday_word_of_hindi_is_no_name(night, text):
    for target in ("en", "kn"):
        assert handed(night, text, "hi", target) == []


# What code sees


@pytest.mark.parametrize(("sent", "came", "source", "target"), [
    ("Shyam was shy.", "श्याम शर्मीला था।", "en", "hi"), ("Shyam was shy.", "Shyam शर्मीला था।", "en", "hi"), ("श्याम शर्मीला था।", "Shyam was shy.", "hi", "en"), ("श्याम शर्मीला था।", "ಶ್ಯಾಮ್ ನಾಚುತ್ತಿದ್ದ.", "hi", "kn"),
    ("This is my religion.", "यह मेरा धर्म है।", "en", "hi"), ("उनकी एक ही मांग थी।", "They had only one demand.", "hi", "en"), ("Mujhe yeh kahani bahut pasand hai", "I like this story very much.", "hi", "en"),
    ("My grandmother told us the Ramayana.", "मेरी दादी ने हमें रामायण सुनाई।", "en", "hi"), ("ಆರಾಮವಾಯಿತು.", "आराम मिला।", "kn", "hi"), ("❤️", "❤️", "hi", "kn"),
])  # fmt: skip
def test_a_letter_that_came_right_passes(sent, came, source, target):
    assert fault_of(came, sent, source, target, ()) is None


@pytest.mark.parametrize(("sent", "came", "source", "target", "fault"), [
    ("Shyam was shy.", "राम शर्मीला था।", "en", "hi", "names"), ("He was shy.", "श्याम शर्मीला था।", "en", "hi", "names"), ("Shyam was shy.", "Shyam sharmila tha.", "en", "hi", "not put into it"),
    ("मुझे अच्छा लगा।", "मुझे अच्छा लगा।", "hi", "kn", "not put into it"), ("मुझे अच्छा लगा।", "ನನಗೆ अच्छा ಅನಿಸಿತು. ఇది", "hi", "kn", "another script"),
    ("I cried.", "मैं रोई।", "en", "hi", TELLS), ("ನಾನು ನಾಳೆ ಬರ್ತೀನಿ.", "मैं कल आऊँगा।", "kn", "hi", TELLS), ("I cried.", NOT_TOLD, "en", "hi", "the task"),
])  # fmt: skip
def test_and_one_that_did_not_does_not(sent, came, source, target, fault):
    assert fault_of(came, sent, source, target, ()) == fault


def test_what_the_writer_says_of_herself_in_hindi_is_hers_to_say():
    assert fault_of("I cried.", "मैं रोई।", "hi", "en", ()) is None


@pytest.mark.parametrize("text", [
    "मैं रोई।", "मैं बहुत रोया", "मैं कल आऊँगी!", "कल पढ़ूंगा।", "मैं रोज़ पढ़ती हूँ।", "मैं पढ़ रहा हूं", "जब मैं छोटी थी, तब माँ गाती थीं।", "मैं नहीं कर सकता।", "मैं भी पेड़ के चक्कर लगाती थी।", "मैं वहाँ गया था और माँ भी।",
    "माँ की याद आई और मैं रो पड़ी 😢", "मैं थकी हूँ।", "मैं पढ़ते-पढ़ते सो गई", "मैं तो डर गया, आप?", "मैं 62 का हूँ/हूँ और मैंने इसे पढ़ा।", "मैं पुणे की हूँ", "मैं बस के लिए दौड़ा", "मैं तब छोटा/छोटी था",
])  # fmt: skip
def test_a_sentence_that_says_whether_the_writer_is_a_man_or_a_woman_is_seen(text):
    assert man_or_woman(text)


@pytest.mark.parametrize("text", [
    "मुझे रोना आ गया।", "कल आऊँगा/आऊँगी।", "मैं कल नहीं आ पाऊँगी / पाऊँगा।", "मैं रोया/रोई, सच में।", "कल मेरा आना नहीं होगा।", "मैंने दो बार पढ़ा।", "मेरी माँ भी ऐसी ही थीं।", "वह रोई और मैं चुप।", "श्याम गया था।", "हम भी वहाँ गए थे।",
    "मैंने कहा कि माँ आई थीं।", "मैं और मेरी माँ, हम दोनों रोए।", "मैं दुखी हूँ।", "मैं वही हूँ।", "मुझे अच्छा लगा", "जब मेरी उम्र छोटी थी", "मैं आऊँ? वह तो आ गई।", "मैं थक गया हूँ/गई हूँ।", "मैं वहीं बैठा था / बैठी थी।", "",
])  # fmt: skip
def test_one_that_does_not_is_not(text):
    assert man_or_woman(text) is None


@pytest.mark.parametrize(("came", "both"), [
    ("सुबह से सिर घूम रहा है, कल पढ़ूँगा।", "सुबह से सिर घूम रहा है, कल पढ़ूँगा/पढ़ूँगी।"), ("मैं रोज़ पढ़ती हूँ।", "मैं रोज़ पढ़ता/पढ़ती हूँ।"), ("मैं कल जा रही हूँ, रविवार को आऊंगी", "मैं कल जा रहा/रही हूँ, रविवार को आऊंगा/आऊंगी"),
    ("मैं 62 का हूँ/हूँ।", "मैं 62 का/की हूँ।"), ("कल आऊँगा/आऊँगी।", "कल आऊँगा/आऊँगी।"), ("मैं रोई।", "मैं रोई।"), ("माँ आएँगी।", "माँ आएँगी।"),
])  # fmt: skip
def test_where_only_the_end_of_a_verb_tells_it_code_writes_both(came, both):
    assert with_both_ends(came) == both


def test_a_heading_over_it_is_no_part_of_a_letter():
    """ "Hello! Here is a small message for you:" stood over one."""
    assert fault_of("Hello! Here is a small message for you:\n\nI liked it.", "मुझे अच्छा लगा।", "hi", "en", ()) == "a heading"
    assert fault_of("I liked it.\nYou?", "मुझे अच्छा लगा।\nआपको?", "hi", "en", ()) is None


def test_who_was_made_a_man_or_a_woman_is_put_once_more_with_that_said_and_any_other_fault_as_before():
    asked = asked_to_put_a_letter("I cried.", "en", "hi", [])
    more = once_more(asked, "मैं रोई।", "मैं रोई")
    assert more[: len(asked)] == asked and more[len(asked)] == {"role": "assistant", "content": "मैं रोई।"} and "मैं रोई" in more[-1]["content"] and more[-1]["role"] == "user"
