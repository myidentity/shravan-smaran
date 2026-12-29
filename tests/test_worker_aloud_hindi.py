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


def task(source, target, speaker="", said="x"):
    return " ".join(asked_to_put_across(said, source, target, NAMES, FRIENDS, speaker=speaker)[0]["content"].split())


# Which pairs make a line.


@pytest.mark.parametrize("pair", [("hi", "te"), ("mr", "en"), ("en", "ta")])
def test_a_pair_without_a_wording_makes_no_line_and_asks_nobody(tmp_path, pair):
    sarvam = Sarvam(writings=[written("वह गया।")])

    async def whole():
        requests = Requests(sarvam, purse_in(tmp_path))
        came = await put_across("She left.", *pair, NAMES, FRIENDS, now() + 6.0, requests)
        await requests.end()
        return came

    assert pair not in WORDINGS and play(whole()) is None and sarvam.asked_to_write == []


def test_whatever_may_be_switched_on_has_a_wording_of_its_own():
    """The other way round it need not be so: one whose measure had a grave fault has its wording and is offered to nobody."""
    assert {tuple(one.split("-")) for one in DIRECTIONS} <= set(WORDINGS) and set(Limits().directions()) <= set(WORDINGS)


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


@pytest.mark.parametrize("pair", INTO)
def test_into_hindi_the_model_is_told_who_speaks_for_a_verb_shows_a_man_or_a_woman(pair):
    assert "It is Arjun who says this." in task(*pair, speaker="Arjun") and "turn the sentence" in task(*pair, speaker="Arjun")
    without = task(*pair, speaker=" ")
    assert "who says this" not in without and "nobody has said it: turn the sentence" in without


@pytest.mark.parametrize("pair", [*FROM, ("en", "kn"), ("kn", "en")])
def test_and_into_no_other_language(pair):
    assert task(*pair, speaker="Arjun") == task(*pair)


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

