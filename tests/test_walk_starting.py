"""A club, from "Start a club of your own" to the room in which all of them are, on three phones and without a reload: the real pages and the real server. One of the two guests has
read alone on her phone before, and brings her place along."""

import json
import re

import pytest

from server.live import Times
from tests.club_phone import ClubPhone
from tests.made_call import LIBRARY, running
from tests.walk import FONTS
from tests.walk import browser  # noqa: F401
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
HOST, GUEST, READER = "Asha", "Meera", "Nikhil"
BLOCKS = ("starting", "together", "alone", "evening")


class Phone(ClubPhone):
    def __init__(self, browser, language, typed):  # noqa: F811
        super().__init__(browser, language)
        self.typed = typed
        self.context.route("**/page/js/livekit.js", lambda route: route.fulfill(content_type="text/javascript", body=LIBRARY.read_text()))
        self.context.route(FONTS, lambda route: route.abort())
        self.context.add_init_script("Object.defineProperty(navigator, 'clipboard', { value: { writeText: async (text) => void (window.copied = text) } })")
        self.loaded = []
        self.page.on("framenavigated", lambda frame: self.loaded.append(re.sub(r"^https?://[^/]+", "", frame.url)))

    def word(self, key, **values):
        for block in BLOCKS:
            found = self.words[block]
            for part in key.split("."):
                found = found.get(part) if isinstance(found, dict) else None
            if found is not None:
                return found.format(**values) if isinstance(found, str) else found
        raise KeyError(key)

    def press(self, name, value=None):
        """By what it does, where the word on it is somebody's name or stands on several."""
        button = self.page.locator(f'button[data-press="{name}"]' + ("" if value is None else f'[data-value="{value}"]')).first
        button.wait_for()
        self.page.wait_for_timeout(850)
        button.click()

    def clean(self):
        self.is_clean(*self.typed, *re.findall(r"https?://\S+|/c/\S+", self.shown[1]))

    def heading(self):
        return " ".join(self.page.locator("h1").first.inner_text().split())


@pytest.fixture(params=["en", "kn"])
def three(request, tmp_path, made_night, browser):  # noqa: F811
    with running(tmp_path, made_night, lambda person: Sarvam(), times=Times(count=1.5)) as app:
        typed = [HOST, GUEST, READER, "Our street"]
        phones = [Phone(browser, code, typed) for code in (request.param, "kn", "en")]
        yield app, *phones
        errors = [error for phone in phones for error in phone.errors]
        for phone in phones:
            phone.close()
    assert errors == []


def test_a_club_from_its_start_to_the_room_in_which_all_of_them_are(three):
    app, host, guest, reader = three
    invitation = she_starts_it(app, host)
    at_her_club(host)
    a_guest_takes_her_name(guest, invitation, host)
    who_has_read_alone_brings_her_place(app, reader, invitation)
    all_of_them_are_there(host, guest, reader)
    assert host.loaded == ["/club", "/c/" + invitation.rsplit("/", 1)[1]] and len(guest.loaded) == 1 and len(reader.loaded) == 2, "nothing was loaded anew"


def she_starts_it(app, host):
    host.open(f"{app.address}/club")
    host.tap("start_own")
    host.sees(host.word("ways")["together"][1])
    host.clean()
    host.tap("next")
    host.press("add_name")
    for name in (GUEST, READER):
        host.page.wait_for_timeout(850)  # nobody types faster
        host.page.keyboard.type(name)
        host.page.keyboard.press("Enter")
    host.clean()
    host.press("step_back")
    host.press("another_figure", 1)
    host.press("our_name")
    host.page.fill("#our-name", "Our street")
    host.press("name_done")
    host.press("when")
    host.press("day", 3)
    host.press("later")
    host.clean()
    host.tap("done")
    host.tap("send")
    host.page.locator(".notice", has_text=host.word("name_first")).wait_for()
    host.page.keyboard.type(HOST)
    host.clean()
    host.tap("send")
    host.page.locator(".to-copy").wait_for()
    host.clean()
    host.tap("copy")
    host.sees(host.word("copied"))
    said, address = host.ask_js("() => window.copied").split("\n")
    assert said == host.word("invitation", name=HOST, club="Our street") and re.fullmatch(re.escape(app.address) + r"/c/[\w-]{43}", address)
    assert host.ask_js("() => JSON.parse(localStorage.getItem('club:/')).secret") not in address
    return address


def at_her_club(host):
    host.tap("to_our_club")
    host.wait_until(lambda: host.state() and host.state()["you"] and host.place() == "door", why="on the club's page")
    state = host.state()
    assert (state["you"]["name"], state["you"]["inviter"], state["club"]["name"], state["club"]["hour"]["minute"]) == (HOST, True, "Our street", 30)


def a_guest_takes_her_name(guest, invitation, host):
    guest.open(invitation)
    guest.page.locator(".whom").wait_for()
    assert guest.heading() == guest.word("would_like", name=HOST)
    guest.clean()
    guest.page.locator('button[data-press="i_am"]', has_text=GUEST).click()
    guest.tap("come_in")
    guest.wait_until(lambda: guest.state()["you"], why="somebody of the club")
    assert (guest.state()["you"]["name"], guest.state()["you"]["colour"]) == (GUEST, 1)


def who_has_read_alone_brings_her_place(app, reader, invitation):
    reader.open(f"{app.address}/")
    reader.tap("read_to_me")
    reader.wait_until(lambda: reader.state()["you"] and reader.state()["you"]["line"] >= 6, 12, "the book is read to her")
    line = reader.state()["you"]["line"]
    reader.open(invitation)
    reader.page.locator(".even").wait_for()
    assert reader.heading() == reader.word("were_you_here")
    reader.clean()
    reader.press("it_was_me")
    reader.page.locator(".whom").wait_for()
    assert reader.page.locator(".taken").inner_text().split("\n") == [GUEST, reader.word("is_in")]
    reader.clean()
    reader.page.locator('button[data-press="i_am"]', has_text=READER).click()
    reader.tap("come_in")
    reader.wait_until(lambda: reader.state()["you"] and reader.state()["you"].get("name") == READER, why="somebody of the club")
    you = reader.state()["you"]
    assert you["line"] >= line and you["colour"] == 3, "her place came along, and the figure that was given to her"
    assert not [message for message in map(json.loads, reader.told[-6:]) if message["t"] == "who"], "she has one secret on both roads"


def all_of_them_are_there(*phones):
    for phone in phones:
        phone.tap("come_in")
        phone.wait_until(lambda phone=phone: phone.place() == "room", why="in the room")
    for phone in phones:
        phone.sees(phone.word("all_here")[2])
        phone.clean()
        assert sorted([phone.state()["you"]["colour"], *(one["colour"] for one in phone.state()["people"])]) == [0, 1, 3]
