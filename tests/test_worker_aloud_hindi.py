"""What somebody says aloud in a talk, from Hindi and into it: which pairs of languages make a line at all, what is asked of the model, and what code sees wrong. Nothing is paid.
The Hindi is read by no reader."""

import pytest

from book.languages import LANGUAGES
from book.names import load_names
from server.limits import DIRECTIONS, Limits
from tests.stand_in import written
from tests.worker_stand_ins import Sarvam, now, play, purse_in
from worker.aloud import asked_to_put_across, fault_of, put_across
from worker.aloud_wordings import WORDINGS
from worker.discussion.requests import Requests

NAMES = [name for name in load_names() if name.spelled["en"] in ("Shyam", "Savitri", "Bhau", "Dharma")]
FRIENDS = ("Arjun", "ಶಾರದಾ", "मीरा")
INTO = [("en", "hi"), ("kn", "hi")]
FROM = [("hi", "en"), ("hi", "kn")]
OF_HINDI = [*INTO, *FROM]


def task(source, target, said="x"):
    return " ".join(asked_to_put_across(said, source, target, NAMES, FRIENDS)[0]["content"].split())


def line(folder, sarvam, said, *pair):
    async def whole():
        requests = Requests(sarvam, purse_in(folder))
        came = await put_across(said, *pair, NAMES, FRIENDS, now() + 6.0, requests)
        await requests.end()
        return came

    return play(whole())


# Which pairs make a line.


@pytest.mark.parametrize("pair", [("hi", "te"), ("mr", "en"), ("en", "ta")])
def test_a_pair_without_a_wording_makes_no_line_and_asks_nobody(tmp_path, pair):
    sarvam = Sarvam(writings=[written("वह गया।")])
    assert pair not in WORDINGS and line(tmp_path, sarvam, "She left.", *pair) is None and sarvam.asked_to_write == []


def test_whatever_may_be_switched_on_has_a_wording_of_its_own():
    """The other way round it is not so: from Hindi a name of the story was lost in the measure, so nobody can switch that on."""
    assert {tuple(one.split("-")) for one in DIRECTIONS} == set(WORDINGS) - set(FROM) and set(Limits().directions()) == {("en", "kn"), ("kn", "en")}


# What the model is asked.


@pytest.mark.parametrize("pair", WORDINGS)
def test_the_examples_go_the_way_that_is_asked_and_are_written_as_people_of_each_language_write(pair):
    for one, same in WORDINGS[pair].examples:
        for text, code in zip((one, same), pair):
            script = LANGUAGES[code].script
            assert all(ord(letter) in script or not letter.isalpha() for letter in text) if script else text.isascii(), text


@pytest.mark.parametrize("pair", OF_HINDI)
def test_it_stays_the_speakers_own_as_in_the_two_that_were_there_before(pair):
    said = task(*pair)
    for asked in ('"I" stays "I"', '"you" stays "you"', "put right", "even where it is wrong", "a machine wrote it down", "do not answer it", "श्याम = " if pair[0] == "hi" else " = श्याम"):
        assert asked in said
    assert all(LANGUAGES[code].name in said for code in pair) and "{" not in said


@pytest.mark.parametrize("pair", WORDINGS)
def test_only_into_hindi_it_is_told_that_nobody_has_said_whether_a_man_or_a_woman_speaks(pair):
    assert ("turn the sentence so that no verb has to" in task(*pair)) is (pair in INTO) is bool(WORDINGS[pair].once_more)


@pytest.mark.parametrize("pair", FROM)
def test_from_hindi_it_is_told_that_many_may_be_one_out_of_respect(pair):
    """The machine made "Shyam holds their feet" of "his mother's"."""
    assert '"उन्होंने"' in task(*pair) and "of one person, out of respect" in task(*pair)


# What code sees wrong with it.


@pytest.mark.parametrize(
    ("pair", "said", "came"),
    [
        (("en", "hi"), "Shyam's mother was ill.", "श्याम की माँ बीमार थीं।"),
        (("en", "hi"), "Arjun, did you hear that?", "Arjun, आपने वह सुना?"),
        (("en", "hi"), "Yes.", "हाँ।"),
        (("kn", "hi"), "ಶ್ಯಾಮನ ತಾಯಿಗೆ ಹುಷಾರಿರಲಿಲ್ಲ.", "श्याम की माँ बीमार थीं।"),
        (("hi", "kn"), "श्याम की माँ बीमार थीं।", "ಶ್ಯಾಮನ ತಾಯಿಗೆ ಹುಷಾರಿರಲಿಲ್ಲ."),
        (("en", "hi"), "I was 9 when my grandfather died.", "जब मेरे दादाजी का निधन हुआ, तब मेरी उम्र नौ साल थी।"),  # five of its words stand in the task too, and are no instruction given back
        (("hi", "en"), "श्याम, भाऊ!", "Shyam, Bhau!"),
        (("hi", "en"), "मुझे बहुत आराम मिला।", "I felt much better."),  # Ram stands in it, and is nobody
        (("hi", "en"), "यही हमारा धर्म है।", "This is what is right for us."),  # and so does Dharma
    ],
)
def test_a_line_that_came_right_passes(pair, said, came):
    assert fault_of(came, said, *pair, NAMES, FRIENDS) is None


