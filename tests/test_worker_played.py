"""Who leads the turns of the three: one after the other, each goes the way of a person's remark, and none begins over somebody's words. Nothing is paid."""

import asyncio

import pytest

from tests.made_night import LINES
from tests.stand_in import refused
from tests.worker_discussion_sarvam import HARMLESS, Sarvam
from tests.worker_evening_scene import HID, MEMORY, OPINION, evening, to_the_end, until  # noqa: F401 (evening is a fixture)
from tests.worker_stand_ins import purse_in
from worker.discussion.played import A_DECISION_TAKES, WAITS_FOR_THE_PAGE

LEELA, ARUN, DEV = 1, 2, 3


def test_the_three_say_their_turns_in_order_and_the_book_puts_right_the_one_that_it_has_otherwise(evening):  # noqa: F811
    scene = evening(to_the_end)
    assert scene.turns == [1, 2, 3, None] and scene.is_over == 3
    assert scene.who_said == [(LEELA, "remark"), (DEV, "remark"), (None, "fact"), (ARUN, "remark")]
    says = scene.of("says")[0]
    dev = next(one.id for one in scene.store.people(scene.club) if one.played == DEV)
    assert (says.kind, says.line, says.person) == ("fact", 5, dev), "and the page is told whose words that puts right"


def test_every_turn_but_a_memory_goes_through_every_check_as_a_persons_remark_does(evening):  # noqa: F811
    """What somebody remembers of their own life is never put right, whoever says it, and nothing is asked about it."""
    scene = evening(to_the_end)
    looked = repr(scene.sarvam.asked("claim") + scene.sarvam.asked("kind"))
    assert HID in looked and OPINION in looked and MEMORY not in repr(scene.sarvam.asked_to_check)
    assert scene.sarvam.asked("read") and scene.sarvam.asked("whole") and HID in repr(scene.sarvam.asked("read"))


@pytest.mark.parametrize("language", ["kn", "hi"])
def test_in_another_language_the_fourth_check_is_made_too_and_he_is_put_right_whatever_holds_for_what_she_says(evening, language):  # noqa: F811
    scene = evening(to_the_end, language=language, silent_in=("kn", "hi"))
    assert scene.sarvam.asked("as_said") and [kind for _, kind in scene.who_said].count("fact") == 1
    dev = next(one.id for one in scene.store.people(scene.club) if one.played == 3)
    (says,) = scene.of("says")
    assert (says.kind, says.person, says.quote) == ("fact", dev, LINES[language][5]) and LINES[language][5] in scene.loudspeaker.text


def test_nothing_that_the_three_say_is_asked_of_a_model_or_the_voice(evening):  # noqa: F811
    scene = evening(to_the_end, language="kn")
    assert scene.sarvam.asked_to_write == [], "neither their words nor their English"
    made = " ".join(text for text, _ in scene.synthesis.asked)
    turns = scene.night.evening().turns
    assert made and not any(said in made for turn in turns for said in turn.said.values())


def test_a_story_that_has_it_so_is_not_put_right(evening):  # noqa: F811
    scene = evening(to_the_end, sarvam=Sarvam(**HARMLESS))
    assert scene.of("says") == [] and scene.turns == [1, 2, 3, None]


def test_a_check_that_is_refused_or_broken_is_silence_and_the_talk_goes_on(evening):  # noqa: F811
    of = {MEMORY: HARMLESS, OPINION: HARMLESS}
    scene = evening(to_the_end, sarvam=Sarvam(of=of, goes_wrong={"whole": refused(429), "read": refused(500)}))
    assert scene.of("says") == [] and scene.turns == [1, 2, 3, None]


def test_a_check_that_takes_for_ever_keeps_the_next_turn_waiting_no_longer_than_twelve_seconds(evening):  # noqa: F811
    of = {MEMORY: HARMLESS, OPINION: HARMLESS}
    scene = evening(to_the_end, sarvam=Sarvam(of=of, goes_wrong={"read": 60.0}))
    assert scene.turns == [1, 2, 3, None]
    assert scene.at[2] - scene.at[1] <= 1.2 + A_DECISION_TAKES + 1.0


# When one begins, and when it is over


def test_the_first_begins_as_soon_as_she_can_be_told_and_not_before(evening):  # noqa: F811
    async def walk(scene):
        await asyncio.sleep(5)
        assert scene.turns == []
        await to_the_end(scene)

    scene = evening(walk)
    assert 5.0 <= scene.at[0] <= 5.3


def test_none_begins_while_svaram_speaks(evening):  # noqa: F811
    scene = evening(to_the_end)
    spoken = next(one.at for one in scene.of("spoken") if one.q)
    assert scene.at[2] >= spoken


def test_it_is_over_after_its_length_and_three_seconds_whatever_the_page_says(evening):  # noqa: F811
    scene = evening(to_the_end, takes=None)
    assert scene.turns == [1, 2, 3, None] and scene.is_over == 3
    assert WAITS_FOR_THE_PAGE <= scene.at[1] - scene.at[0] <= 0.4 + WAITS_FOR_THE_PAGE + 1.5


def test_a_word_about_another_turn_ends_none(evening):  # noqa: F811
    async def walk(scene):
        scene.comes()
        await until(lambda: scene.turns)
        for number in (2, 0, None, "1", 99):
            scene.page("turn_over", number)
        await asyncio.sleep(1)
        assert scene.is_over == 0
        scene.page("turn_over", 1)
        await asyncio.sleep(0.2)
        assert scene.is_over == 1

    evening(walk, takes=None)


