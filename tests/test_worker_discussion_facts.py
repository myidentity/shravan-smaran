"""A remark: into English, the three checks, when Svaram may put a fact right, and the words it does it with."""

import asyncio

import pytest

from tests.made_night import LINES
from tests.stand_in import refused
from tests.worker_discussion_kit import here_with
from tests.worker_discussion_sarvam import FACT, HARMLESS, HID, Sarvam
from tests.worker_stand_ins import ANNA, now, play, purse_in, spend_everything
from worker.asking import OutOfMoney
from worker.discussion.facts import Facts
from worker.discussion.requests import Requests
from worker.handover import FACT as A_FACT
from worker.handover import REMARK, Said

BOTH = ("en", "kn")
THIS_WAY = "The book has it this way:"


@pytest.fixture
def facts(tmp_path, made_night):
    def facts(sarvam, purse=None):
        return Facts(Requests(sarvam, purse or purse_in(tmp_path)), made_night)

    return facts


def settles(facts, sarvam, remark=HID, **here):
    """The line with which Svaram may put this remark right, or None."""
    one = facts(sarvam)
    return play(one.what_settles(here_with(one.night, **here), remark))


def test_a_fact_that_is_wrong_is_settled_by_the_books_line(facts):
    assert settles(facts, Sarvam()) == 5


@pytest.mark.parametrize(
    "scores",
    [
        {"claim": 0.49}, {"read": 0.89}, {"whole": 0.89}, {"right": 0.31}, {"line": 10},
        {"sure": 0.2, "none": 0.21},
    ],
)
def test_each_of_the_checks_alone_keeps_svaram_silent(facts, scores):
    assert settles(facts, Sarvam(**scores)) is None


def test_at_the_bars_themselves_it_is_put_right(facts):
    assert settles(facts, Sarvam(claim=0.5, read=0.9, whole=0.9, right=0.3, line=9, sure=0.21, none=0.2)) == 9


EARLIER = (Said(1, ANNA, REMARK, HID), Said(2, None, A_FACT, "The book has it as under the mat.\nHe hid it.", 5, 1))


def test_a_mistake_that_was_put_right_already_is_not_put_right_again(facts):
    sarvam = Sarvam(before=0.5)
    assert settles(facts, sarvam, said=EARLIER) is None
    asked = sarvam.asked("read")[0]["questions"]["before_0"]
    assert asked["instructions"] == (
        f'A friend said: "{HID}" and was told: "The book has it as under the mat." Does "{HID}" have that very same fact wrong again?'
    )
    assert settles(facts, Sarvam(before=0.49), said=EARLIER) == 5


@pytest.mark.parametrize("name", ["claim", "read", "whole"])
@pytest.mark.parametrize("wrong", [refused(429), refused(500), ValueError("x"), 4.1])
def test_a_check_that_is_refused_failed_or_silent_keeps_svaram_silent(facts, name, wrong):
    assert settles(facts, Sarvam(goes_wrong={name: wrong})) is None


def test_the_three_checks_are_asked_at_the_same_moment(facts):
    sarvam = Sarvam(goes_wrong={name: 1.0 for name in ("claim", "read", "whole")})
    one = facts(sarvam)

    async def walk():
        began = now()
        await one.what_settles(here_with(one.night), HID)
        return now() - began

    assert play(walk()) == pytest.approx(1.0) and len(sarvam.asked_to_check) == 3


def test_only_the_checks_see_a_line_after_the_discussions(facts):
    sarvam = Sarvam()
    one = facts(sarvam)
    play(one.what_settles(here_with(one.night), HID))
    play(one.words(here_with(one.night), HID, 5, BOTH))
    play(one.into_english(here_with(one.night), "ಹೌದು, ಸರಿ.", "kn"))
    later = [LINES["en"][number] for number in range(10, 14)]
    for name, request in sarvam.asked_to_check + sarvam.asked_to_write:
        assert any(line in repr(request) for line in later) == (name == "whole"), name
    assert "009\tThe well filled to the brim." in sarvam.asked("read")[0]["state"]


