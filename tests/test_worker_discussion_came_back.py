"""Another's voice that comes out of a loudspeaker and back through a microphone: it is no line of whoever holds that one. What the ears write here is what Sarvam's ear wrote of
the same made voices, once in their own language and once in the other's. The clock is made up and nothing is paid."""

import asyncio

import pytest

from tests.test_worker_discussion_across import BOTH, says
from tests.worker_discussion_sarvam import ACROSS, HARMLESS, Sarvam
from tests.worker_discussion_scene import run  # noqa: F401 (a fixture)
from tests.worker_stand_ins import ANNA, BINA, CHITRA

HERS, BY_AN_ENGLISH_EAR = "ನನ್ನ ಅಜ್ಜಿಯೂ ಹೀಗೇ ಮರ ಸುತ್ತುತ್ತಿದ್ದರು.", "Nanna ajjiyu heege mara suttuttiddaru."
HIS, BY_A_KANNADA_EAR = "My grandmother used to walk round a tree like that too.", "ಮೈ ಗ್ರಾಂಡ್ ಮದರ್ ಯೂಸ್ಡ್ ಟು ವಾಕ್ ರೌಂಡ್ ಅ ಟ್ರೀ ಲೈಕ್ ದಟ್ ಟೂ."
LATER = 0.3  # seconds: by then it has come out of the other's loudspeaker


def lines_of(scene):
    return [(line.person, line.said) for line in scene.of("put_across")]


def harmless(**with_it):
    return Sarvam(**HARMLESS | with_it)


async def comes_back(scene, speaker, words, other, written, seconds=2.0):
    """One speaks, and the other's open microphone picks it up."""
    async def a_little_later():
        await asyncio.sleep(LATER)
        await scene.says(other, written, seconds)

    await asyncio.gather(scene.says(speaker, words, seconds), a_little_later())


@pytest.mark.parametrize(("speaker", "words", "other", "written"), [(BINA, HERS, ANNA, BY_AN_ENGLISH_EAR), (ANNA, HIS, BINA, BY_A_KANNADA_EAR)])
def test_what_a_loudspeaker_brings_back_is_no_line_of_who_holds_the_microphone(run, speaker, words, other, written):  # noqa: F811
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await comes_back(scene, speaker, words, other, written)
        await asyncio.sleep(15)

    with_lines = run(walk, sarvam=harmless(), across=BOTH)
    assert lines_of(with_lines) == [(speaker, words)]
    assert [person for person, _, _ in with_lines.said] == [speaker, other], "and what Svaram is given is what it always was"


def test_also_while_the_other_has_not_finished(run):  # noqa: F811
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await comes_back(scene, BINA, HERS, ANNA, BY_AN_ENGLISH_EAR)
        await asyncio.sleep(0.7)
        await scene.says(BINA, "ಅದು ನನಗೆ ನೆನಪಿದೆ.", seconds=6.0)  # and this his phone keeps to itself
        await asyncio.sleep(15)

    assert lines_of(run(walk, sarvam=harmless(), across=BOTH)) == [(BINA, f"{HERS} ಅದು ನನಗೆ ನೆನಪಿದೆ.")]


def test_what_he_says_himself_right_after_it_is_his(run):  # noqa: F811
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await comes_back(scene, BINA, HERS, ANNA, BY_AN_ENGLISH_EAR)
        await asyncio.sleep(0.5)
        await scene.says(ANNA, "Mine did too.")
        await asyncio.sleep(15)

    assert lines_of(run(walk, sarvam=harmless(), across=BOTH)) == [(BINA, HERS), (ANNA, "Mine did too.")]


def test_nor_is_it_his_where_hers_are_put_onto_no_page(run):  # noqa: F811
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await comes_back(scene, BINA, HERS, ANNA, BY_AN_ENGLISH_EAR)
        await asyncio.sleep(15)

    assert lines_of(run(walk, sarvam=harmless(), across=(("en", "kn"),))) == []


def test_two_ears_that_part_it_differently_still_know_whose_it_was(run):  # noqa: F811
    """Her ear wrote two pieces and his only one: neither of hers is taken for his."""
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)

        async def she():
            await scene.says(BINA, "ನನ್ನ ಅಜ್ಜಿಯೂ ಹೀಗೇ", 0.9)
            await asyncio.sleep(0.4)
            await scene.says(BINA, "ಮರ ಸುತ್ತುತ್ತಿದ್ದರು.", 0.9)

        async def his_phone():
            await asyncio.sleep(LATER)
            await scene.says(ANNA, BY_AN_ENGLISH_EAR, 2.2)

        await asyncio.gather(she(), his_phone())
        await asyncio.sleep(15)

    assert lines_of(run(walk, sarvam=harmless(), across=BOTH)) == [(BINA, HERS)]


# What stays somebody's own.


@pytest.mark.parametrize("words", ["Same!", "Shyam!", HIS])
def test_two_who_say_the_same_in_the_same_language_have_both_said_it(run, words):  # noqa: F811
    async def walk(scene):
        scene.opens(ANNA), scene.opens(CHITRA)
        await comes_back(scene, ANNA, words, CHITRA, words)
        await asyncio.sleep(15)

    lines = {"Shyam!": "ಶ್ಯಾಮ!"}
    assert lines_of(run(walk, sarvam=harmless(lines=lines), people=(ANNA, BINA, CHITRA), across=BOTH)) == [(ANNA, words), (CHITRA, words)]


def test_who_says_it_after_her_has_said_it_too(run):  # noqa: F811
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await scene.says(BINA, HERS)
        await asyncio.sleep(0.3)
        await scene.says(ANNA, BY_AN_ENGLISH_EAR)
        await asyncio.sleep(15)

    assert lines_of(run(walk, sarvam=harmless(), across=BOTH)) == [(BINA, HERS), (ANNA, BY_AN_ENGLISH_EAR)]


@pytest.mark.parametrize("words", ["My father was nine when he saw it.", "Yes, Shyam!", "Haudu."])
def test_who_talks_while_she_talks_is_heard(run, words):  # noqa: F811
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await comes_back(scene, BINA, HERS, ANNA, words)
        await asyncio.sleep(15)

    assert (ANNA, words) in lines_of(run(walk, sarvam=harmless(lines={"Yes, Shyam!": "ಹೌದು, ಶ್ಯಾಮ!"}), across=BOTH))


def test_a_piece_that_was_let_go_with_a_question_is_in_no_later_line(run):  # noqa: F811
    async def walk(scene):
        scene.opens(ANNA)
        scene.presses(ANNA, "ask")
        await scene.says(ANNA, "Where is")
        scene.closes(ANNA)
        await asyncio.sleep(1)
        await says("I see it.", ANNA)(scene)

    scene = run(walk, sarvam=harmless(), across=BOTH)
    assert lines_of(scene) == [(ANNA, "I see it.")] and scene.of("put_across")[0].text == ACROSS["Kannada"]
