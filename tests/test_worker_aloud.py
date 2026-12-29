"""What somebody says aloud in a talk, put into another's language: what the model is asked, what code sees wrong with it, and the two tries inside its few seconds, with a
made-up Sarvam that is late, silent, too busy and wrong. Nothing is paid. The Kannada is read by no reader."""

import json
import logging
import re
from pathlib import Path

import httpx
import pytest

from book.names import load_names
from book.reading import Night
from tests.aloud import ALL, LINE
from tests.aloud_lines import CALLED, CALLED_OF_THREE
from tests.stand_in import refused, written
from tests.worker_stand_ins import Sarvam, now, play, purse_in, same, spend_everything
from worker.aloud import asked_to_put_across, asked_whether_same, fault_of, names_met, put_across
from worker.discussion.requests import Requests
from worker.letter import words_given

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


@pytest.mark.parametrize(("source", "target"), [("en", "kn"), ("kn", "en")])
def test_it_stays_the_speakers_own_and_is_known_to_be_written_down_by_a_machine(source, target):
    said = " ".join(task("x", source, target).split())
    assert '"I" stays "I"' in said and '"you" stays "you"' in said and "put right" in said and "even where it is wrong" in said and "a machine wrote it down" in said


@pytest.mark.parametrize(("source", "target", "of", "friends"), [("en", "kn", "en", CALLED), ("kn", "en", "kn", CALLED), ("en", "hi", "en-hi", CALLED_OF_THREE), ("kn", "hi", "kn-hi", CALLED_OF_THREE)])
def test_it_is_letter_for_letter_the_request_that_was_measured(source, target, of, friends):
    """`aloud_asked.json` holds one request of each direction as the measure sent it (`tests/aloud.py`): of the second run into Kannada, of the first into English, and into Hindi of the
    one after the mend. Whoever changes a word of one measures it anew, and only then puts the new one there."""
    sent, night = json.loads((Path(__file__).parent / "aloud_asked.json").read_text(encoding="utf-8"))[of], Night()
    asked = asked_to_put_across(sent["heard"], source, target, names_met(night, LINE), friends, words_given(night, source, target))
    assert asked == sent["asked"]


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


def test_the_verbs_of_the_words_file_go_along_only_where_they_were_measured(made_night):
    into_kannada, into_english = ([english for english, _, _ in words_given(made_night, *pair)] for pair in (("en", "kn"), ("kn", "en")))
    assert "banyan" in into_kannada and "ashamed" not in into_kannada
    assert into_english[: len(into_kannada)] == into_kannada and "ashamed" in into_english
    assert words_given(made_night, "kn", "te") == [], "the words file stands between English and one other language"


def test_a_cry_of_pity_is_not_handed_the_word_for_a_sin():
    """"ಅಯ್ಯೋ ಪಾಪ" is what people cry over somebody who suffers; with the words file's row for "commit sin" it came back as "Oh, commit sin."."""
    asked = asked_to_put_across("ಅಯ್ಯೋ ಪಾಪ.", "kn", "en", names_met(Night(), LINE), CALLED, words_given(Night(), "kn", "en"))
    assert "sin" not in re.findall(r"[a-z]+", asked[0]["content"].lower()) and "ಪಾಪ" not in asked[0]["content"]


@pytest.mark.parametrize(("said", "an_aunt"), [
    ("ಇದನ್ನ ಓದಿ ನಾನು ಅತ್ತೆ.", False), ("ಆ ಭಾಗ ಕೇಳಿ ನಾನೂ ಅತ್ತೆ", False), ("ಪಾಪ. ನಾನು ತುಂಬಾ ಅತ್ತೆ! ನೀವು?", False), ("ನಾವು ಅತ್ತೆವು.", False),
    ("ನನ್ನ ಅತ್ತೆ ಈ ಕಥೆ ಹೇಳ್ತಿದ್ರು.", True), ("ಅವಳು ನನ್ನ ಅತ್ತೆ.", True), ("ನಾನು ಕೇಳಿದೆ. ಅವಳು ನನ್ನ ಅತ್ತೆ.", True), ("ನಾನು ಅತ್ತೆ ಮನೆಗೆ ಹೋದೆ.", True),
])  # fmt: skip
def test_who_says_that_she_cried_is_not_handed_the_word_for_an_aunt(said, an_aunt):
    """One word is both; with the row "I read this and cried." came back as "I read this and became an aunt."."""
    asked = asked_to_put_across(said, "kn", "en", names_met(Night(), LINE), CALLED, words_given(Night(), "kn", "en"))
    assert ("ಅತ್ತೆ = aunt" in asked[0]["content"]) is an_aunt


def test_and_every_measured_line_is_asked_as_it_was(monkeypatch):
    """Of the lines of the measure one holds that word, and the ear wrote another in its place: so what was measured is what is asked."""
    def of_every_line():
        words = words_given(Night(), "kn", "en")
        return {number: asked_to_put_across(text, "kn", "en", names_met(Night(), LINE), CALLED, words) for number, _, text, _ in ALL["kn"]}

    now_asked = of_every_line()
    monkeypatch.setattr("worker.letter.NOT_HANDED", ())
    monkeypatch.setattr("worker.letter.ANOTHER_WORD", {})
    then_asked = of_every_line()
    assert [number for number in then_asked if then_asked[number] != now_asked[number]] == ["K18"] and len(now_asked) == 60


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
        ("Shyam: give her own words in English, as she herself would say them.", "a heading"),
        ("Shyam, give her own words in English, as she herself would say them.", "the task"),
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
    assert line(sarvam)[0] == CAME and len(sarvam.asked_to_write) == 2


@pytest.mark.parametrize("wrong", WRONG.values(), ids=WRONG)
def test_and_never_a_third(line, wrong):
    sarvam = Sarvam(writings=[wrong, wrong, written(CAME)])
    came, took = line(sarvam)
    assert came is None and len(sarvam.asked_to_write) == 2 and took < SECONDS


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
    assert line(sarvam, checked=True)[0] is None and (len(sarvam.asked_to_write), len(sarvam.asked_to_check)) == (2, 2)


def test_a_line_that_cannot_be_paid_is_dropped_and_raises_nothing(line, tmp_path):
    sarvam = Sarvam()
    assert line(sarvam, purse=spend_everything(tmp_path))[0] is None and sarvam.asked_to_write == []


def test_no_word_of_it_stands_in_the_log(line, caplog):
    caplog.set_level(logging.DEBUG)
    line(Sarvam(writings=[written(WITHOUT_THE_NAME), httpx.ReadError("zibbledorf")]))
    assert "names" in caplog.text and not any(word in caplog.text for word in ("grandmother", "ಅಜ್ಜಿ", "zibbledorf"))
