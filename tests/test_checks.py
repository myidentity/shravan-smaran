import pytest

from book.checks import fault_in, looks_respelled
from book.names import Name

SHYAM = Name({"mr": "श्याम", "en": "Shyam", "kn": "ಶ್ಯಾಮ", "hi": "श्याम"}, stands_as=("श्याम",))
LINES = {
    2: "आश्रमातील प्रार्थना झाली.",
    14: "वारा मात्र स्वस्थ नव्हता.",
    57: "श्याम म्हणाला.",
    269: "मी रडू लागलो.",
    309: "श्याम!",
}


def fault(number, text, language):
    return fault_in(number, text, language, LINES, [SHYAM])


def test_a_right_line_has_no_fault():
    assert fault(2, "The prayer in the ashram was over.", "en") is None
    assert fault(2, "ಆಶ್ರಮದ ಪ್ರಾರ್ಥನೆ ಮುಗಿಯಿತು.", "kn") is None
    assert fault(269, "मैं रोने लगा।", "hi") is None


def test_an_empty_line_is_refused():
    assert "empty" in fault(2, "  ", "kn")


@pytest.mark.parametrize("text", ["ಆಶ್ರಮದ प्रार्थना ಮುಗಿಯಿತು.", "ಆಶ್ರಮದ prayer ಮುಗಿಯಿತು."])
def test_a_letter_of_another_script_is_refused(text):
    assert "script" in fault(2, text, "kn")


def test_marathi_letters_in_the_english_are_refused():
    assert "script" in fault(2, "The प्रार्थना was over.", "en")


def test_a_line_with_no_letter_of_the_language_is_refused():
    assert fault(2, "...", "kn") is not None


def test_marathi_only_spelled_in_kannada_letters_is_refused():
    assert looks_respelled("ವಾರಾ ಮಾತ್ರ ಸ್ವಸ್ಥ ನವ್ಹತಾ.", LINES[14], "kn")
    assert "Marathi" in fault(14, "ವಾರಾ ಮಾತ್ರ ಸ್ವಸ್ಥ ನವ್ಹತಾ.", "kn")
    assert fault(14, "ಗಾಳಿ ಮಾತ್ರ ಸುಮ್ಮನಿರಲಿಲ್ಲ.", "kn") is None


def test_marathi_only_spelled_in_telugu_and_tamil_letters_is_refused():
    assert looks_respelled("వారా మాత్ర స్వస్థ నవ్హతా.", LINES[14], "te")
    assert looks_respelled("வாரா மாத்ர ஸ்வஸ்த நவ்ஹதா.", LINES[14], "ta")


def test_a_near_copy_or_an_everyday_marathi_word_is_refused_in_the_near_languages():
    assert "Marathi" in fault(14, "वारा मात्र स्वस्थ नव्हता.", "hi")
    assert "Marathi" in fault(269, "मी रडू लागलो आहे.", "hi")
    assert "Marathi" in fault(269, "હું રડવા લાગ્યો આહે.", "gu")
    assert fault(14, "लेकिन हवा शांत नहीं थी।", "hi") is None


def test_a_line_that_is_only_a_name_is_not_taken_for_respelled_marathi():
    assert fault(309, "ಶ್ಯಾಮ!", "kn") is None
    assert fault(309, "श्याम!", "hi") is None


def test_a_name_spelled_otherwise_is_refused_and_the_right_spelling_is_said():
    assert "Shyam" in fault(57, "Sham said.", "en")


def test_a_line_whose_words_are_the_same_in_both_languages_stands_by_its_number():
    """The title, "Savitri vow", is Sanskrit in both; the check itself is not loosened for it."""
    title = {1: "सावित्री-व्रत", 2: "सावित्री-व्रत"}
    savitri = Name({"mr": "सावित्री", "kn": "ಸಾವಿತ್ರಿ"}, stands_as=("सावित्री",))
    assert fault_in(1, "ಸಾವಿತ್ರಿ ವ್ರತ", "kn", title, [savitri]) is None
    assert "Marathi" in fault_in(2, "ಸಾವಿತ್ರಿ ವ್ರತ", "kn", title, [savitri])


def test_a_letter_that_carries_two_vowel_signs_is_refused():
    """Such a letter is no letter: the page shows it with a dotted circle. ಯಾರೋೊಬ್ಬರ came so in five words of Night Two and had passed."""
    assert "vowel" in fault(2, "ಯಾರೋೊಬ್ಬರ ಪ್ರಾರ್ಥನೆ ಮುಗಿಯಿತು.", "kn")
    assert fault(2, "ಯಾರೋ ಒಬ್ಬರ ಪ್ರಾರ್ಥನೆ ಮುಗಿಯಿತು.", "kn") is None
    assert fault(2, "ಅವರ ಜ\u0ccaತ\u0cc6ಗೆ ಪ್ರಾರ್ಥನೆ ಮುಗಿಯಿತು.", "kn") is None and fault(2, "ಜ\u0cc6\u0cc2ತೆಗೆ ಪ್ರಾರ್ಥನೆ ಮುಗಿಯಿತು.", "kn") is None  # one sign, written as two
