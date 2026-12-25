"""Her cards on her page: when it is told of them, when it is told again, and that nobody else ever is. Alone and in a club."""

import asyncio
import logging

import pytest

from server.app import LIVE
from server.live import Times
from tests.made_night import LAST
from tests.server_cards import FRIDAY, AskedAgain, asked, moment
from tests.server_cards import again as came_again
from tests.server_club import Clock
from tests.server_web import running

CALM = Times(count=0.02, leaves_room=60, left_out=60)
LOOKING = Times(count=0.02, leaves_room=60, left_out=60, look_again=0.1)
NONE = {"has": False, "today": False}
THERE = {"has": True, "today": True}
SECRET = "zibbledorf"
KINDS = ["by ear", "by eye", "in a club"]


@pytest.fixture
def clock():
    return Clock(FRIDAY)


async def to_the_end(server, kind, language="en", last=LAST):
    """Somebody whose book has come to this line."""
    if kind == "in a club":
        page = await server.guest(language)
        await page.press("start")
        server.app[LIVE].clock.now += 1  # the clock of these tests stands still; the count is over
        await page.until_place("reading")
    else:
        page = await server.reader("eye" if kind == "by eye" else "ear", language)
    if kind == "by eye":
        await page.view(4, last)
    else:
        await page.send(t="at", line=last)
    await page.press("here")
    return page


async def rested(page, kind):
    """Where cards are pressed: at the end, or with the text."""
    if kind != "by eye":
        assert (await page.press("ended"))["t"] == "ok"
    return page


async def her_cards(page):
    """What the page is told when it asks for them."""
    assert (await page.press("cards"))["t"] == "ok"
    return told(page)[-1]


def told(page):
    return [message for message in page.told if message["t"] == "cards"]


def number_of(server, page):
    return page.number if hasattr(page, "number") else page.id


# When she gets them


@pytest.mark.parametrize("kind", KINDS)
async def test_one_line_before_the_last_she_is_told_no_word_and_at_the_last_that_they_are_there(tmp_path, made_night, clock, kind):
    async with running(tmp_path, made_night, times=CALM, clock=clock) as server:
        page = await to_the_end(server, kind, last=LAST - 1)
        assert page.state["cards"] == NONE and server.stored("SELECT * FROM my_cards") == []
        if kind == "by eye":
            await page.view(LAST - 1, LAST)
        else:
            await page.send(t="at", line=LAST)
        await page.press("here")
        assert page.state["cards"] == THERE and len(server.stored("SELECT * FROM my_cards")) == 3
        assert told(page) == [], "the cards themselves only when the page asks for them"


@pytest.mark.parametrize("kind", KINDS)
async def test_the_three_come_when_the_page_asks_and_a_second_hearing_brings_no_more(tmp_path, made_night, clock, kind):
    async with running(tmp_path, made_night, times=CALM, clock=clock) as server:
        page = await rested(await to_the_end(server, kind), kind)
        first = await her_cards(page)
        assert (first["finished"], first["next"], [card["question"] for card in first["cards"]]) == (
            True, None, ["Where did Shyam hide the key?", "What did the rain do that night?", "What was the key for?"],
        )  # fmt: skip
        if kind != "in a club":
            await page.press("restart", way="ear")
            await page.send(t="at", line=LAST)
            await page.press("ended")
            assert await her_cards(page) == first
        assert len(server.stored("SELECT * FROM my_cards")) == 3


@pytest.mark.parametrize("alone", [True, False])
async def test_whoever_finished_without_getting_them_has_them_at_the_next_hello(tmp_path, made_night, clock, alone):
    async with running(tmp_path, made_night, times=CALM, clock=clock) as server:
        page = await server.reader("eye") if alone else await server.guest()
        server.app[LIVE].store.write("UPDATE people SET furthest = ?", LAST)
        page = await (server.alone if alone else server.browser)(like=page, word=page.word)
        assert (await page.hello(fresh=False))["t"] == "ok" and page.state["cards"] == THERE


