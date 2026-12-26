"""A question to Svaram in a discussion: what may be said to it, and in which words."""

import asyncio

import pytest

from tests.made_night import LINES
from tests.stand_in import refused
from tests.worker_discussion_kit import here_with
from tests.worker_discussion_sarvam import ANSWER, Sarvam
from tests.worker_stand_ins import ANNA, CHITRA, play, purse_in, spend_everything
from worker.asking import OutOfMoney
from worker.discussion.answers import Answers
from worker.discussion.requests import Requests
from worker.handover import FACT, REMARK, Said

BOTH = ("en", "kn")
EN = {
    "not_told": "The book hasn’t told us that yet.",
    "held": "We haven’t come to that yet. Shall we read on, and find out together?",
    "no_check": "I couldn’t look that up just now. Please ask me again.",
    "private": "What someone asks me alone stays between them and me.",
}
HE_HID_IT = "He hid it under the mat."


@pytest.fixture
def answers(tmp_path, made_night):
    def answers(sarvam, purse=None):
        return Answers(Requests(sarvam, purse or purse_in(tmp_path)), made_night)

    return answers


def said_to(answers, sarvam, question="Where is it?", said=(), languages=BOTH):
    one = answers(sarvam)

    async def walk():
        words = await one.answer(here_with(one.night, said), question, languages)
        await asyncio.sleep(30)
        return words

    return play(walk())


@pytest.mark.parametrize(
    "scores, kind",
    [
        ({}, "answer"),
        ({"about": "private", "about_sure": 0.5, "later": 0.9}, "private"),
        ({"about": "private", "about_sure": 0.49}, "answer"),
        ({"later": 0.4, "told": 0.39}, "held"),
        ({"later": 0.4, "told": 0.41}, "answer"),  # the lines tell it more surely
        ({"later": 0.9, "about": "view"}, "answer"),
        ({"later": 0.95, "about": "view"}, "held"),
        ({"later": 0.95, "about": "world"}, "answer"),
        ({"later": 0.95, "about": "said"}, "answer"),
        ({"told": 0.29}, "not_told"),
        ({"told": 0.0, "about": "said"}, "answer"),
        ({"told": 0.5, "tells": 0.49}, "not_told"),
        ({"told": 0.5, "adds": 0.5}, "not_told"),
        ({"told": 0.5, "gives": 0.49}, "not_told"),
        ({"told": 0.5}, "answer"),
    ],
)
def test_code_decides_in_a_fixed_order(answers, scores, kind):
    words = said_to(answers, Sarvam(**scores))
    assert words.kind == kind
    assert words.texts["en"] == EN.get(kind, HE_HID_IT) and set(words.texts) == set(BOTH)


def test_what_was_said_here_is_answered_as_it_is_written_without_a_proof_by_the_lines(answers):
    sarvam = Sarvam(about="said", told=0.5, tells=0.0)
    assert said_to(answers, sarvam).kind == "answer" and not sarvam.asked("proof")


def test_an_answer_about_the_world_that_names_somebody_of_the_story_is_proved(answers):
    names = "en\tShyam hid it.\nkn\tಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ."
    assert said_to(answers, Sarvam(about="world", tells=0.0, answers=[names])).kind == "not_told"
    assert said_to(answers, Sarvam(about="world", tells=0.0)).kind == "answer"


def test_the_proof_reads_the_english(answers):
    sarvam = Sarvam(told=0.5)
    said_to(answers, sarvam, "ಅದು ಎಲ್ಲಿದೆ?")
    asked = sarvam.asked("proof")[0]["questions"]["tells"]["instructions"]
    assert asked.startswith(f'A listener asks: "ಅದು ಎಲ್ಲಿದೆ?" and is to be told: "{HE_HID_IT}" ')


@pytest.mark.parametrize("word, kind", [("NOT_TOLD", "not_told"), ("PRIVATE", "private")])
def test_a_word_in_place_of_the_answer_is_the_apps_own_sentence(answers, word, kind):
    words = said_to(answers, Sarvam(answers=[f"en\t{word}\nkn\t{word}"]))
    assert words.kind == kind and words.texts["en"] == EN[kind] and words.texts["kn"] != EN[kind]