def test_the_money_that_is_out_is_told(facts, tmp_path):
    one = facts(Sarvam(), spend_everything(tmp_path))
    with pytest.raises(OutOfMoney):
        play(one.what_settles(here_with(one.night), HID))


def test_a_night_too_long_for_one_choice_is_asked_about_in_stretches(facts, made_night, monkeypatch):
    monkeypatch.setattr("worker.discussion.told.MOST_CHOICES", 8)
    sarvam = Sarvam(line=9)
    assert settles(facts, sarvam) == 9
    questions = sarvam.asked("whole")[0]["questions"]
    numbers = [list(question["criteria"]) for name, question in questions.items() if name.startswith("line")]
    assert numbers == [[f"{n:03d}" for n in range(1, 8)] + ["none"], [f"{n:03d}" for n in range(8, 14)] + ["none"]]


# Into English.


def test_english_stays_as_it_was_heard_but_for_a_misheard_name(facts):
    sarvam = Sarvam()
    one = facts(sarvam)
    assert play(one.into_english(here_with(one.night), "Sham hid it.", "en")) == "Shyam hid it."
    assert sarvam.asked_to_write == []


def test_another_language_is_put_into_english(facts):
    sarvam = Sarvam(english={"ಅವನು ಬಚ್ಚಿಟ್ಟ.": "Siam hid it."})
    one = facts(sarvam)
    assert play(one.into_english(here_with(one.night), "ಅವನು ಬಚ್ಚಿಟ್ಟ.", "kn")) == "Shyam hid it."
    asked = sarvam.asked("english")[0]["messages"][0]["content"]
    assert "aloud in Kannada" in asked and "Shyam, Bayo" in asked and asked.endswith("What was said: ಅವನು ಬಚ್ಚಿಟ್ಟ.\n")


def test_the_instruction_is_no_english_of_what_was_said(facts):
    """A model has given the names of the story back, and what was said behind them. It would stand on a card."""
    echo = 'Who is who in the story they have heard: "I" in the lines is Shyam. Her, to help, daughter, was there not?'
    one = facts(Sarvam(english={"ಮಗಳು ಇರಲಿಲ್ವಾ?": echo}))
    with pytest.raises(LookupError):
        play(one.into_english(here_with(one.night), "ಮಗಳು ಇರಲಿಲ್ವಾ?", "kn"))


def test_what_did_not_come_in_english_is_asked_for_once_more_and_then_given_up(facts):
    sarvam = Sarvam(english={"ಹೌದು": "ಹೌದು"})
    one = facts(sarvam)
    with pytest.raises(LookupError):
        play(one.into_english(here_with(one.night), "ಹೌದು", "kn"))
    assert len(sarvam.asked("english")) == 2


# The words.


def words(facts, sarvam, **here):
    one = facts(sarvam)
    return play(one.words(here_with(one.night, **here), HID, 5, BOTH))


def test_the_fact_and_the_first_other_sentence_that_holds_are_said(facts):
    said = words(facts, Sarvam())
    assert said.kind == "fact" and said.line == 5
    assert said.texts["en"] == "The book has it as under the mat. Shyam found a brass key."  # the second begins with "That"
    assert said.texts["kn"] == "ಪುಸ್ತಕದಲ್ಲಿ ಅದು ಚಾಪೆಯ ಕೆಳಗೆ ಇತ್ತು. ಶ್ಯಾಮನಿಗೆ ಹಿತ್ತಾಳೆಯ ಕೀಲಿ ಸಿಕ್ಕಿತು."
    assert said.quotes == {code: LINES[code][5] for code in BOTH}
    assert said.english == "The book has it as under the mat.\nShyam found a brass key."
    assert said.spoken("en") == said.texts["en"]


