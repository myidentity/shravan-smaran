"""Shyam's mother is neither Svaram's nor the listener's. An answer that says so is written once more, and else not said."""

from pathlib import Path

import pytest

from tests.stand_in import refused, written
from tests.test_worker_judge import EN, ask_judge  # noqa: F401
from tests.worker_stand_ins import BINA, Sarvam, looks, proof
from worker.whose_mother import WORDS, calls_her_ours

WRONG = {
    "en": [
        "My mother has malaria.", "It is your mother who says it.", "He helps your dear mother.", "MY MOTHER said so.",
        "She is my own mother’s friend.", "Your mom is ill.", "He asked your Aai.", "She is my Amma.", "Our mother was ill.",
        "Shyam said, \"My mother is ill.\"", "your mummy", "My poor mum.",
    ],
    "kn": [
        "ನನ್ನ ತಾಯಿಗೆ ಮಲೇರಿಯಾ ಇತ್ತು.", "ನಿಮ್ಮ ತಾಯಿ ಹೇಳಿದರು.", "ನಮ್ಮ ಅಮ್ಮನಿಗೆ ಜ್ವರ.", "ನಿನ್ನ ಅಮ್ಮ ಕರೆದಳು.", "ನನ್ನಮ್ಮ ಹೇಳಿದಳು.",
        "ಅದು ನಿಮ್ಮಮ್ಮನ ಮಾತು.", "ನಮ್ಮವ್ವ ಬಂದಳು.", "ನನ್ನ ಪ್ರೀತಿಯ ತಾಯಿ.", "ನಿಮ್ಮ ಆಯಿ.", "ನನ್ನ ತಾಯಿಯವರು.", "ಶ್ಯಾಮ ಹೇಳಿದ, 'ನನ್ನ ತಾಯಿ'.",
    ],
    "hi": [
        "मेरी माँ को मलेरिया था।", "मेरी मां बीमार हैं।", "आपकी माँ ने कहा।", "हमारी अम्मा को बुख़ार था।", "तुम्हारी माँ ने बुलाया।", "तेरी माँ ने पुकारा।", "आपकी प्यारी माँ।", "मेरी बीमार माँ।", "आपकी माताजी आईं।",
        "मेरी माता जी।", "मेरी आई बीमार थी।", "मैं अपनी माँ के पास गया।", "आप अपनी माँ की मदद करते हैं।", "मैं उस दिन अपनी माँ के साथ था।", "मेरे माता-पिता वहाँ थे।", "हमारे माँ-बाप।", "श्याम ने कहा, 'मेरी माँ'।", "मेरी मम्मी",
    ],
}  # fmt: skip
RIGHT = {
    "en": [
        "Shyam’s mother has malaria.", "His mother asked him.", "Mother said no.", "In my telling, Shyam’s mother is ill.",
        "It is your mother tongue.", "She is like a mother to all.", "My answer: his mother.", "Your Shyam’s mother.", "",
    ],
    "kn": [
        "ಶ್ಯಾಮನ ತಾಯಿಗೆ ಮಲೇರಿಯಾ ಇತ್ತು.", "ಅವನ ತಾಯಿ ಹೇಳಿದರು.", "ಅಮ್ಮ ಹೇಳಿದಳು.", "ನಮ್ಮ ಶ್ಯಾಮನ ತಾಯಿ.", "ಅದು ನಿಮ್ಮ ತಾಯಿನುಡಿ.", "ನನ್ನ ಮಾತು ಇಷ್ಟೇ.",
        "ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಆಯಿತು.", "ನಿನ್ನೆ ಅಮ್ಮ ಬಂದಳು.",
    ],
    "hi": [
        "श्याम की माँ को मलेरिया था।", "उसकी माँ ने कहा।", "माँ ने मना किया।", "श्याम अपनी माँ के पास गया।", "वह अपनी माँ से प्यार करता है।", "यह आपकी मातृभाषा है।", "मेरी बात इतनी ही है।", "आपकी तरह माँ भी थक जाती है।",
        "मेरी बारी आई।", "आप जानते हैं श्याम अपनी माँ से प्यार करता है।", "मैं कहूँगी कि वह अपनी माँ के पास गया।", "आपकी चिट्ठी आई।", "मेरी समझ में श्याम की माँ थक गई थी।", "आपका सवाल माँ के बारे में है।", "आप श्याम की माँ के बारे में पूछ रहे हैं।", "मेरी मानें, यह व्रत है।", "",
    ],
}  # fmt: skip