async def test_before_the_end_a_page_that_asks_is_told_that_nothing_is_there(tmp_path, made_night, clock):
    async with running(tmp_path, made_night, clock=clock) as server:
        assert await her_cards(await server.reader("eye")) == {"t": "cards", "finished": False, "next": None, "aloud": True, "day": "2027-01-15", "cards": []}


async def test_before_she_is_anybody_there_is_no_card(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await server.alone()
        await page.hello()
        assert page.state["cards"] == NONE and (await page.press("cards"))["t"] == "sorry"


# The presses


@pytest.mark.parametrize("kind", KINDS)
async def test_every_press_is_answered_with_the_cards_as_they_are_now_and_then_with_ok(tmp_path, made_night, clock, kind):
    async with running(tmp_path, made_night, times=CALM, clock=clock) as server:
        page = await rested(await to_the_end(server, kind), kind)
        first, second, third = (card["number"] for card in (await her_cards(page))["cards"])
        for press, about, left in (("remembered", {"card": first}, [second, third]), ("forgot", {"card": second}, [third]), ("not_today", {}, [])):
            before = len(page.told)
            assert (await page.press(press, **about))["t"] == "ok"
            assert [message["t"] for message in page.told[before:]] == ["cards", "reader" if page.link is None else "state", "ok"]
            assert [card["number"] for card in page.told[before]["cards"]] == left
        assert page.state["cards"] == {"has": True, "today": False} and told(page)[-1]["next"] == 1
        before = len(page.told)
        assert (await page.press("remembered", card=first))["t"] == "sorry" and len(page.told) == before + 1, "sent twice, it counts once"


@pytest.mark.parametrize("kind", KINDS)
async def test_a_line_that_dies_between_the_press_and_its_answer_leaves_a_press_that_counts_once(tmp_path, made_night, clock, kind):
    async with running(tmp_path, made_night, times=CALM, clock=clock) as server:
        page = await rested(await to_the_end(server, kind), kind)
        number = (await her_cards(page))["cards"][0]["number"]
        day = page.day_of_the_cards
        await page.send(t="remembered", n=99, card=number, day=day)
        await page.socket.close()
        same = await (server.alone if page.link is None else server.browser)(like=page, word=page.word)
        await same.hello(fresh=False)
        assert (await same.press("remembered", card=number, day=day))["t"] == "sorry"
        assert number not in [card["number"] for card in (await her_cards(same))["cards"]]
        assert server.stored("SELECT rung, pressed, due FROM my_cards WHERE number = ?", number) == [(1, "2027-01-15", "2027-01-18")]


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("press", ["remembered", "forgot", "not_today"])
async def test_a_press_on_what_was_shown_yesterday_counts_for_nothing(tmp_path, made_night, clock, kind, press):
    """A page without a line at midnight, or a press that was long on its way: the card may come today as well, and has not been looked at."""
    async with running(tmp_path, made_night, times=CALM, clock=clock) as server:
        page = await rested(await to_the_end(server, kind), kind)
        number = (await her_cards(page))["cards"][0]["number"]
        about = {} if press == "not_today" else {"card": number}
        yesterday, before = page.day_of_the_cards, server.stored("SELECT * FROM my_cards")
        clock.now += 24 * 60 * 60
        for day in (yesterday, None, 5):
            assert (await page.press(press, **about, day=day))["t"] == "sorry"
        assert server.stored("SELECT * FROM my_cards") == before
        await her_cards(page)
        assert page.day_of_the_cards != yesterday and (await page.press(press, **about))["t"] == "ok"


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("press", ["remembered", "forgot"])
async def test_a_card_of_somebody_else_cannot_be_pressed(tmp_path, made_night, clock, kind, press):
    async with running(tmp_path, made_night, times=CALM, clock=clock) as server:
        one, other = await rested(await to_the_end(server, kind), kind), await rested(await to_the_end(server, kind), kind)
        number, before = (await her_cards(one))["cards"][0]["number"], server.stored("SELECT * FROM my_cards")
        for whose in ({}, {"person": number_of(server, one)}, {"secret": one.secret}):
            assert (await other.press(press, card=number, **whose))["t"] == "sorry"
        assert server.stored("SELECT * FROM my_cards") == before


@pytest.mark.parametrize("kind", ["by ear", "in a club"])
async def test_no_card_is_pressed_while_the_book_is_read(tmp_path, made_night, clock, kind):
    async with running(tmp_path, made_night, times=CALM, clock=clock) as server:
        page = await to_the_end(server, kind)
        for press in ("cards", "not_today"):
            assert (await page.press(press))["t"] == "sorry"
        assert told(page) == []


@pytest.mark.parametrize("kind", KINDS)
async def test_a_page_that_has_left_is_told_no_more_until_it_asks_again(tmp_path, made_night, clock, kind):
    async with running(tmp_path, made_night, times=LOOKING, clock=clock) as server:
        page = await rested(await to_the_end(server, kind), kind)
        await her_cards(page)
        await page.press("not_today")
        await page.press("leave")
        count = len(told(page))
        clock.now += 24 * 3600
        await asyncio.sleep(0.25)
        await page.press("here")
        assert page.state["cards"] == THERE and len(told(page)) == count, "they have come back, and only the dot says so"
        assert len((await her_cards(page))["cards"]) == 3


# Nobody else


async def test_the_others_of_the_club_are_told_nothing_not_even_an_empty_word(tmp_path, made_night, clock):
    async with running(tmp_path, made_night, times=CALM, clock=clock) as server:
        page = await to_the_end(server, "in a club", last=LAST - 1)
        other = await server.guest()
        await page.send(t="at", line=LAST)
        await other.until(lambda state: state["people"][0]["line"] == LAST)
        assert "cards" not in str(other.state["people"]) and other.state["cards"] == NONE
        await page.press("ended")
        await other.until(lambda state: state["people"][0]["place"] == "ended")
        before = len(other.told)
        for card in (await her_cards(page))["cards"]:
            await page.press("remembered", card=card["number"])
        await page.press("not_today")
        assert await other.heard_since(before) == [] and told(other) == []


# The day turns, and what comes meanwhile


@pytest.mark.parametrize("kind", KINDS)
async def test_the_day_turns_on_a_page_that_stays_open(tmp_path, made_night, clock, kind):
    async with running(tmp_path, made_night, times=LOOKING, clock=clock, written=AskedAgain()) as server:
        page = await rested(await to_the_end(server, kind), kind)
        clock.now = moment("2027-01-15T23:59:59")
        await page.press("cards")
        await page.press("not_today")
        asked(server.app[LIVE].store.db, number_of(server, page), "Where is the key?", moment("2027-01-15T23:50"))
        await asyncio.sleep(0.25)
        await page.press("here")
        assert page.state["cards"] == {"has": True, "today": False} and told(page)[-1]["cards"] == []
        count = len(told(page))
        clock.now = moment("2027-01-16T00:00:00")
        async with asyncio.timeout(3):
            while len(told(page)) == count or not page.state["cards"]["today"]:
                await page.next()
        assert [card["question"] for card in told(page)[-1]["cards"]][-1] == "Where is the key?" and len(told(page)[-1]["cards"]) == 4
        assert told(page)[-1]["cards"][-1]["sounds"]["front"].startswith("/said/")
        await asyncio.sleep(0.25)
        await page.press("here")
        assert len(told(page)) == count + 1, "the clock alone makes no news"


@pytest.mark.parametrize("alone", [True, False])
async def test_what_was_answered_aloud_is_asked_again_at_the_next_hello_and_its_card_comes_by_itself(tmp_path, made_night, clock, alone):
    async with running(tmp_path, made_night, times=CALM, clock=clock, written=AskedAgain()) as server:
        page = await rested(await to_the_end(server, "by ear" if alone else "in a club"), "by ear")
        db, person = server.app[LIVE].store.db, number_of(server, page)
        number = asked(db, person, "Where is the key?", clock(), way="ear")
        await her_cards(page)
        assert server.written.again == [], "not on the page on which she has finished"
        clock.now += 24 * 3600
        page = await (server.alone if alone else server.browser)(like=page, word=page.word)
        await page.hello()
        assert server.written.again == [(person, [number])]
        if page.state["you"]["place"] != "door":
            assert page.state["you"]["place"] == "ended"
        assert [card["from"] for card in (await her_cards(page))["cards"]] == ["night"] * 3
        came_again(db, number, again="answer", again_text="Under the mat.", again_line=5)
        server.written.told()
        assert [card["from"] for card in (await page_told(page, "cards"))["cards"]] == ["night"] * 3 + ["own"]


async def page_told(page, t):
    while (message := await page.next())["t"] != t:
        pass
    return message


async def test_a_page_that_is_gone_when_the_answer_comes_is_no_fault(tmp_path, made_night, clock, caplog):
    async with running(tmp_path, made_night, times=CALM, clock=clock, written=AskedAgain()) as server:
        page = await rested(await to_the_end(server, "by ear"), "by ear")
        asked(server.app[LIVE].store.db, page.number, "Where?", clock(), way="ear")
        page = await server.alone(like=page, word=page.word)
        await page.hello()
        await page.socket.close()
        await asyncio.sleep(0.05)
        server.written.told()
    assert "Traceback" not in caplog.text


async def test_when_the_reading_aloud_is_used_up_the_cards_stand_as_ever(tmp_path, made_night, clock):
    async with running(tmp_path, made_night, times=CALM, clock=clock, written=AskedAgain()) as server:
        page = await rested(await to_the_end(server, "by eye"), "by eye")
        asked(server.app[LIVE].store.db, page.number, "Where?", clock())
        clock.now += 24 * 3600
        server.written.used_up = "talk"
        told_now = await her_cards(page)
        assert told_now["aloud"] is False and [card["from"] for card in told_now["cards"]] == ["night"] * 3 + ["own"]
        assert told_now["cards"][0]["sounds"]["front"] == "/card-sound/en/1/front.m4a"
        assert told_now["cards"][-1]["sounds"] == {"front": None, "back": None}


# What is kept


@pytest.mark.parametrize("kind", KINDS)
async def test_the_days_go_on_when_the_server_is_started_anew_between_them(tmp_path, made_night, clock, kind):
    club, pages, came = None, None, []
    for days in (0, 3, 7, 16, 35, 35):
        clock.now += days * 24 * 3600
        async with running(tmp_path, made_night, times=CALM, clock=clock, club=club) as server:
            club = (server.link, server.key)
            if pages is None:
                page = await rested(await to_the_end(server, kind), kind)
            else:
                page = await (server.alone if page.link is None else server.browser)(like=pages, word=pages.word)
                await page.hello()
            pages = page
            cards = (await her_cards(page))["cards"]
            came.append([card["back_in"] for card in cards])
            for card in cards:
                await page.press("remembered", card=card["number"])
            assert told(page)[-1]["next"] == cards[0]["back_in"]
    assert came == [[3] * 3, [7] * 3, [16] * 3, [35] * 3, [35] * 3, [35] * 3]


async def test_none_of_her_words_is_in_the_servers_log(tmp_path, made_night, clock, caplog):
    caplog.set_level(logging.DEBUG)
    async with running(tmp_path, made_night, times=CALM, clock=clock, written=AskedAgain()) as server:
        page = await rested(await to_the_end(server, "by eye"), "by eye")
        asked(server.app[LIVE].store.db, page.number, f"What is a {SECRET}?", clock(), answer=f"A {SECRET} is a well.")
        clock.now += 24 * 3600
        card = (await her_cards(page))["cards"][-1]
        assert SECRET in card["question"] and SECRET in card["answer"]
        await page.press("forgot", card=card["number"])
        await page.press("remembered", card=card["number"])
        assert SECRET not in str([message for message in page.told if message["t"] != "cards"])
        assert SECRET not in str(server.stored("SELECT * FROM my_cards"))
    assert SECRET not in caplog.text and not any(SECRET in repr(vars(record)) for record in caplog.records)
