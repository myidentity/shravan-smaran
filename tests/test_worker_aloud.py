"""What somebody says aloud in a talk, put into another's language: what the model is asked, what code sees wrong with it, and the two tries inside its few seconds, with a
made-up Sarvam that is late, silent, too busy and wrong. Nothing is paid. The Kannada is read by no reader."""

import json
import logging
from hashlib import sha256

import httpx
import pytest

from book.names import load_names
from tests.stand_in import refused, written
from tests.worker_stand_ins import Sarvam, now, play, purse_in, same, spend_everything
from worker.aloud import FROM_KANNADA, TRIES, asked_to_put_across, asked_whether_same, fault_of, names_met, put_across, words_of_things
from worker.aloud import SAID as SAID_TO_OTHERS
from worker.discussion.requests import Requests

NAMES = [name for name in load_names() if name.spelled["en"] in ("Shyam", "Savitri", "Bhau")]
FRIENDS = ("Arjun", "ಶಾರದಾ")
WORDS = [["banyan", "ಆಲದ ಮರ", "ಆಲದ|ವಟ"], ["vow", "ವ್ರತ", "ವ್ರತ"]]
SAID, CAME = "ನನ್ನ ಅಜ್ಜಿ ಶ್ಯಾಮನ ಕಥೆ ಹೇಳ್ತಿದ್ರು.", "My grandmother used to tell Shyam's story."
WITHOUT_THE_NAME = "My grandmother used to tell his story."
SECONDS = 6.0


def task(said, source, target, names=NAMES, friends=FRIENDS):
    return asked_to_put_across(said, source, target, names, friends, WORDS)[0]["content"]


# What the model is asked.


