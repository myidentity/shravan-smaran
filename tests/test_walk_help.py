"""The way to the help on the real server: it opens a page of its own, and behind it nothing is lost. By somebody alone who is read to, and in a club of two that is started on the page, from its first screen into a talk and out
of it. No page is loaded anew."""

import pytest

from server.live import Times
from tests.made_call import running
from tests.made_night import FIRST
from tests.page_alone_browser import asks_aloud, tap
from tests.page_browser import browser, wait_for  # noqa: F401
from tests.starting_walk import Phone, takes_a_name
from tests.test_walk_alone import Alone
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
HELP = "https://help.example/reader/"
IN = {"en": "", "kn": "kn/"}
HOST, GUEST = "Asha", "Meera"


def helped(page, by="a.to-help"):
    """The page of the help behind the one way that stands on this screen, or behind the question that stands there: pressed, looked at and closed again."""
    link = page.locator(by)
    link.wait_for()
    with page.expect_popup() as came:
        link.click()
    came.value.wait_for_url(f"{HELP}**")
    address = came.value.url
    assert came.value.evaluate("window.opener === null"), "it cannot reach the app"
    came.value.close()
    return address.removeprefix(HELP)


def answers_for_the_help(context):
    context.route(f"{HELP}**", lambda route: route.fulfill(content_type="text/html", body="<title>The help</title>"))


@pytest.fixture(params=["en", "kn"])
def alone(request, tmp_path, one_night, browser):  # noqa: F811
    with Alone(tmp_path, one_night, browser, request.param) as app:
        app.running.stop()
        app.running.help_site = HELP
        app.running.start()
        answers_for_the_help(app.context)
        app.context.add_init_script("window.phoneSaysNo = () => (navigator.mediaDevices.getUserMedia = async () => { throw new DOMException('no', 'NotAllowedError'); })")
        yield app


def test_who_is_read_to_finds_her_place_as_it_was(alone):
    page, folder = alone.open(), IN[alone.code]
    page.evaluate("window.isTheSame = true")
    assert helped(page) == f"{folder}#start" and alone.her is None, "to look at the help makes nobody"
    page.set_viewport_size({"width": 390, "height": 844})
    assert helped(page, ".lost a") == f"{folder}#start"
    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.her and alone.her["line"] >= FIRST + 2)
    assert page.evaluate("!book().paused")
    assert helped(page) == f"{folder}#listen"
    wait_for(page, lambda: alone.her["place"] == "paused")
    line = alone.her["line"]
    page.wait_for_timeout(1500)
    assert page.evaluate("book().paused") and alone.her["line"] == line, "nothing is read to nobody"
    assert helped(page) == f"{folder}#listen" and alone.her["place"] == "paused", "where it stands already nothing changes"
    tap(page, "go_on")
    wait_for(page, lambda: alone.her["place"] == "reading")
    assert line <= alone.her["line"] <= line + 1, "from the beginning of the sentence it stopped in"
    tap(page, "read")
    page.locator(".page").wait_for()
    assert helped(page) == f"{folder}#read" and alone.her["place"] == "text"
    page.evaluate("void phoneSaysNo()")
    asks_aloud(page, opens=False)
    page.locator(".no-mic").wait_for()
    page.mouse.up()
    assert helped(page, ".lost a") == f"{folder}#microphone" and page.locator("textarea").count() == 1, "the field waits behind it"
    tap(page, "back")
    page.locator(".page").wait_for()
    assert page.locator(".lost").count() == 0
    tap(page, "leave")
    for press, part in ((None, "lost"), ("shelf", "shelf"), ("cards", "cards"), ("book", "lost")):
        if press:
            tap(page, press)
            page.locator(f'.tabs [data-press="{press}"][aria-current]').wait_for()
        assert helped(page) == f"{folder}#{part}"
    assert page.evaluate("window.isTheSame"), "the page is the one that was opened"


@pytest.fixture
def two(tmp_path, made_night, browser):  # noqa: F811
    with running(tmp_path, made_night, lambda person: Sarvam(), times=Times(count=1.5), help_site=HELP) as app:
        phones = [Phone(browser, code, [HOST, GUEST]) for code in ("en", "kn")]
        for phone in phones:
            answers_for_the_help(phone.context)
        yield app, *phones
        errors = [error for phone in phones for error in phone.errors]
        for phone in phones:
            phone.close()
    assert errors == []


def ways(*phones):
    return [phone.page.locator("a").count() for phone in phones]


def test_a_club_of_two_is_helped_until_they_are_together_and_never_in_a_talk(two):
    app, host, guest = two
    host.open(f"{app.address}/club")
    host.tap("start_own")
    assert helped(host.page) == "#club" and helped(host.page, ".lost a") == "#club"
    host.tap("next")
    host.press("add_name")
    host.page.wait_for_timeout(850)
    host.page.keyboard.insert_text(GUEST)
    host.page.keyboard.press("Enter")
    host.tap("done")
    host.tap("send")
    host.page.locator(".notice", has_text=host.word("name_first")).wait_for()
    host.page.keyboard.type(HOST)
    host.tap("send")
    host.page.locator(".to-copy").wait_for()
    assert helped(host.page) == "#club"
    host.tap("copy")
    host.sees(host.word("copied"))
    _, invitation = host.copied()
    host.tap("to_our_club")
    host.wait_until(lambda: host.state() and host.state()["you"] and host.place() == "door", why="on the club's page")
    assert helped(host.page) == "#club"

    guest.open(invitation)
    guest.page.locator('button[data-press="i_am"]').first.wait_for()
    assert helped(guest.page) == helped(guest.page, ".lost a") == "kn/#invited"
    guest.page.reload()  # `takes_a_name` opens the invitation itself
    takes_a_name(guest, invitation, GUEST, HOST)
    assert helped(guest.page) == "kn/#club"

    host.tap("come_in")
    host.wait_until(lambda: host.place() == "room", why="alone in the room")
    assert helped(host.page) == helped(host.page, ".lost a") == "#alone"
    guest.tap("come_in")
    guest.wait_until(lambda: guest.place() == "room" and ways(host, guest) == [0, 0], why="the others may be heard: no way leads away")
    host.tap("start_book")
    host.wait_until(lambda: host.state()["count"], why="it counts")
    assert ways(host, guest) == [0, 0]
    for phone in (host, guest):
        phone.wait_until(lambda phone=phone: (phone.book() or {}).get("playing"), why="the book is heard")
    assert helped(host.page) == "#listen"
    host.wait_until(lambda: host.place() == "paused", why="it has stopped for the one who looks")
    assert guest.place() == "reading" and guest.book()["playing"], "and for nobody else"
    host.tap("and_then")
    host.wait_until(lambda: host.place() == "reading" and host.book()["playing"], why="the book goes on")

    host.tap("stop_and_talk")
    host.wait_until(lambda: host.place() == "room" and host.state()["discussion"], why="the talk is open")
    guest.sees_word("wants_to_talk", name=HOST)
    guest.tap("join")
    guest.wait_until(lambda: guest.place() == "room", why="both are in it")
    host.tap("talk")
    host.button("mute").wait_for()
    assert ways(host, guest) == [0, 0]
    host.tap("mute")
    assert ways(host, guest) == [0, 0]
    guest.tap("and_then")
    guest.wait_until(lambda: guest.place() == "reading", why="back in the book")
    assert helped(guest.page) == "kn/#listen"
