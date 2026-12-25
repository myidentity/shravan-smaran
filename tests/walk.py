"""What the walks share: the app on this machine, two pretend phones, and looking at the letters on a screen."""

import logging
import re

import pytest
from playwright.sync_api import sync_playwright

from server.club import main as make_club
from server.live import Times
from tests.made_call import LIBRARY, running
from tests.phone import Phone
from tests.stand_in import written
from tests.worker_stand_ins import Sarvam, looks

INVITER, GUEST, CLUB = "Rajesh", "Amma", "Our family book club"
TYPED = (INVITER, GUEST, CLUB, "Allow")
KANNADA = re.compile(r"[\u0c80-\u0cff]")
LATIN = re.compile(r"[A-Za-z]")
FONTS = re.compile(r"https://fonts\.(googleapis|gstatic)\.com/")

ON_THE_SCREEN = """() => {
  const seen = [document.title, document.body.innerText];
  for (const node of document.querySelectorAll("body *"))
    for (const name of ["aria-label", "placeholder", "alt", "title"]) seen.push(node.getAttribute(name));
  return [document.documentElement.lang, seen.filter(Boolean).join("\\n")];
}"""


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
        phone = Phone(self.browser, language)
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


def only_her_language(phone):
    """No letter of the other language stands on this screen or is read out from it, but names that somebody typed."""
    language, seen = phone.ask_js(ON_THE_SCREEN)
    assert language == phone.language
    for name in TYPED:
        seen = seen.replace(name, "")
    seen = re.sub(r"\b[A-Z]\b", "", seen)  # the first letter of a typed name, in its circle
    foreign = (LATIN if phone.language == "kn" else KANNADA).findall(seen)
    assert not foreign, f"{''.join(foreign)!r} in {seen!r}"


def in_the_room(walk, own="kn", link="en"):
    """The inviter in one language and a guest without a name in the other, both in the club's room."""
    raj, guest = walk.phone(own), walk.phone(link)
    raj.open(walk.own)
    raj.tap("language")
    raj.wait_until(lambda: raj.place() == "room", why="in the room")
    guest.open(walk.link)
    guest.tap("language")
    guest.tap("come_in")
    guest.page.get_by_label(guest.words["your_name"]).wait_for()
    guest.tap("come_in")
    guest.wait_until(lambda: guest.place() == "room", why="in the room without a name")
    raj.sees(raj.words["guest"])
    only_her_language(raj)
    return raj, guest


def reading(walk, own="kn", link="en"):
    """The same two, both with the book."""
    raj, guest = in_the_room(walk, own, link)
    guest.tap("start_story")
    raj.sees(raj.words["starting"].format(name=raj.words["guest"]))
    for phone in (raj, guest):
        phone.wait_until(lambda phone=phone: phone.place() == "reading" and phone.book()["playing"], why="the book is heard")
    return raj, guest


def answered(text, later=0.05, told=0.9, about="story"):
    """(the check, the writing) of one question."""
    return looks(later=later, told=told, about=about), written(text)