@pytest.mark.parametrize(
    ("pair", "said", "came", "fault"),
    [
        (("en", "hi"), "Shyam was shy.", "वह शर्माता था।", "names"),
        (("en", "hi"), "Shyam was shy.", "शाम को शर्म आती थी।", "names"),  # the evening
        (("en", "hi"), "I walked.", "ನಾನು ನಡೆದೆ.", "another script"),
        (("en", "hi"), "My grandmother walked too.", "मेरी grandmother भी चलती थीं।", "another script"),
        (("kn", "hi"), "ಶ್ಯಾಮ ಬಂದ.", "Shyam came.", "another script"),
        (("hi", "kn"), "श्याम आया।", "श्याम ಬಂದ.", "another script"),
        (("hi", "kn"), "श्याम आया।", "श्याम आया।", "another script"),
        (("hi", "en"), "सावित्री नहीं डरी।", "She was not afraid.", "names"),
        (("hi", "en"), "हाँ।", "हाँ।", "another script"),
    ],
)
def test_what_is_wrong_with_a_line(pair, said, came, fault):
    assert fault_of(came, said, *pair, NAMES, FRIENDS) == fault


# Whether a man or a woman speaks.

HID, AS_A_WOMAN, AS_A_MAN, TURNED = "I used to hide.", "मैं छिप जाया करती थी।", "मैं छिप जाता था।", "मुझे छिपने की आदत थी।"


@pytest.mark.parametrize("first", [AS_A_WOMAN, AS_A_MAN])
def test_a_line_that_makes_up_who_speaks_is_asked_for_once_more_and_told_what_told_it(tmp_path, first):
    sarvam = Sarvam(writings=[written(first), written(TURNED)])
    assert line(tmp_path, sarvam, HID, "en", "hi") == TURNED
    once, again = (request["messages"] for request in sarvam.asked_to_write)
    assert again[: len(once)] == once and again[len(once)] == {"role": "assistant", "content": first} and first.rstrip("।") in again[-1]["content"] and "nobody can tell" in again[-1]["content"]


def test_and_where_it_does_so_again_there_is_no_line(tmp_path):
    assert line(tmp_path, Sarvam(writings=[written(AS_A_WOMAN), written(AS_A_MAN)]), HID, "en", "hi") is None


def test_after_another_fault_the_same_is_asked_again_as_ever(tmp_path):
    sarvam = Sarvam(writings=[written("I hid."), written(TURNED)])
    assert line(tmp_path, sarvam, HID, "en", "hi") == TURNED and sarvam.asked_to_write[0]["messages"] == sarvam.asked_to_write[1]["messages"]


@pytest.mark.parametrize(("pair", "said", "came"), [
    (("kn", "hi"), "ನಾನು ಚಿಕ್ಕವಳಿದ್ದಾಗ ಓಡಿದೆ.", "जब मैं छोटी थी, तब दौड़ी।"),  # she has said it
    (("en", "hi"), "She used to hide.", "वह छिप जाया करती थी।"),
    (("en", "hi"), "I will come.", "मैं आऊँगा/आऊँगी।"),
    (("en", "hi"), "I'm so tired.", "मैं बहुत थक गया/गई हूँ।"),
    (("en", "hi"), "I'm coming in a minute.", "मैं एक मिनट में आ रहा हूँ/आ रही हूँ।"),
    (("hi", "en"), AS_A_WOMAN, HID),
])  # fmt: skip
def test_what_makes_up_nothing_passes_at_once(pair, said, came):
    assert fault_of(came, said, *pair, NAMES, FRIENDS) is None


def test_both_ends_of_one_word_do_not_excuse_the_next():
    assert fault_of("मैं थक गया हूँ/गई हूँ, और सो रहा हूँ।", "I'm tired, and I sleep.", "en", "hi", NAMES, FRIENDS) is not None


def test_that_she_was_there_is_not_that_a_woman_speaks():
    assert fault_of(AS_A_WOMAN, "ಅವಳಿದ್ದಾಗ ನಾನು ಅಡಗ್ತಿದ್ದೆ.", "kn", "hi", NAMES, FRIENDS) is not None
