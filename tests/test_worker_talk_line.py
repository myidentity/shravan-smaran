"""Nobody in a talk is told what they have not reached: it goes as far as whoever is least far, and that is looked at again just before Svaram speaks."""

import asyncio

from tests.made_night import LINES
from tests.worker_discussion_kit import LINE
from tests.worker_discussion_sarvam import HID, Sarvam
from tests.worker_discussion_scene import run  # noqa: F401 (a fixture)
from tests.worker_stand_ins import ANNA, BINA, CHITRA

NOT_THAT_FAR = "Not everybody here has come that far yet."
NOT_YET = "We haven’t come to that yet. Shall we read on, and find out together?"
QUESTION = "What did she say to him?"


def goes_as_far_as(scene, line, **furthest):
    """What the server writes when somebody comes or goes."""
    for person, far in furthest.items():
        scene.db.execute("UPDATE people SET furthest = ? WHERE id = ?", (far, {"anna": ANNA, "bina": BINA, "chitra": CHITRA}[person]))
    scene.db.execute("UPDATE discussions SET line = ?", (line,))


def asks(scene, text=QUESTION):
    scene.opens(ANNA)
    scene.presses(ANNA, "ask")
    return scene.says(ANNA, text)


def test_a_wrong_fact_that_a_later_line_settles_is_let_go(run):
    async def walk(scene):
        goes_as_far_as(scene, 4, anna=9, bina=4)
        scene.opens(ANNA)
        await scene.says(ANNA, HID)
        await asyncio.sleep(20)

    assert run(walk).of("says") == []


def test_somebody_less_far_comes_in_while_a_remark_is_checked(run):
    """Line 5 settles it. The check has it already; before a word is said the talk goes as far as line 4 only."""

    async def walk(scene):
        scene.opens(ANNA)
        await scene.says(ANNA, HID)
        while not scene.of("thinking"):
            await asyncio.sleep(0.05)
        goes_as_far_as(scene, 4, chitra=4)
        await asyncio.sleep(20)

    scene = run(walk)
    assert scene.of("says") == [] and scene.of("spoken")[-1].q is None, "and the pages do not go on showing that it thinks"
    assert [kind for _, kind, _ in scene.said] == ["remark"]


def test_somebody_less_far_comes_in_while_an_answer_is_made(run):
    async def walk(scene):
        await asks(scene)
        await asyncio.sleep(1.6)
        goes_as_far_as(scene, LINE - 5, anna=LINE, bina=LINE, chitra=LINE - 5)
        await asyncio.sleep(15)

    scene = run(walk, sarvam=Sarvam(goes_wrong={"answer": 1.5}))
    says = scene.of("says")
    assert [one.text for one in says if one.to == [ANNA]] == [NOT_THAT_FAR] and says[0].kind == "held"


def test_where_others_are_further_it_says_so_and_names_nobody(run):
    async def walk(scene):
        goes_as_far_as(scene, 6, anna=9, bina=6)
        await asks(scene)
        await asyncio.sleep(15)

    says = run(walk, sarvam=Sarvam(later=0.95, told=0.1)).of("says")
    assert says[0].text == NOT_THAT_FAR and "Bina" not in str(says)


def test_where_all_are_as_far_it_says_that_it_has_not_come(run):
    async def walk(scene):
        goes_as_far_as(scene, 9, anna=9, bina=9)
        await asks(scene)
        await asyncio.sleep(15)

    assert run(walk, sarvam=Sarvam(later=0.95, told=0.1)).of("says")[0].text == NOT_YET


def comes_after(scene, furthest):
    """CHITRA comes into the call after Svaram has said something, and is told what was said last, or not."""
    scene.db.execute("UPDATE people SET furthest = ? WHERE id = ?", (furthest, CHITRA))
    before = len(scene.told)
    scene.lead.came(CHITRA)
    return [message for message in scene.told[before:] if message.t == "says"]


def test_who_comes_in_is_sent_the_last_words_only_if_they_were_within_their_own_place(run):
    came = {}

    async def walk(scene):
        scene.opens(ANNA)
        await scene.says(ANNA, HID)
        await asyncio.sleep(20)
        for furthest in (4, 5):
            came[furthest] = comes_after(scene, furthest)

    run(walk)
    assert came[4] == [] and came[5][0].quote == LINES["en"][5]


def test_the_apps_own_sentences_are_sent_to_whoever_comes(run):
    came = []

    async def walk(scene):
        await asks(scene)
        await asyncio.sleep(15)
        came.extend(comes_after(scene, 0))

    run(walk, sarvam=Sarvam(later=0.95, told=0.1))
    assert [one.kind for one in came] == ["held"]
