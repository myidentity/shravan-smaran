"""A talk in which one reads Hindi, one English and one Kannada: what stands on whose page of what is said aloud and of what Svaram says. The clock is made up and nothing is
paid. The Hindi and the Kannada are read by no reader."""

import asyncio

import pytest

from book.languages import LANGUAGES
from server.limits import Limits
from tests.worker_discussion_sarvam import HARMLESS, HID, WRONG, Sarvam
from tests.worker_discussion_scene import run  # noqa: F401 (a fixture)
from tests.worker_stand_ins import ANNA, BINA, CHITRA
from worker.aloud_wordings import WORDINGS
from worker.discussion import across, words

ALL = tuple(WORDINGS)
HERS = {"en": "I liked the well behind the house.", "kn": "ನನ್ನ ಅಜ್ಜಿಯೂ ಹೀಗೇ ಮರ ಸುತ್ತುತ್ತಿದ್ದರು.", "hi": "मेरी दादी भी ऐसा ही करती थीं।"}
READS = {ANNA: "en", BINA: "kn", CHITRA: "hi"}
OF_THREE = {"people": (ANNA, BINA, CHITRA)}


@pytest.fixture(autouse=True)
def the_words_files_are_not_asked(monkeypatch):
    """The book's own words go along with a line (`letter.words_given`); here it is looked at who gets it."""
    monkeypatch.setattr(across, "words_given", lambda *pair: [])


def says(person, then=15.0):
    async def walk(scene):
        for one, language in READS.items():
            scene.db.execute("UPDATE people SET language = ?, been = 1 WHERE id = ?", (language, one))
        scene.opens(person)
        await scene.says(person, HERS[READS[person]])
        await asyncio.sleep(then)

    return walk


@pytest.mark.parametrize("speaker", READS)
def test_what_one_says_stands_on_the_page_of_each_of_the_others_in_theirs(run, speaker):  # noqa: F811
    scene = run(says(speaker), sarvam=Sarvam(**HARMLESS), across=ALL, **OF_THREE)
    lines = scene.of("put_across")
    assert sorted(person for line in lines for person in line.to) == sorted(set(READS) - {speaker}) and len(lines) == 2 == len(scene.sarvam.asked("line"))
    for line in lines:
        letters = LANGUAGES[READS[line.to[0]]].script or range(0x80)
        assert any(ord(letter) in letters for letter in line.text) and (line.said, line.language) == (HERS[READS[speaker]], READS[speaker])


@pytest.mark.parametrize("speaker", READS)
def test_only_a_line_into_hindi_is_told_by_name_who_speaks(run, speaker):  # noqa: F811
    asked = [one["messages"] for one in run(says(speaker), sarvam=Sarvam(**HARMLESS), across=ALL, **OF_THREE).sarvam.asked("line")]
    told = {name: "A verb in Hindi shows whether" in one[0]["content"] for one in asked for name in ("English", "Kannada", "Hindi") if f"You put it into {name}" in one[0]["content"]}
    assert told == {LANGUAGES[code].name: code == "hi" for person, code in READS.items() if person != speaker}
    if speaker == BINA:
        assert "It is Bina who says this." in next(one[0]["content"] for one in asked if "into Hindi" in one[0]["content"])


@pytest.mark.parametrize("speaker", READS)
def test_where_a_pair_is_switched_off_there_is_no_line_and_none_comes_by_a_third_language(run, speaker):  # noqa: F811
    scene = run(says(speaker), sarvam=Sarvam(**HARMLESS), across=(("en", "kn"), ("kn", "en")), **OF_THREE)
    assert [line.to for line in scene.of("put_across")] == {ANNA: [[BINA]], BINA: [[ANNA]], CHITRA: []}[speaker]
    assert len(scene.sarvam.asked("line")) == len(scene.of("put_across"))


def test_whoever_reads_hindi_is_put_right_too_and_is_checked_as_she_said_it(run, monkeypatch):  # noqa: F811
    """What Svaram says stands in the words file of each language; here that of Hindi is made up."""
    monkeypatch.setattr(words, "sentences", lambda night, code: {"this_way": {"en": "So it is:", "kn": "ಹೀಗಿದೆ:", "hi": "किताब में यह ऐसे है:"}[code]})
    monkeypatch.setitem(HERS, "hi", "श्याम ने चाबी कुएँ में छिपाई थी।")
    scene = run(says(CHITRA, 25.0), sarvam=Sarvam(**WRONG, english={HERS["hi"]: HID}), across=ALL, **OF_THREE)
    said = {line.to[0]: (line.kind, line.text, line.quote) for line in scene.of("says")}
    assert said == {ANNA: ("fact", "So it is:", "He hid it under the mat."), BINA: ("fact", "ಹೀಗಿದೆ:", "ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ."), CHITRA: ("fact", "किताब में यह ऐसे है:", "पंक्ति 5.")}
    assert "Hindi" in scene.sarvam.asked("english")[0]["messages"][0]["content"] and HERS["hi"] in repr(scene.sarvam.asked("as_said"))
    assert scene.loudspeaker.text == "किताब में यह ऐसे है: “पंक्ति 5.”", "said aloud in the language of whoever was put right"


@pytest.mark.parametrize(("offered", "name"), [(["en", "hi", "kn"], "Hindi"), (["en", "kn"], "Marathi")])
def test_a_question_typed_in_devanagari_is_hindi_where_hindi_can_be_read(run, monkeypatch, made_night, offered, name):  # noqa: F811
    monkeypatch.setattr(type(made_night), "ready", lambda self: offered)

    async def walk(scene):
        scene.types(ANNA, "चाबी कहाँ है?")
        await asyncio.sleep(20)

    (asked,) = run(walk, sarvam=Sarvam(english={"चाबी कहाँ है?": "Where is the key?"})).sarvam.asked("english")
    assert f"in {name}" in asked["messages"][0]["content"]


def test_what_may_be_switched_on_is_what_is_switched_on_where_nobody_says_otherwise():
    assert {("en", "kn"), ("kn", "en")} <= set(Limits().directions())
