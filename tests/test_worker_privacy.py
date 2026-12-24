"""What one person asks stays with that person: a made-up word is followed through everything that is kept, sent or logged."""

import asyncio
import logging

import pytest

from tests.stand_in import refused, written
from tests.worker_scene import Scene
from tests.worker_stand_ins import BINA, CHITRA, Sarvam, Synthesis, club_in, looks, play

SECRET = "zibbledorf"


@pytest.mark.parametrize(
    "goes_wrong",
    [
        {},
        {"sarvam": Sarvam(checks=[refused(500)])},
        {"sarvam": Sarvam(checks=[ValueError(SECRET)])},
        {"synthesis": Synthesis(fails=True)},
        {"synthesis": Synthesis(breaks_after=1)},
    ],
)
def test_a_word_of_one_person_reaches_no_log_no_ledger_and_no_model_of_another(tmp_path, made_night, caplog, goes_wrong):
    caplog.set_level(logging.DEBUG)
    db = club_in(tmp_path)

    async def walk():
        sarvam = goes_wrong.get("sarvam") or Sarvam(writings=[written(f"The {SECRET} is a well.")])
        bina = Scene(tmp_path, made_night, person=BINA, db=db, sarvam=sarvam, synthesis=goes_wrong.get("synthesis"))
        bina.start()
        for question in (f"What is the {SECRET}?", "And then?"):
            await bina.says(question)
            await asyncio.sleep(12)
        assert SECRET in bina.sarvam.everything_asked
        assert SECRET in repr(bina.sarvam.asked_to_write[-1])  # her own next question knows her last one

        chitra = Scene(tmp_path, made_night, person=CHITRA, db=db, sarvam=Sarvam(checks=[looks(told=0.5)]))
        chitra.start()
        await chitra.says("What did the others ask?")
        await asyncio.sleep(12)
        chitra.talk.again(1)  # the number of somebody else's question
        await asyncio.sleep(5)
        assert len(chitra.sarvam.asked_to_check) == 2
        assert SECRET not in chitra.sarvam.everything_asked
        assert SECRET not in repr(chitra.told[-1].__dict__ | {"stored": None}) and len(chitra.of("answer")) == 1
        assert SECRET not in repr(chitra.synthesis.asked)

    play(walk())
    assert SECRET not in caplog.text
    assert not any(SECRET in repr(vars(record)) for record in caplog.records)
    assert SECRET not in (tmp_path / "ledger.jsonl").read_text()
