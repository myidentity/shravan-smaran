"""From the last line to the third time a card comes back: the real server, the real making on stand-ins, one store."""

import asyncio
import json
import re
from contextlib import asynccontextmanager
from datetime import datetime

from server.app import CARDS
from server.db import open_db
from server.hour import INDIA
from tests.made_night import LINES
from tests.made_talk import talk_in
from tests.server_club import Clock
from tests.server_web import running
from tests.smaran_stand_ins import CardModels, asks
from tests.test_server_watch import QUICK, finished
from tests.worker_stand_ins import purse_in
from worker.smaran import maker


def moment(text):
    return datetime.fromisoformat(text).replace(tzinfo=INDIA).timestamp()


@asynccontextmanager
async def making(server, night, folder, models):
    """The worker's program beside the server, for as long as this lasts."""
    task = asyncio.create_task(maker.keep_making(open_db(server.db_path), night, models, purse_in(folder)))
    try:
        yield
    finally:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)


async def cards_of(browser):
    """What the page is told when it opens its cards."""
    assert (await browser.press("cards"))["t"] == "ok"
    return newest(browser)


def newest(browser):
    return [message["cards"] for message in browser.told if message["t"] == "cards"][-1]


async def test_from_the_nights_end_to_the_third_time_a_card_comes_back(tmp_path, made_night, monkeypatch):
    monkeypatch.setattr(maker, "LOOKS_EVERY", 0.02)
    clock, models = Clock(moment("2026-12-25 22:00")), CardModels()
    async with running(tmp_path, made_night, times=QUICK) as server:
        server.app[CARDS].clock = clock
        anna = await finished(server, name="Anna")
        bina = await finished(server, language="kn", name="Bina")
        assert anna.state["cards"]["night"] == "wanted"
        db = open_db(server.db_path)
        asks(db, bina.id, "ಕೀಲಿ ಎಲ್ಲಿದೆ?", "ಚಾಪೆಯ ಕೆಳಗೆ.")
        async with making(server, made_night, tmp_path, models):
            for one in (anna, bina):
                await one.until(lambda state: state["cards"] == {"has": True, "night": "made"})
            talk_in(db, 1, (anna.id, bina.id))
            hers, his = await cards_of(bina), await cards_of(anna)
            while len(hers) < 6 or len(his) < 6:
                await asyncio.sleep(0.05)
                hers, his = await cards_of(bina), await cards_of(anna)
        assert [card["from"] for card in hers] == ["night"] * 4 + ["discussion"] * 2
        assert not re.search("[A-Za-z]", words(hers)) and not re.search("[\u0900-\u0dff]", words(his))
        assert hers[0]["quote"] == LINES["kn"][5] and his[0]["quote"] == LINES["en"][5]
        assert not {card["number"] for card in hers} & {card["number"] for card in his}
        number = hers[0]["number"]
        for press in ({"t": "got_it"}, {"t": "read_card", "side": "idea"}):
            assert (await anna.press(card=number, **press))["t"] == "sorry", "it is Bina's"
        assert (await bina.press("got_it", card=number))["t"] == "ok"
        assert (newest(bina)[0]["state"], newest(bina)[0]["in_ms"]) == ("waiting", 7 * 3600 * 1000)
        secret, club = bina.secret, (server.link, server.key)

    async with running(tmp_path, made_night, times=QUICK, club=club) as server:
        server.app[CARDS].clock = clock
        bina = await server.browser()
        bina.secret = secret
        await bina.hello()
        for when, press, days in (
            ("2026-12-26 05:00", "forgot", None),
            ("2026-12-26 05:10", "remembered", 1),
            ("2026-12-27 05:00", "remembered", 3),
        ):
            clock.now = moment(when)
            assert (await cards_of(bina))[0]["state"] == "due"
            assert [(await bina.press(press, card=number))["t"] for _ in range(2)] == ["ok", "sorry"]
            assert newest(bina)[0]["in_ms"] == (600 if days is None else day_seconds(clock.now, days)) * 1000
    assert len(models.asked_to_write) == 3, "a night for each, and one discussion"


def words(cards):
    """All that can be read on them."""
    return json.dumps([[card[part] for part in ("quote", "question", "title", "points")] for card in cards], ensure_ascii=False)


def day_seconds(now, days):
    """From now to five in the morning, `days` after today."""
    today = datetime.fromtimestamp(now, INDIA).replace(hour=5, minute=0, second=0)
    return today.timestamp() + days * 86_400 - now
