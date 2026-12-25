"""What the walks of a club share: the app on this machine, and two pretend phones."""

import logging
import re

import pytest
from playwright.sync_api import sync_playwright

from server.club import main as make_club
from server.live import Times
from tests.club_phone import KANNADA, LATIN, ClubPhone  # noqa: F401
from tests.made_call import LIBRARY, running
from tests.stand_in import written
from tests.worker_stand_ins import Sarvam, looks

INVITER, GUEST, CLUB = "Rajesh", "Amma", "Our family book club"
TYPED = (INVITER, GUEST, CLUB)
FONTS = re.compile(r"https://fonts\.(googleapis|gstatic)\.com/")


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as playwright:
        chromium = playwright.chromium.launch(args=["--autoplay-policy=document-user-activation-required"])
        yield chromium
        chromium.close()


class Lines(logging.Handler):
    """Everything that anybody logs, down to the smallest."""

    def __init__(self):
        super().__init__(logging.DEBUG)
        self.lines = []

    def emit(self, record):
        self.lines.append(f"{record.name} {record.getMessage()} {vars(record)}")


class Walk:
    """A club made by the command, and the phones that come to it."""

    def __init__(self, app, browser, link, own, sarvams, log):
        self.app, self.browser, self.link, self.own, self.sarvams, self.log = app, browser, link, own, sarvams, log
        self.phones = []

    def phone(self, language, library_held=False):
        phone = ClubPhone(self.browser, language)
        phone.context.route("**/page/js/livekit.js", lambda route: route.fulfill(content_type="text/javascript", body=LIBRARY.read_text()))
        phone.context.route(FONTS, lambda route: route.abort())
        if library_held:
            phone.context.add_init_script("window.holdLibrary = true")
        self.phones.append(phone)
        return phone


@pytest.fixture
def walk(request, tmp_path, made_night, browser, capsys):
    """Sarvam's answers wait in `walk.sarvams[person's number]`; the inviter is number 1, the first guest 2. A test may give
    the server other times: `@pytest.mark.parametrize("walk", [Times(...)], indirect=True)`."""
    sarvams, times = {}, getattr(request, "param", Times(count=2.0))
    log = Lines()
    logging.getLogger().addHandler(log)
    level = logging.getLogger().level
    logging.getLogger().setLevel(logging.DEBUG)
    with running(tmp_path, made_night, lambda person: sarvams.setdefault(person, Sarvam()), times=times) as app:
        assert make_club(["--inviter", INVITER, "--club", CLUB, "--address", app.address, "--db", str(tmp_path / "club.db")], night=made_night) == 0
        link, own = capsys.readouterr().out.split()
        walked = Walk(app, browser, link, own, sarvams, log)
        yield walked
        problems = [error for phone in walked.phones for error in phone.errors]
        for phone in walked.phones:
            phone.close()
    logging.getLogger().removeHandler(log)
    logging.getLogger().setLevel(level)
    assert problems == []


def in_the_room(walk, own="kn", link="en"):
    """The inviter in one language and a guest without a name in the other, both with the others, before the book."""
    raj, guest = walk.phone(own), walk.phone(link)
    raj.open(walk.own)
    raj.tap("come_in")
    raj.wait_until(lambda: raj.place() == "room", why="in the room")
    guest.open(walk.link)
    guest.comes_to_the_door()
    guest.tap("come_in")
    guest.wait_until(lambda: guest.place() == "room", why="in the room without a name")
    raj.sees_word("guest")
    raj.is_clean(*TYPED)
    return raj, guest


def reading(walk, own="kn", link="en"):
    """The same two, both with the book."""
    raj, guest = in_the_room(walk, own, link)
    guest.tap("start_book")
    raj.sees_word("starts", name=raj.word("guest"))
    for phone in (raj, guest):
        phone.wait_until(lambda phone=phone: phone.place() == "reading" and phone.book()["playing"], why="the book is heard")
    return raj, guest


def answered(text, later=0.05, told=0.9, about="story"):
    """(the check, the writing) of one question."""
    return looks(later=later, told=told, about=about), written(text)