@pytest.mark.parametrize(("language", "text"), [(code, text) for code, texts in WRONG.items() for text in texts])
def test_somebodys_own_mother_is_found(language, text):
    assert calls_her_ours(text, language)


@pytest.mark.parametrize(("language", "text"), [(code, text) for code, texts in RIGHT.items() for text in texts])
def test_the_mother_of_the_story_may_be_named(language, text):
    assert calls_her_ours(text, language) is None


def test_every_language_that_svaram_answers_in_is_looked_at():
    words = Path(__file__).parent.parent / "page" / "words"
    assert {file.stem for file in words.glob("*.json")} <= set(WORDS) and "hi" in WORDS


BETTER = "Shyam’s mother has malaria."


def test_such_an_answer_is_written_once_more_with_the_fault_named(ask_judge):  # noqa: F811
    sarvam = Sarvam(writings=[written("Your mother has malaria."), written(BETTER)])
    assert ask_judge(sarvam)[:2] == ("answer", BETTER)
    first, second = sarvam.asked_to_write
    assert second["messages"][: len(first["messages"])] == first["messages"]
    said, fault = second["messages"][len(first["messages"]) :]
    assert said == {"role": "assistant", "content": "Your mother has malaria."}
    assert fault["role"] == "user" and "Your mother" in fault["content"] and "in English" in fault["content"]


def test_a_second_one_like_it_is_not_said_and_nobody_asks_a_third_time(ask_judge):  # noqa: F811
    sarvam = Sarvam(writings=[written("Your mother has malaria."), written("My mother has malaria."), written(BETTER)])
    assert ask_judge(sarvam)[:2] == ("not_told", EN["not_told"])
    assert len(sarvam.asked_to_write) == 2


def test_in_kannada_too(ask_judge):  # noqa: F811
    sarvam = Sarvam(writings=[written("ನನ್ನ ತಾಯಿಗೆ ಮಲೇರಿಯಾ ಇತ್ತು."), written("ಶ್ಯಾಮನ ತಾಯಿಗೆ ಮಲೇರಿಯಾ ಇತ್ತು.")])
    assert ask_judge(sarvam, person=BINA)[:2] == ("answer", "ಶ್ಯಾಮನ ತಾಯಿಗೆ ಮಲೇರಿಯಾ ಇತ್ತು.")


def test_it_is_the_second_answer_that_is_proved(ask_judge):  # noqa: F811
    sarvam = Sarvam(checks=[looks(told=0.5), proof()], writings=[written("Your mother has malaria."), written(BETTER)])
    assert ask_judge(sarvam)[:2] == ("answer", BETTER)
    assert BETTER in sarvam.asked_to_check[1]["questions"]["tells"]["instructions"]


@pytest.mark.parametrize("second", [refused(500), written("ಮಲೇರಿಯಾ")])
def test_a_second_try_that_fails_says_nothing(ask_judge, second):  # noqa: F811
    assert ask_judge(Sarvam(writings=[written("Your mother has malaria."), second]))[0] == "no_check"


def test_an_answer_that_is_held_is_not_written_again(ask_judge):  # noqa: F811
    sarvam = Sarvam(checks=[looks(later=0.9, told=0.5)], writings=[written("Your mother has malaria.")])
    assert ask_judge(sarvam)[0] == "held" and len(sarvam.asked_to_write) == 1
