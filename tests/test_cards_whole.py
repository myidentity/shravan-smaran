"""The server with the real answers in writing behind it; only Sarvam, its voice and LiveKit are stand-ins. From a question asked aloud to its card, said."""

import asyncio
import logging
import time

import pytest

from book.cards import SIDES
from book.prices import speech_cost
from livekit import rtc
from server.app import LIVE
from server.limits import Limits
from server.store import Store
from tests.made_night import LINES
from tests.server_cards import FRIDAY, asked
from tests.server_club import Clock
from tests.server_web import running
from tests.test_cards_pages import CALM, her_cards, rested, to_the_end, told
from tests.worker_stand_ins import Sarvam, purse_in
from worker.written import WrittenAnswers

ALOUD, SECRET = "She had been clinging to her.", "zibbledorf"
A_DAY = 24 * 3600


class SlowVoice:
    """Its first sound comes after one second, and the rest a good while later."""

    def __init__(self, first=1.0, rest=3.0):
        self.asked, self.first, self.rest = [], first, rest

    async def __call__(self, text, language):
        self.asked.append(text)
        for wait in (self.first, self.rest):
            await asyncio.sleep(wait)
            yield rtc.AudioFrame(b"\x01\x00" * 2400, 24_000, 1, 2400)


class App:
    """What a test starts the server with; the same store and ledger each time."""

    def __init__(self, folder, night, **about):
        self.folder, self.night, self.clock = folder, night, Clock(FRIDAY)
        self.sarvam, self.voice, self.about, self.club = Sarvam(), SlowVoice(), about, None

    def start(self):
        answers = WrittenAnswers(
            db_path=self.folder / "club.db", night=self.night, client=self.sarvam, purse=purse_in(self.folder), limits=Limits(**self.about),
            clock=self.clock, synthesize=self.voice,
        )  # fmt: skip
        return running(self.folder, self.night, times=CALM, clock=self.clock, club=self.club, written=answers)

    async def back(self, server, page):
        """The same browser, the day it is now."""
        page = await (server.alone if page.link is None else server.browser)(like=page)
        assert (await page.hello())["t"] == "ok"
        return page


@pytest.fixture
def app(tmp_path, made_night):
    app = App(tmp_path, made_night)
    store = Store(tmp_path / "club.db")
    app.club = store.make_club("Sunanda", "The well readers", None, made_night.first, 0.0)
    store.close()
    return app


async def until_asked_again(server):
    async with asyncio.timeout(5):
        while server.stored("SELECT count(*) FROM questions WHERE again IS NULL OR again = 'begun'") != [(0,)]:
            await asyncio.sleep(0.02)


async def heard(server, path, about):
    """(seconds to the first sound, everything)"""
    began = time.monotonic()
    async with server.http.get(server.address + path) as answer:
        about.append(answer.status)
        first = await answer.content.readany()
        came = time.monotonic() - began
        return came, first + await answer.content.read()


@pytest.mark.parametrize("kind", ["by ear", "in a club"])
async def test_from_a_question_asked_aloud_to_its_card_on_the_next_day(app, kind, caplog):
    caplog.set_level(logging.DEBUG)
    async with app.start() as server:
        page = await rested(await to_the_end(server, kind), kind)
        person = server.stored("SELECT max(id) FROM people")[0][0]
        asked(server.app[LIVE].store.db, person, f"Where is the {SECRET}?", app.clock(), way="ear", answer=ALOUD)
        await her_cards(page)
        assert app.sarvam.asked_to_write == [] and told(page)[-1]["next"] is None
    app.clock.now += A_DAY
    async with app.start() as server:
        page = await app.back(server, page)
        await until_asked_again(server)
        card = (await her_cards(page))["cards"][-1]
        assert (card["from"], card["question"]) == ("own", f"Where is the {SECRET}?")
        assert (card["answer"], card["quote"], card["asked"]) == ("He hid it under the mat.", LINES["en"][5], {"days": 1, "weekday": 4})
        assert ALOUD not in app.sarvam.everything_asked
        paid = purse_in(app.folder).spent()
        for _ in range(2):
            page = await app.back(server, page)
        await asyncio.sleep(0.3)
        assert purse_in(app.folder).spent() == paid and len(app.sarvam.asked_to_write) == 1, "once, and never again"
    assert SECRET not in caplog.text and "clinging" not in caplog.text


