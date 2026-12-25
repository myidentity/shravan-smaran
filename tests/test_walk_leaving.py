"""Three of a club that was started on the page, and how they leave it one after the other, she who started it first, on the real pages and the real server without a reload: nobody else's
page breaks, somebody else starts things then, one who comes back by the same invitation is who she was, and after the last one the invitation opens nothing."""

import sqlite3

import pytest

from server.live import Times
from tests.made_call import running
from tests.page_leaving_screens import PRESS_LEAVE
from tests.starting_walk import Phone, takes_a_name
from tests.test_walk_starting import GUEST, HOST, READER, at_her_club, she_starts_it
from tests.walk import browser  # noqa: F401
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser


@pytest.fixture(params=["en", "kn"])
def three(request, tmp_path, made_night, browser):  # noqa: F811
    with running(tmp_path, made_night, lambda person: Sarvam(), times=Times(count=1.5)) as app:
        app.path = tmp_path / "club.db"
        typed = [HOST, GUEST, READER, "Our street"]
        phones = [Phone(browser, code, typed) for code in (request.param, {"en": "kn", "kn": "en"}[request.param], request.param)]
        yield app, *phones
        errors = [error for phone in phones for error in phone.errors]
        for phone in phones:
            phone.close()
    assert errors == []


def test_they_leave_one_after_the_other_and_one_comes_back(three):
    app, asha, meera, nikhil = three
    invitation = she_starts_it(app, asha)
    at_her_club(asha)
    takes_a_name(meera, invitation, GUEST, HOST)
    takes_a_name(nikhil, invitation, READER, HOST)
    for phone in (meera, nikhil):
        phone.at_the_clubs_page()
    she_stands_in_mid_book(app)
    leaves(asha)
    somebody_else_starts_things_now(meera, nikhil)
    leaves(meera)
    nikhil.wait_until(lambda: nikhil.state()["you"]["inviter"], why="he is the only one left")
    nikhil.clean()
    she_reads_on_alone_from_where_she_was(meera)
    she_comes_back_as_who_she_was(meera, invitation)
    nikhil.wait_until(lambda: [one["in"] for one in nikhil.state()["page"]["people"]] == [True], why="her name waits no more")
    leaves(meera)
    leaves(nikhil)
    the_invitation_opens_nothing(asha, invitation)


def she_stands_in_mid_book(app):
    with sqlite3.connect(app.path) as db:
        db.execute("UPDATE people SET line = 6, furthest = 7 WHERE name = ?", (GUEST,))


def leaves(phone):
    phone.page.wait_for_timeout(850)
    phone.page.evaluate(PRESS_LEAVE)
    phone.page.locator("main.leaving").wait_for()
    assert phone.heading() == phone.words["leaving"]["question"]
    phone.clean()
    phone.press("leave_sure")
    phone.wait_until(lambda: phone.state() and phone.state()["t"] == "reader" and phone.state()["you"], why="at her own book, and somebody there")
    assert phone.loaded[-1] == "/" and phone.ask_js("() => Object.keys(localStorage).filter((name) => name.startsWith('club:'))") == ["club:/"]
    phone.clean()


def somebody_else_starts_things_now(meera, nikhil):
    for phone in (meera, nikhil):
        phone.wait_until(lambda phone=phone: phone.state()["club"]["inviter"]["name"] == GUEST, why="Meera came first")
        assert HOST not in phone.others() and phone.page.locator("main.our-club").count() == 1
        phone.clean()
    meera.button("send").wait_for()
    assert meera.state()["you"]["inviter"] and not nikhil.state()["you"]["inviter"]


def she_reads_on_alone_from_where_she_was(meera):
    you = meera.state()["you"]
    assert (you["line"], you["furthest"]) == (6, 7) and meera.state()["club_light"] is False


def she_comes_back_as_who_she_was(meera, invitation):
    meera.open(invitation)
    meera.page.locator(".even").wait_for()
    meera.press("it_was_me")
    meera.page.locator(".whom button", has_text=GUEST).click()
    meera.says_this_is_me()
    meera.wait_until(lambda: meera.state()["t"] == "state" and meera.state()["you"], why="somebody of the club again")
    you = meera.at_the_clubs_page()["you"]
    assert (you["name"], you["line"], you["colour"], you["inviter"]) == (GUEST, 6, 1, False)


def the_invitation_opens_nothing(asha, invitation):
    asha.open(invitation)
    asha.sees(asha.word("no_club")[0])
    asha.clean()