def test_the_private_sentence_comes_before_that_of_a_later_line(answers):
    private = "en\tPRIVATE\nkn\tPRIVATE"
    assert said_to(answers, Sarvam(later=0.9, told=0.1, answers=[private])).kind == "private"
    assert said_to(answers, Sarvam(told=0.1, answers=[private])).kind == "private"
    assert said_to(answers, Sarvam(later=0.9, told=0.1, goes_wrong={"answer": refused(500)})).kind == "held"


def test_a_row_that_is_missing_is_asked_for_once_more_and_then_it_is_a_check_that_failed(answers):
    half = f"en\t{HE_HID_IT}"
    mended = Sarvam(answers=[half, ANSWER])
    assert said_to(answers, mended).kind == "answer" and len(mended.asked("answer")) == 2
    sarvam = Sarvam(answers=[half, half, ANSWER])
    assert said_to(answers, sarvam).texts["en"] == EN["no_check"] and len(sarvam.asked("answer")) == 2


@pytest.mark.parametrize("name", ["question", "answer", "proof"])
@pytest.mark.parametrize("wrong", [refused(429), refused(500), ValueError("x")])
def test_what_is_refused_or_fails_is_said_so(answers, name, wrong):
    assert said_to(answers, Sarvam(told=0.5, goes_wrong={name: wrong})).kind == "no_check"


def test_the_money_that_is_out_is_told(answers, tmp_path):
    one = answers(Sarvam(), spend_everything(tmp_path))
    with pytest.raises(OutOfMoney):
        play(one.answer(here_with(one.night), "Where is it?", BOTH))


OURS = "en\tMy mother saw it.\nkn\tತಾಯಿ ನೋಡಿದಳು."
HERS = "en\tShyam's mother saw it.\nkn\tಶ್ಯಾಮನ ತಾಯಿ ನೋಡಿದಳು."


def test_the_mother_of_the_story_is_made_nobodys_here(answers):
    sarvam = Sarvam(answers=[OURS, HERS])
    assert said_to(answers, sarvam).texts["en"] == "Shyam's mother saw it."
    assert 'You wrote "My mother".' in sarvam.asked("answer")[1]["messages"][-1]["content"]
    assert said_to(answers, Sarvam(answers=[OURS, OURS])).kind == "not_told"


def test_a_friends_own_mother_stays_hers_when_it_is_asked_what_was_said(answers):
    said = [Said(1, ANNA, REMARK, "My mother kept this fast.")]
    told = 'en\tAnna said "my mother kept this fast".\nkn\tಅಣ್ಣಾ ತನ್ನ ತಾಯಿಯ ಬಗ್ಗೆ ಹೇಳಿದಳು.'
    sarvam = Sarvam(about="said", answers=[told])
    assert said_to(answers, sarvam, said=said).kind == "answer" and len(sarvam.asked("answer")) == 1


def test_what_the_answer_is_written_from(answers):
    said = [
        Said(1, ANNA, REMARK, "I think she knew."),
        Said(2, None, FACT, "The book has it as under the mat.\nShyam found a key.", 5, 1),
        Said(3, CHITRA, REMARK, "My mother kept this fast."),
    ]
    sarvam = Sarvam()
    said_to(answers, sarvam, said=said)
    instruction, question = sarvam.asked("answer")[0]["messages"]
    assert instruction["content"].endswith(
        "Anna: I think she knew.\nSvaram: The book has it as under the mat. Shyam found a key.\nA guest: My mother kept this fast.\n"
    )
    assert "each of these languages: en (English), kn (Kannada)." in instruction["content"]
    assert 'no brackets. Speak of "the book", never of "the lines" or "the text".' in " ".join(instruction["content"].split())
    assert question == {"role": "user", "content": "Where is it?"}
    assert LINES["en"][9] in instruction["content"] and LINES["en"][10] not in sarvam.everything_asked
    kinds = sarvam.asked("question")[0]["questions"]["about"]["criteria"]
    assert set(kinds) == {"story", "world", "book", "view", "said", "private"}


def test_the_answer_in_one_language_only_is_asked_for_and_read_so(answers):
    sarvam = Sarvam(answers=[f"en\t{HE_HID_IT}"])
    assert said_to(answers, sarvam, languages=("en",)).texts == {"en": HE_HID_IT}