def test_none_begins_while_she_speaks_nor_for_two_seconds_after(evening):  # noqa: F811
    ended = []

    async def walk(scene):
        scene.opens(scene.visitor)
        speaks = asyncio.create_task(scene.says(scene.visitor, "Good evening.", seconds=4.0))
        await asyncio.sleep(0.1)
        scene.comes()
        await speaks
        ended.append(asyncio.get_running_loop().time() - scene.began)
        await until(lambda: scene.turns)

    scene = evening(walk, silent_in=("en",))
    assert ended[0] + 2.0 <= scene.at[0] <= ended[0] + 2.5, "two seconds, whatever the code calls them"


def test_what_svaram_puts_right_of_hers_waits_until_the_turn_is_over(evening):  # noqa: F811
    """She has said something wrong, and before that is decided one of the three has begun."""

    async def walk(scene):
        scene.comes()
        await until(lambda: scene.of("turn"))
        scene.opens(scene.visitor)
        await scene.says(scene.visitor, "Shyam hid the key in the well, I am sure.", seconds=0.5)
        await until(lambda: scene.of("says"))

    scene = evening(walk, takes=8.0)
    over = scene.at[0] + scene.night.evening().turns[0].seconds("en") + WAITS_FOR_THE_PAGE
    says = scene.of("says")[0]
    assert says.at >= over and says.person == scene.visitor


# "Ask Svaram"


def test_ask_svaram_stops_a_turn_and_it_is_said_anew_after_the_answer(evening):  # noqa: F811
    async def walk(scene):
        scene.comes()
        await until(lambda: scene.is_over == 1 and scene.turns[-1] == 2)
        await asyncio.sleep(0.6)
        scene.asks_svaram()
        assert scene.is_over == 1
        scene.opens(scene.visitor)
        scene.ears[scene.visitor][-1].when_flushed = lambda: None
        await scene.says(scene.visitor, "Who hid the key?", seconds=1.0)
        await until(lambda: None in scene.turns)

    scene = evening(walk)
    assert scene.turns == [1, 2, 2, 3, None]
    answered = next(one.at for one in scene.of("spoken") if one.q)
    assert scene.at[2] >= answered and scene.said.count((scene.said[1][0], "remark", HID)) <= 1
    assert [kind for _, kind in scene.who_said].count("remark") == 3, "a turn that was stopped was not said"


# A new page, and a new worker


def test_what_was_over_is_never_said_again_by_a_new_worker(evening, tmp_path, made_night):  # noqa: F811
    async def walk(scene):
        scene.comes()
        await until(lambda: scene.turns[-1:] == [2])

    first = evening(walk)
    first.db.execute("UPDATE discussions SET ended_at = 1, why = 'quiet'")
    second = evening(to_the_end, store=first.store)
    assert second.turns == [2, 3, None]


def test_when_she_goes_in_the_middle_of_a_turn_it_is_said_anew_to_her_when_she_is_back(evening):  # noqa: F811
    async def walk(scene):
        scene.comes()
        await until(lambda: scene.turns)
        await asyncio.sleep(0.5)
        scene._saying = None
        scene.played.went(scene.visitor)
        await asyncio.sleep(20)
        assert scene.turns == [1] and scene.is_over == 0, "nobody talks to an empty room"
        await to_the_end(scene)

    scene = evening(walk)
    assert scene.turns == [1, 1, 2, 3, None]


def test_the_first_word_is_told_once_more_when_she_is_quite_there(evening):  # noqa: F811
    async def walk(scene):
        scene.comes()
        await asyncio.sleep(0.1)
        scene.comes()  # LiveKit says twice that somebody has come
        await asyncio.sleep(0.5)
        scene.comes()

    scene = evening(walk)
    assert scene.turns == [1, 1], "and not again once her page plays it"


def test_a_new_page_after_the_last_turn_is_told_that_it_is_hers_to_talk(evening):  # noqa: F811
    async def walk(scene):
        await to_the_end(scene)
        scene.played.went(scene.visitor)
        scene.comes()

    assert evening(walk).turns == [1, 2, 3, None, None]


# The end of the money


def test_when_the_rupees_are_used_up_no_further_turn_begins_and_none_is_hers_to_answer(evening, tmp_path):  # noqa: F811
    async def walk(scene):
        scene.comes()
        await asyncio.sleep(60)

    scene = evening(walk, purse=purse_in(tmp_path, limit=0.0001))
    assert scene.turns == [1, 2] and scene.is_over == 2 and "cannot" in scene.kinds and scene.of("says") == []


# What comes back through her microphone


def test_a_turn_that_comes_back_through_her_microphone_is_not_hers(evening):  # noqa: F811
    async def walk(scene):
        scene.comes()
        scene.opens(scene.visitor)
        await until(lambda: scene.turns)
        await asyncio.sleep(0.3)
        await scene.says(scene.visitor, MEMORY, seconds=0.5)
        await asyncio.sleep(3)

    scene = evening(walk, silent_in=("en",), takes=2.0)
    assert (0, "remark") not in scene.who_said and scene.of("heard") == []


def test_her_own_words_after_a_turn_are_hers(evening):  # noqa: F811
    async def walk(scene):
        scene.comes()
        await until(lambda: scene.is_over == 1)
        scene.opens(scene.visitor)
        await asyncio.sleep(1.5)
        await scene.says(scene.visitor, MEMORY, seconds=0.5)
        await asyncio.sleep(3)

    scene = evening(walk, silent_in=("en",))
    assert (0, "remark") in scene.who_said


def test_a_turn_is_a_sign_of_life(evening):  # noqa: F811
    async def walk(scene):
        scene.comes()
        await until(lambda: scene.turns)

    scene = evening(walk)
    assert scene.db.execute("SELECT heard_at FROM discussions").fetchone()[0] is not None
