import pytest

from book.languages import LANGUAGES, foreign_letter

KANNADA = "ಶ್ರವಣ ಸ್ಮರಣ. ಕೇಳಿ, ನೆನಪಿಡಿ."
MARATHI = "श्रवण स्मरण. ऐका, लक्षात ठेवा."


def test_the_eight_languages_and_no_other():
    assert sorted(LANGUAGES) == ["bn", "en", "gu", "hi", "kn", "mr", "ta", "te"]


def test_a_language_passes_its_own_script():
    assert foreign_letter(KANNADA, LANGUAGES["kn"]) is None
    assert foreign_letter(MARATHI, LANGUAGES["mr"]) is None
    assert foreign_letter(MARATHI, LANGUAGES["hi"]) is None


def test_a_letter_of_another_indian_script_is_found():
    assert foreign_letter(MARATHI, LANGUAGES["kn"]) == "श"
    assert foreign_letter(KANNADA + " क", LANGUAGES["kn"]) == "क"
    assert foreign_letter(KANNADA, LANGUAGES["te"]) == "ಶ"


def test_latin_digits_punctuation_and_the_danda_pass():
    assert foreign_letter("ಶ್ಯಾಮ್ 42, (Shyam)! ॥ ಅಮ್ಮ । ?", LANGUAGES["kn"]) is None


@pytest.mark.parametrize("letter", ["क", "ಕ", "க", "క", "ক", "ક", "ਕ", "ക", "କ"])
def test_english_refuses_every_letter_of_an_indian_script(letter):
    assert foreign_letter("Listen, " + letter, LANGUAGES["en"]) == letter


def test_english_passes_english():
    assert foreign_letter("Shravan Smaran. Listen, remember. 42!", LANGUAGES["en"]) is None


def test_bengali_refuses_the_two_letters_that_only_assamese_has():
    assert foreign_letter("ৱটসাবিত্রী", LANGUAGES["bn"]) == "ৱ"
    assert foreign_letter("মাহাৰ", LANGUAGES["bn"]) == "ৰ"
    assert foreign_letter("বটসাবিত্রী", LANGUAGES["bn"]) is None


def test_a_letter_of_any_other_script_is_found():
    """An answer once held Arabic letters in the middle of a Bengali word."""
    assert foreign_letter("নাসواری টানা", LANGUAGES["bn"]) == "و"
    assert foreign_letter("Listen, привет", LANGUAGES["en"]) == "п"
    assert foreign_letter("ಕೇಳಿ 你好", LANGUAGES["kn"]) == "你"
    assert foreign_letter("‘naïve’ — “café” … ½", LANGUAGES["en"]) is None
    assert foreign_letter("ಮಾಂಗ್\u200cಗೆ", LANGUAGES["kn"]) is None