def test_two_sentences_that_were_written_without_a_stop_do_not_run_into_one(facts):
    said = words(facts, Sarvam(facts=[FACT.replace(".", "")]))
    assert said.texts["en"] == "The book has it as under the mat. Shyam found a brass key."
    assert said.texts["kn"] == "ಪುಸ್ತಕದಲ್ಲಿ ಅದು ಚಾಪೆಯ ಕೆಳಗೆ ಇತ್ತು. ಶ್ಯಾಮನಿಗೆ ಹಿತ್ತಾಳೆಯ ಕೀಲಿ ಸಿಕ್ಕಿತು."


def test_what_the_fact_is_written_from(facts):
    sarvam = Sarvam()
    words(facts, sarvam)
    asked = sarvam.asked("fact")[0]["messages"][0]["content"]
    assert "each in these languages: en (English), kn (Kannada)." in asked
    assert 'begins in English with "The book has it as", in Kannada with "ಪುಸ್ತಕದಲ್ಲಿ", and gives' in asked
    assert f'What was said: "{HID}"\nThe line of the book that settles it: 005\tHe hid it under the mat.\n' in asked


@pytest.mark.parametrize("scores", [{"so": 0.49}])
@pytest.mark.parametrize("more", [{}, {"goes_wrong": {"so": refused(500)}}, {"goes_wrong": {"so": 5.0}}])
def test_a_sentence_that_does_not_hold_leaves_the_books_line_alone(facts, scores, more):
    said = words(facts, Sarvam(**scores, **more))
    assert said.texts == {"en": THIS_WAY, "kn": "ಪುಸ್ತಕದಲ್ಲಿ ಅದು ಹೀಗಿದೆ:"} and said.quotes["en"] == LINES["en"][5]
    assert said.spoken("en") == said.english == f"{THIS_WAY} He hid it under the mat."
    assert said.spoken("kn") == f"ಪುಸ್ತಕದಲ್ಲಿ ಅದು ಹೀಗಿದೆ: {LINES['kn'][5]}"


def test_a_second_sentence_about_something_else_is_left_out(facts):
    assert words(facts, Sarvam(same=0.49)).texts["en"] == "The book has it as under the mat."


@pytest.mark.parametrize(
    "faulty",
    [
        FACT.replace("2\tkn\tಅದು ರಾತ್ರಿ.\n", ""),
        FACT.replace("ಅದು ಚಾಪೆಯ ಕೆಳಗೆ", "ಅದು mat ಕೆಳಗೆ"),
        FACT.replace("Shyam found a brass key.", "Your mother found a brass key."),
    ],
)
def test_a_text_with_a_fault_is_asked_for_once_more_and_then_the_books_line_stands_alone(facts, faulty):
    mended = Sarvam(facts=[faulty, FACT])
    assert words(facts, mended).texts["en"].startswith("The book has it as") and len(mended.asked("fact")) == 2
    sarvam = Sarvam(facts=[faulty, faulty, FACT])
    assert words(facts, sarvam).texts["en"] == THIS_WAY and len(sarvam.asked("fact")) == 2


def test_an_opening_that_is_missing_in_one_language_leaves_the_books_line_alone(facts):
    assert words(facts, Sarvam(facts=[FACT.replace("ಪುಸ್ತಕದಲ್ಲಿ ಅದು", "ಅದು")] * 2)).texts["en"] == THIS_WAY


def test_a_text_that_does_not_come_leaves_the_books_line_alone(facts):
    assert words(facts, Sarvam(goes_wrong={"fact": refused(500)})).texts["en"] == THIS_WAY


def test_a_harmless_remark_is_not_put_right(facts):
    assert settles(facts, Sarvam(of={"I liked": HARMLESS}), "I liked the well.") is None


def test_requests_that_are_under_way_can_be_ended(facts):
    sarvam = Sarvam(goes_wrong={"claim": 3.0})
    one = facts(sarvam)

    async def walk():
        asking = asyncio.create_task(one.what_settles(here_with(one.night), HID))
        await asyncio.sleep(0.5)
        await one.requests.close()
        await asyncio.wait({asking})

    play(walk())