@pytest.mark.parametrize(("source", "target", "said"), [("en", "kn", "I liked it."), ("kn", "en", "ನನಗೆ ಇಷ್ಟ ಆಯ್ತು.")])
def test_what_was_said_goes_last_and_alone_after_examples_that_go_the_same_way(source, target, said):
    system, *examples, last = asked_to_put_across(said, source, target, NAMES, FRIENDS, WORDS)
    assert system["role"] == "system" and last == {"role": "user", "content": said}
    assert examples and [one["role"] for one in examples] == ["user", "assistant"] * (len(examples) // 2)
    assert "Kannada" in system["content"] and "English" in system["content"]


@pytest.mark.parametrize(("source", "target"), [("en", "kn"), ("kn", "en"), ("kn", "te")])
def test_it_stays_the_speakers_own_and_is_known_to_be_written_down_by_a_machine(source, target):
    said = " ".join(task("x", source, target).split())
    assert '"I" stays "I"' in said and '"you" stays "you"' in said and "put right" in said and "even where it is wrong" in said and "a machine wrote it down" in said


def test_into_kannada_it_is_word_for_word_what_was_measured():
    """The other direction has a wording of its own. Whoever changes a letter of this one measures it anew (`tests/aloud.py`), and then changes this."""
    asked = asked_to_put_across("Arjun, the banyan!", "en", "kn", NAMES, FRIENDS, WORDS)
    assert sha256(json.dumps(asked, ensure_ascii=False).encode()).hexdigest() == "7c1c63c6144d4c1e4b253c4cc4e197cd979edf97be74cb0ac42c251c0a54b6cc"
    assert FROM_KANNADA.split("{")[0] in task("x", "kn", "en") and SAID_TO_OTHERS.split("{")[0] in task("x", "kn", "te")


def test_every_name_that_the_talk_has_met_is_given_in_both_spellings_also_one_that_was_not_said():
    assert "ಶ್ಯಾಮ್ = Shyam" in task("ಹೌದು", "kn", "en") and "ಸಾವಿತ್ರಿ = Savitri" in task("ಹೌದು", "kn", "en")
    assert "Shyam = ಶ್ಯಾಮ್" in task("Yes", "en", "kn")
    assert "Bayo" not in task("ಬಯೋ", "kn", "en"), "one that the talk has not met is told to nobody"


def test_the_clubs_first_names_are_given_as_they_were_typed():
    assert "First names of the friends in this talk: Arjun, ಶಾರದಾ." in task("x", "en", "kn")
    assert "First names" not in task("x", "en", "kn", friends=("", " "))


def test_the_books_words_are_given_where_they_were_said():
    assert "banyan = ಆಲದ ಮರ" in task("The banyan!", "en", "kn") and "banyan" not in task("Yes", "en", "kn")
    assert "ಆಲದ ಮರ = banyan" in task("ಆಲದ ಮರ!", "kn", "en")


def test_only_the_names_of_things_are_handed_over_and_no_verb_or_cry(made_night):
    """Measured: a verb as the words file has it, "be ashamed", stood in the line as it was, and "poor thing" became a sin."""
    things = words_of_things(made_night, "kn", "en")
    assert things == words_of_things(made_night, "en", "kn") and "ಆಲದ ಮರ" in [theirs for _, theirs, _ in things]
    for cry in ("ಅಯ್ಯೋ ಪಾಪ!", "ನನಗೆ ನಾಚಿಕೆ ಆಯ್ತು.", "ಮರ ಸುತ್ತು.", "ಹಾಲು ಕೊಡು."):
        assert "In the book" not in asked_to_put_across(cry, "kn", "en", NAMES, FRIENDS, things)[0]["content"]
    assert words_of_things(made_night, "kn", "te") == []


def test_nobodys_own_language_is_asked_for():
    with pytest.raises(ValueError):
        asked_to_put_across("x", "en", "en", NAMES, FRIENDS, WORDS)


def test_the_check_names_both_languages_and_holds_both_texts():
    state, questions = asked_whether_same(SAID, CAME, "kn", "en", NAMES, FRIENDS)
    whole = state + questions["same"]["instructions"]
    assert SAID in whole and CAME in whole and "Kannada" in whole and "English" in whole and set(questions) == {"same"}


def test_a_talk_is_given_the_people_and_places_as_far_as_it_has_come(made_night):
    met = {name.spelled["en"] for name in names_met(made_night, made_night.first)}
    assert "Shyam" in met and "Mang" not in met


# What code sees wrong with it.


def into_english(came, said=SAID):
    return fault_of(came, said, "kn", "en", NAMES, FRIENDS)


def into_kannada(came, said):
    return fault_of(came, said, "en", "kn", NAMES, FRIENDS)


@pytest.mark.parametrize(
    ("said", "came"),
    [
        (SAID, CAME),
        ("ಹೌದು", "Yes"),
        ("ನಾನು office ಇಂದ ಬಂದೆ.", "I came from the office."),
        ("OK", "OK"),
        ("ಶಾರದಾ, ನೀವು ಬನ್ನಿ.", "ಶಾರದಾ, you come."),
        ("ಶಾಮ ತುಂಬಾ ಒಳ್ಳೆಯವನು.", "Shyam is very good."),  # misheard, and put right
        ("ಹತ್ತೂವರೆಗೆ ಬನ್ನಿ.", "Come at 10:30."),
        ("ಮನಸ್ಸಿಗೆ ಆರಾಮ ಆಯ್ತು.", "My heart felt light."),
        ("ಶ್ಯಾಮ್, ಭೌ!", "Shyam, Bhau!"),
    ],
)
def test_a_line_that_came_right_into_english_passes(said, came):
    assert into_english(came, said) is None


@pytest.mark.parametrize(
    ("said", "came"),
    [
        ("My grandmother did that too.", "ನನ್ನ ಅಜ್ಜಿಯೂ ಹಾಗೇ ಮಾಡ್ತಿದ್ರು."),
        ("Arjun, did you hear that?", "Arjun, ನೀನು ಅದನ್ನ ಕೇಳಿದ್ಯಾ?"),
        ("Arjun, did you hear that?", "ಅರ್ಜುನ್, ನೀನು ಅದನ್ನ ಕೇಳಿದ್ಯಾ?"),
        ("Arjun?", "Arjun?"),
        ("Shyam's mother was ill.", "ಶ್ಯಾಮನ ತಾಯಿಗೆ ಹುಷಾರಿರಲಿಲ್ಲ."),
        ("Same!", "ನನಗೂ ಹಾಗೇ!"),
    ],
)
def test_and_so_does_one_into_kannada(said, came):
    assert into_kannada(came, said) is None


@pytest.mark.parametrize(
    ("came", "fault"),
    [
        ("", "nothing"), (" \n ", "nothing"), (None, "nothing"),
        (SAID, "another script"), ("ನನ್ನ grandmother used to tell Shyam's story.", "another script"),
        ("English: My grandmother used to tell Shyam's story.", "a heading"), (f"{CAME}\n\nShe loved it.", "a heading"),
        (f'"{CAME}"', "quotation marks"), (f"“{CAME}”", "quotation marks"),
        (WITHOUT_THE_NAME, "names"), ("My grandmother used to tell Sam's story.", "names"), ("My grandmother used to tell Shyama's story.", "names"),
        ("Shyam: what she said, as she would say it herself.", "a heading"),
        ("Shyam, what she said, as she would say it herself.", "the task"),
        (CAME * 4, "too long"),
    ],
)  # fmt: skip
def test_what_is_wrong_with_a_line_into_english(came, fault):
    assert into_english(came) == fault


@pytest.mark.parametrize(
    ("said", "came", "fault"),
    [
        ("My grandmother walked too.", "My grandmother walked too.", "another script"),
        ("My grandmother walked too.", "ನನ್ನ grandmother ಕೂಡ ನಡೀತಿದ್ರು.", "another script"),
        ("I know.", "ನನಗೆ ಗೊತ್ತು, Arjuna.", "another script"),
        ("Shyam was shy.", "ಅವನು ನಾಚಿಕೊಂಡಿದ್ದ.", "names"),
        ("Shyam was shy.", "ಶಾಮ ನಾಚಿಕೊಂಡಿದ್ದ.", "names"),
        ("Shyam was shy.", "1, 2, 3.", "not put into it"),
    ],
)
def test_what_is_wrong_with_a_line_into_kannada(said, came, fault):
    assert into_kannada(came, said) == fault


def test_a_name_that_the_talk_has_not_met_is_not_looked_for():
    assert into_english("My uncle came.", "ಬಯೋ ಬಂದ.") is None


# The tries, and the time.


@pytest.fixture
def line(tmp_path):
    def run(sarvam, said=SAID, checked=False, seconds=SECONDS, purse=None):
        async def whole():
            began = now()
            requests = Requests(sarvam, purse or purse_in(tmp_path))
            came = await put_across(said, "kn", "en", NAMES, FRIENDS, began + seconds, requests, WORDS, checked)
            took = now() - began
            await requests.end()
            return came, took

        return play(whole())

    return run


def test_the_line_comes_in_one_request_and_nobody_checks_it(line):
    sarvam = Sarvam(writings=[written(CAME)])
    assert line(sarvam)[0] == CAME
    (request,) = sarvam.asked_to_write
    assert request["messages"] == asked_to_put_across(SAID, "kn", "en", NAMES, FRIENDS, WORDS) and sarvam.asked_to_check == []
    assert (request["model"], request["temperature"], request["reasoning_effort"]) == ("sarvam-105b-conversations", 0.2, None)


WRONG = {
    "the look": written(WITHOUT_THE_NAME), "cut off": written(CAME[:9], finish="length"), "too many": refused(429), "a refusal": refused(400), "a fault": refused(500),
    "no connection": httpx.ConnectError("zibbledorf"), "the time": (5.0, written(CAME)),
}  # fmt: skip


@pytest.mark.parametrize("wrong", WRONG.values(), ids=WRONG)
def test_whatever_is_wrong_with_the_first_there_is_one_more_request(line, wrong):
    sarvam = Sarvam(writings=[wrong, written(CAME)])
    assert line(sarvam)[0] == CAME and len(sarvam.asked_to_write) == TRIES


@pytest.mark.parametrize("wrong", WRONG.values(), ids=WRONG)
def test_and_never_a_third(line, wrong):
    sarvam = Sarvam(writings=[wrong, wrong, written(CAME)])
    came, took = line(sarvam)
    assert came is None and len(sarvam.asked_to_write) == TRIES and took < SECONDS


def test_the_time_is_over_for_both_at_the_same_moment(line):
    sarvam = Sarvam(writings=[(1.5, written(WITHOUT_THE_NAME)), (1.5, written(CAME))])
    came, took = line(sarvam, seconds=2.0)
    assert came is None and took == pytest.approx(2.0, abs=0.05)
    assert line(Sarvam(writings=[(1.5, written(WITHOUT_THE_NAME)), (0.3, written(CAME))]), seconds=2.0)[0] == CAME, "its pair: the same, ready in time"


def test_when_the_time_is_over_nothing_is_asked(line):
    sarvam = Sarvam()
    assert line(sarvam, seconds=0.0)[0] is None and sarvam.asked_to_write == []


def test_with_the_check_a_line_is_shown_that_says_the_same(line):
    sarvam = Sarvam(writings=[written(CAME)], checks=[same(0.9)])
    assert line(sarvam, checked=True)[0] == CAME
    (request,) = sarvam.asked_to_check
    assert (request["state"], request["questions"]) == asked_whether_same(SAID, CAME, "kn", "en", NAMES, FRIENDS)


@pytest.mark.parametrize("problem", [same(0.1), refused(429), (3.0, same(0.9))], ids=["no", "too many", "the time"])
def test_and_one_that_was_not_found_the_same_is_written_once_more_and_no_more(line, problem):
    other = "My grandmother would tell Shyam's story."
    sarvam = Sarvam(writings=[written(CAME), written(other)], checks=[problem, same(0.9)])
    assert line(sarvam, checked=True)[0] == other
    sarvam = Sarvam(writings=[written(CAME), written(other), written(CAME)], checks=[problem, problem])
    assert line(sarvam, checked=True)[0] is None and (len(sarvam.asked_to_write), len(sarvam.asked_to_check)) == (TRIES, TRIES)


def test_a_line_that_cannot_be_paid_is_dropped_and_raises_nothing(line, tmp_path):
    sarvam = Sarvam()
    assert line(sarvam, purse=spend_everything(tmp_path))[0] is None and sarvam.asked_to_write == []


def test_no_word_of_it_stands_in_the_log(line, caplog):
    caplog.set_level(logging.DEBUG)
    line(Sarvam(writings=[written(WITHOUT_THE_NAME), httpx.ReadError("zibbledorf")]))
    assert "names" in caplog.text and not any(word in caplog.text for word in ("grandmother", "ಅಜ್ಜಿ", "zibbledorf"))
