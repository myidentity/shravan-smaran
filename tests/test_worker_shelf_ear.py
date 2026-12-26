"""What somebody says to the shelf becomes words (`worker/shelf_ear.py`): one recording, one request, in its turn and within its time."""

from types import SimpleNamespace

import httpx
import pytest

from tests.shelf_stand_ins import AtTheShelf
from tests.stand_in import refused
from tests.test_worker_shelf import MEERA, run  # noqa: F401
from tests.worker_stand_ins import now


def test_a_recording_becomes_words_and_is_paid_as_twelve_seconds(run):  # noqa: F811
    async def walk(desk):
        assert await desk.asking.hear(b"a sound", "audio/webm", "kn", MEERA) == "Quiet poems for a rainy evening"

    desk = run(walk)
    [asked], [row] = desk.sarvam.heard, desk.rows.values()
    assert asked["file"] == ("said.webm", b"a sound", "audio/webm") and asked["language_code"] == "kn-IN" and "ಗೀತಾಂಜಲಿ" in asked["keyterms"]
    assert (row["product"], row["shelf"]) == ("saaras:v4", "shelf") and row["rupees"] == pytest.approx(12 * 0.49 / 60)


@pytest.mark.parametrize(("came", "words"), [("", ""), (None, ""), ("A Quiet Book By Tagore For Rain", "A quiet book by Tagore for rain"), ("rain " * 100, ("rain " * 100)[:300])])
def test_what_was_heard_is_words_as_people_write_them_three_hundred_letters_at_most(run, came, words):  # noqa: F811
    async def walk(desk):
        assert await desk.asking.hear(b"a sound", "audio/mp4", "en", MEERA) == words

    run(walk, sarvam=AtTheShelf(hearings=[SimpleNamespace(transcript=came)]))


@pytest.mark.parametrize("wrong", [refused(400), refused(500), (100, None), httpx.ReadTimeout("no")])
def test_no_words_came_is_said_within_ten_seconds(run, wrong):  # noqa: F811
    async def walk(desk):
        began = now()
        assert await desk.asking.hear(b"a sound", "audio/ogg", "en", MEERA) is None and now() - began <= 10.01

    run(walk, sarvam=AtTheShelf(hearings=[wrong]))
