"""A club from the first line of Night One to the end of Night Two, and what becomes of it when somebody new comes: two phones, then a third, every step pressed and no page loaded again.
The real server, the real page and the real Svaram, with a made-up LiveKit and a made-up Sarvam. Night One is read from line 4 to 13, Night Two from 14 to 21."""

import json
import sqlite3

import pytest

from server.live import Times
from tests.made_night import CALLED, LINES, LINES_OF_TWO, WHO_IN_TWO
from tests.phone import of_night
from tests.walk import TYPED, answered, browser, reading, walk  # noqa: F401

pytestmark = pytest.mark.browser
BHIKA = {"en": "Bhika", "kn": "ಭಿಕಾ"}  # he is in Night Two alone
IN_THE_BOOK = "An answer out of the book."
FETCHED = "performance.getEntriesByType('resource').map((one) => new URL(one.name).pathname)"


def name_of_two(phone):
    return f"{phone.words['alone']['nights'][1]} · {CALLED[phone.language]}"


def fetched_of_two(phone):
    return [address for address in phone.ask_js(FETCHED) if "/2/" in address or "made-up-two" in address]


def states(phone):
    """What the server has told of them, since they are somebody."""
    return [message for message in map(json.loads, phone.told) if message["t"] == "state" and message["you"]]


def was_told_nothing_of_two(phone):
    told, seen = "".join(phone.told), phone.shown[1]
    for word in (CALLED[phone.language], BHIKA[phone.language], *LINES_OF_TWO[phone.language].values(), phone.words["alone"]["nights"][1]):
        assert word not in told and word not in seen, word
    assert max(line for state in states(phone) for line in (state["you"]["line"], *(one["line"] for one in state["people"]))) <= 13
    assert fetched_of_two(phone) == []


def comes_to_the_end(phone, number):
    phone.wait_until(lambda: phone.place() == "ended", 25, f"the end of night {number}")
    phone.sees(of_night(phone.word("the_end")[0], phone.words, number))
    phone.is_clean(*TYPED)


def goes_and_comes_in_again(phone):
    phone.tap("enough_today")
    phone.wait_until(lambda: phone.place() == "door", why="on the club's page")
    phone.tap("come_in")
    phone.wait_until(lambda: phone.place() == "room", why="in the room again")


def hears(phone, address):
    phone.wait_until(lambda: phone.place() == "reading" and (phone.book() or {}).get("playing"), why="the book is heard")
    assert phone.book()["src"] == address


def furthest(path):
    with sqlite3.connect(path) as db:
        return dict(db.execute("SELECT id, furthest FROM people"))


@pytest.mark.parametrize("walk", [Times(count=2.0)], indirect=True)
def test_two_finish_night_one_together_go_on_into_night_two_and_a_third_one_begins_with_night_one(walk, tmp_path, made_night):  # noqa: F811
    path = tmp_path / "club.db"
    raj, amma = phones = reading(walk)  # Kannada, and English
    loaded = []
    for phone in phones:
        phone.page.on("domcontentloaded", lambda page: loaded.append(page.url))
        assert phone.book()["src"] == f"/sound/{phone.language}.m4a"
    for phone in phones:
        comes_to_the_end(phone, 1)
        was_told_nothing_of_two(phone)
    assert set(furthest(path).values()) == {13}

    # The room is in Night Two, for both.
    for phone in phones:
        goes_and_comes_in_again(phone)
    for phone in phones:
        phone.sees(name_of_two(phone))
        assert phone.state()["night"]["number"] == 2 and not phone.state()["night"]["waits"]
        phone.is_clean(*TYPED)
    raj.tap("start_book")
    amma.sees(name_of_two(amma))
    for phone in phones:
        hears(phone, f"/sound/2/{phone.language}.m4a")
        assert next(state["you"]["line"] for state in states(phone) if state["you"]["place"] == "reading" and state["night"]["number"] == 2) == 14

    # One stops, the other asks for herself.
    raj.tap("label.stop_for_me")
    raj.sees(LINES_OF_TWO["kn"][raj.state()["you"]["line"]])
    raj.sees(CALLED["kn"])
    check, writing = answered(IN_THE_BOOK)
    walk.sarvams[2].checks.append(check)
    walk.sarvams[2].writings.append(writing)
    amma.tap("ask_for_me")
    amma.wait_until(lambda: amma.ask_js("() => window.madeCall?.rooms.size") == 1, why="in a call of their own")
    assert amma.ask_js("text => window.madeCall.say(text)", "Who rowed the boat?") == 1
    amma.sees(IN_THE_BOOK, timeout=9000)
    asked, given = amma.state()["you"]["line"], walk.sarvams[2].everything_asked
    assert 14 <= asked < 21 and WHO_IN_TWO in given and LINES["en"][4] in given and LINES_OF_TWO["en"][14] in given
    assert not [line for line in range(asked + 1, 22) if LINES_OF_TWO["en"][line] in given], "nothing after her line"
    amma.is_clean(*TYPED, "Who rowed the boat?")
    amma.tap("and_then")
    hears(amma, "/sound/2/en.m4a")

    # They stop and talk.
    amma.tap("stop_and_talk")
    raj.sees_word("wants_to_talk", name=raj.word("guest"))
    raj.tap("join")
    for phone in phones:
        phone.wait_until(lambda phone=phone: phone.place() == "room" and phone.state()["discussion"], why="in the talk")
    line = amma.state()["discussion"]["line"]
    assert 14 <= line == min(furthest(path).values()) == raj.state()["discussion"]["line"]
    raj.tap("and_then")
    hears(raj, "/sound/2/kn.m4a")
    amma.sees_word("over.one_left")
    amma.sees(CALLED["en"])
    amma.tap("and_then")

    # To its end; each gets its three cards, and none of Night One's.
    one, two = [made_night.numbered(number).cards() for number in (1, 2)]
    for phone in phones:
        comes_to_the_end(phone, 2)
        phone.page.locator('button[data-press="cards"]').wait_for()
        phone.page.wait_for_timeout(850)
        phone.page.locator('button[data-press="cards"]').click()
        phone.sees(two[0].question[phone.language])
        assert one[0].question[phone.language] not in phone.shown[1]
    assert set(furthest(path).values()) == {21}

    # Somebody new comes: Night One once more, and nobody but those who have heard it is told why.
    for phone in phones:
        phone.tap("label.back")
        goes_and_comes_in_again(phone)
        phone.sees(name_of_two(phone))
    farida = walk.phone("en")
    farida.open(walk.link)
    farida.comes_to_the_door()
    farida.tap("come_in")
    farida.wait_until(lambda: farida.place() == "room", why="in the room")
    for phone in phones:
        phone.sees(phone.word("not_everybody", night=phone.words["alone"]["nights"][0]))
        assert name_of_two(phone) not in phone.shown[1]
        phone.is_clean(*TYPED)
    assert farida.word("not_everybody", night=farida.words["alone"]["nights"][0]) not in farida.shown[1]
    farida.tap("start_book")
    for phone in (*phones, farida):
        hears(phone, f"/sound/{phone.language}.m4a")
        assert phone.state()["night"] == {"number": 1, "called": None, "waits": False}
    farida.wait_until(lambda: farida.state()["you"]["line"] >= 6, why="she hears it")
    was_told_nothing_of_two(farida)
    assert set(furthest(path).values()) >= {21} and min(furthest(path).values()) >= 6
    assert loaded == []
