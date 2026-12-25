"""A turn of one whom the app plays goes the way of a person's remark: written down, checked, and put right or not. With nothing paid."""

import asyncio

from tests.made_night import LINES
from tests.stand_in import refused
from tests.worker_discussion_sarvam import HARMLESS, HID, Sarvam
from tests.worker_discussion_scene import run  # noqa: F401 (a fixture)
from tests.worker_stand_ins import ANNA, BINA, purse_in

HID_KN = "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಬಾವಿಯಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ."


def a_turn(text=HID, english=HID, language="en", then=20.0, decided=None):
    """BINA is played, ANNA is the visitor."""

    async def walk(scene):
        took = asyncio.create_task(scene.lead.take_turn(BINA, language, text, english))
        await took
        if decided is not None:
            decided.append(list(scene.kinds))
        await asyncio.sleep(then)

    return walk


def test_it_is_written_down_under_that_ones_number_and_put_right_by_the_book(run):
    scene = run(a_turn())
    assert scene.said[0] == (BINA, "remark", HID) and scene.said[1][:2] == (None, "fact")
    assert scene.of("says")[0].quote == LINES["en"][5] and scene.sarvam.asked("read") and scene.sarvam.asked_to_write == []


def test_it_comes_back_when_svaram_has_said_it(run):
    decided = []
    run(a_turn(decided=decided))
    assert decided == [["thinking", "says", "says", "spoken"]]


def test_one_that_nothing_settles_comes_back_in_silence(run):
    decided, best = [], "The well behind the house is best of all."
    scene = run(a_turn(best, best, decided=decided), sarvam=Sarvam(of={"best of all": HARMLESS}))
    assert decided == [[]] and scene.said == [(BINA, "remark", best)]


def test_it_is_checked_also_where_nobody_is_put_right_who_has_not_asked(run):
    scene = run(a_turn(HID_KN, HID, "kn"), silent_in=("en", "kn"))
    assert [one[1] for one in scene.said] == ["remark", "fact"]


def test_a_check_that_is_refused_is_silence_and_the_talk_goes_on(run):
    decided = []
    scene = run(a_turn(decided=decided), sarvam=Sarvam(goes_wrong={"whole": refused(400)}))
    assert decided == [[]] and scene.of("says") == [] and scene.said == [(BINA, "remark", HID)]


def test_where_the_money_has_ended_nobody_waits_for_ever(run, tmp_path):
    decided = []
    scene = run(a_turn(decided=decided), purse=purse_in(tmp_path, limit=0.0001))
    assert len(decided) == 1 and scene.of("says") == [] and "cannot" in scene.kinds


def test_what_was_played_and_comes_back_through_her_microphone_is_not_hers(run):
    async def walk(scene):
        scene.lead._was_played = lambda moment: HID
        scene.opens(ANNA)
        await scene.says(ANNA, HID)
        await scene.says(ANNA, "And they drank from it?")
        await asyncio.sleep(3)

    scene = run(walk, silent_in=("en",))
    assert scene.said == [(ANNA, "remark", "And they drank from it?")]


def test_it_is_free_only_when_nobody_has_spoken_for_so_long_and_nobody_asks(run):
    free = []

    async def walk(scene):
        scene.opens(ANNA)
        free.append(scene.lead.is_free(0))
        speaks = asyncio.create_task(scene.says(ANNA, "And they drank."))
        await asyncio.sleep(0.5)
        free.append(scene.lead.is_free(0))
        await speaks
        await asyncio.sleep(1.9)
        free.append(scene.lead.is_free(2))
        await asyncio.sleep(0.2)
        free.append(scene.lead.is_free(2))
        scene.presses(ANNA, "ask")
        free.append(scene.lead.is_free(2) or not scene.lead.somebody_asks)

    run(walk, silent_in=("en",))
    assert free == [True, False, False, True, False]
