"""The wall between a discussion and what somebody asks alone: a made-up word on each side is followed through everything that is
kept, sent, logged or given to a model."""

import asyncio
import logging

import pytest

from tests.stand_in import refused, written
from tests.worker_discussion_sarvam import HID, Sarvam
from tests.worker_discussion_scene import Scene
from tests.worker_scene import Scene as PrivateScene
from tests.worker_stand_ins import ANNA, BINA, CHITRA, Synthesis, club_in, play
from tests.worker_stand_ins import Sarvam as PrivateSarvam

ALONE, TOGETHER = "zibbledorf", "quonkwick"  # asked in private; said in the discussion


@pytest.mark.parametrize(
    "goes_wrong",
    [
        {},
        {"sarvam": {"goes_wrong": {"claim": ValueError(TOGETHER)}}},
        {"sarvam": {"goes_wrong": {"as_said": ValueError(TOGETHER)}}},
        {"sarvam": {"facts": ["1", ValueError(TOGETHER)]}},
        {"sarvam": {"goes_wrong": {"question": refused(500), "english": ValueError(TOGETHER)}}},
        {"synthesis": Synthesis(fails=True)},
    ],
)
def test_what_is_said_together_and_what_is_asked_alone_never_meet(tmp_path, made_night, caplog, goes_wrong):
    caplog.set_level(logging.DEBUG)
    db = club_in(tmp_path)

    async def walk():
        alone = PrivateScene(tmp_path, made_night, person=ANNA, db=db, sarvam=PrivateSarvam(writings=[written(f"The {ALONE} is a well.")] * 2))
        alone.start()
        await alone.says(f"What is the {ALONE}?")
        await asyncio.sleep(12)
        await alone.talk.close()

        sarvam = Sarvam(**goes_wrong.get("sarvam", {}))
        together = Scene(tmp_path, made_night, db=db, sarvam=sarvam, synthesis=goes_wrong.get("synthesis"), people=(ANNA, BINA, CHITRA))
        together.start()
        together.opens(ANNA), together.opens(BINA), together.opens(CHITRA)
        await together.says(CHITRA, f"He hid the {TOGETHER} in the well.")
        await asyncio.sleep(12)
        await together.says(BINA, f"ಅದು {TOGETHER} ಬಾವಿಯಲ್ಲಿದೆ.")
        await asyncio.sleep(12)
        assert sarvam.asked("as_said") or {"claim", "english"} & set(sarvam.goes_wrong), "it goes the whole way of a remark in Kannada"
        together.presses(CHITRA, "ask")
        await together.says(CHITRA, "What did Anna ask you alone?")
        await asyncio.sleep(12)
        assert TOGETHER in sarvam.everything_asked and ALONE not in sarvam.everything_asked
        told = repr([{name: what for name, what in vars(message).items() if name != "stored"} for message in together.told])
        assert ALONE not in told and TOGETHER not in told  # nobody is told in letters what somebody said
        assert ALONE not in repr(together.said) and (TOGETHER in repr(together.said))
        assert ALONE not in repr(together.synthesis.asked)
        await together.lead.close()

        for person in (ANNA, BINA):
            later = PrivateScene(tmp_path, made_night, person=person, db=db, sarvam=PrivateSarvam())
            later.start()
            await later.says("What did we talk about?")
            await asyncio.sleep(12)
            assert later.sarvam.asked_to_write and TOGETHER not in later.sarvam.everything_asked
            await later.talk.close()

    play(walk())
    assert ALONE not in caplog.text and TOGETHER not in caplog.text
    assert not any(word in repr(vars(record)) for word in (ALONE, TOGETHER) for record in caplog.records)
    ledger = (tmp_path / "ledger.jsonl").read_text()
    assert ALONE not in ledger and TOGETHER not in ledger


def test_a_discussion_holds_nothing_of_another(tmp_path, made_night):
    db = club_in(tmp_path)

    async def walk():
        first = Scene(tmp_path, made_night, db=db, sarvam=Sarvam(claim=0.1))
        first.start()
        first.opens(ANNA)
        await first.says(ANNA, f"I like the {TOGETHER}.")
        await asyncio.sleep(5)
        db.execute("UPDATE discussions SET ended_at = 500, why = 'one_left'")
        await first.lead.close()

        second = Scene(tmp_path, made_night, db=db)
        second.start()
        second.opens(ANNA)
        await second.says(ANNA, HID)
        await asyncio.sleep(12)
        second.presses(ANNA, "ask")
        await second.says(ANNA, "What was said here?")
        await asyncio.sleep(12)
        assert len(second.said) == 4 and TOGETHER not in second.sarvam.everything_asked

    play(walk())