async def test_the_first_sound_of_a_card_is_there_within_a_second_and_a_half_of_the_press(app):
    async with app.start() as server:
        page = await rested(await to_the_end(server, "by eye"), "by eye")
        asked(server.app[LIVE].store.db, page.number, "Where is the key?", app.clock())
        app.clock.now += A_DAY
        sounds = (await her_cards(page))["cards"][-1]["sounds"]
        before, statuses = purse_in(app.folder).spent(), []
        (front, _), (back, _), (twice, _) = await asyncio.gather(*(heard(server, sounds[side], statuses) for side in ("front", "back", "back")))
        assert 1.0 <= max(front, back, twice) < 1.5 and statuses == [200] * 3
        assert sorted(app.voice.asked) == sorted(["Where is the key?", f"Under the mat. {LINES['en'][5]}"]), "each is made once"
        assert purse_in(app.folder).spent() - before == pytest.approx(speech_cost(sum(map(len, app.voice.asked))))


async def test_used_up_the_sound_of_her_own_card_ends_and_the_card_stands_as_ever(app):
    app.about = {"rupees_a_person": 0.0001}
    async with app.start() as server:
        page = await rested(await to_the_end(server, "by eye"), "by eye")
        asked(server.app[LIVE].store.db, page.number, "Where is the key?", app.clock())
        app.clock.now += A_DAY
        told_now = await her_cards(page)
        *night, own = told_now["cards"]
        assert told_now["aloud"] is False and own["sounds"] == {"front": None, "back": None} and own["answer"] == "Under the mat."
        assert night[0]["sounds"]["front"] and (await heard(server, night[0]["sounds"]["front"], []))[1]
        word, statuses = server.stored("SELECT card_word FROM questions")[0][0], []
        for side in SIDES:
            await heard(server, f"/said/{word}/{side}", statuses)
        assert statuses == [503, 503] and app.voice.asked == []
        assert (await page.press("remembered", card=own["number"]))["t"] == "ok"


@pytest.mark.parametrize("path", ["/said/another-word/front", "/said/another-word/side", "/said/%E0%B2%95/front", "/said/a/front/back", "/said//front"])
async def test_an_address_of_no_card_is_not_found(app, path):
    async with app.start() as server:
        async with server.http.get(server.address + path) as answer:
            assert answer.status == 404


async def test_a_question_that_is_typed_while_others_are_asked_again_is_answered_first(app):
    async with app.start() as server:
        page = await rested(await to_the_end(server, "by eye"), "by eye")
        for number in range(5):
            asked(server.app[LIVE].store.db, page.number, f"Question {number}?", app.clock(), way="ear")
        page = await app.back(server, page)
        await page.press("go_on", way="eye")
        assert (await page.ask_in_writing(1, "Who hid it?"))["kind"] == "answer"
        assert server.stored("SELECT count(*) FROM questions WHERE again IS NOT NULL")[0][0] <= 2, "the others wait behind it"
        await until_all_but_typed(server)
        assert app.sarvam.too_many == 0


async def until_all_but_typed(server):
    async with asyncio.timeout(10):
        while server.stored("SELECT count(*) FROM questions WHERE again = 'answer'") != [(5,)]:
            await asyncio.sleep(0.02)


async def test_a_second_person_who_finishes_costs_no_request_and_no_row_in_the_ledger(app):
    async with app.start() as server:
        for person in ("the first", "the second"):
            page = await rested(await to_the_end(server, "by ear"), "by ear")
            await asyncio.sleep(0.3)
            assert (app.sarvam.asked_to_check, app.sarvam.asked_to_write, app.voice.asked) == ([], [], []), f"a request was made for {person}"
            cards = (await her_cards(page))["cards"]
            async with server.http.get(server.address + cards[0]["sounds"]["front"]) as answer:
                assert len(cards) == 3 and answer.status == 200 and await answer.read(), "and she hears one: the same file for everybody"
        await asyncio.sleep(0.3)
        assert (app.sarvam.asked_to_check, app.sarvam.asked_to_write, app.voice.asked) == ([], [], [])
        ledger = app.folder / "ledger.jsonl"
        assert not ledger.exists() or ledger.read_text() == "", "the cards of the night are the book's: nobody pays for getting them"
