"""Inside Night Two, by ear and by eye, it is as in Night One: its own lines, its own pictures at their lines, its own seconds in each language, its own end; and nothing of the one runs on into
the other. The made-up nights have a folder of pictures each (`tests/made_pictures.py`), and Kannada is later in each by another number."""

import pytest

from tests.back_key import COUNTS, back_key
from tests.made_night import CALLED
from tests.made_pictures import FOLDERS, ROWS
from tests.page_alone_browser import STILL, alone, browser, everything, has, opens, scroll_to, seen, tap  # noqa: F401
from tests.page_alone_paper import signs
from tests.page_browser import settle, until, wait_for
from tests.page_cards_browser import AN_IPHONE
from tests.page_cards_server import NIGHT
from tests.page_goes_on_screens import the_end
from tests.page_server import PLAIN, PLAIN_IN_TWO, a_night, the_night_after

pytestmark = pytest.mark.browser
LATER = {"due": 3}
A_LINE = 0.6  # seconds
IN_TWO = f"/picture/{FOLDERS[2]}/"
WATCH = """
  window.stood = [];
  window.asked = [];
  const of = (pic) => new URL(pic.dataset.key, location).pathname;
  setInterval(() => {
    const line = Number(document.querySelector(".sheet p.now")?.dataset.key ?? 0), at = window.book?.()?.currentTime ?? 0;
    const pics = [...document.querySelectorAll(".moment .pic")].filter((pic) => getComputedStyle(pic).display !== "none");
    if (document.querySelector(".phone.sheet")) for (const pic of pics) stood.push({ line, at, pic: of(pic), how: pic.classList[1] });
  }, 30);
  const fetched = window.fetch;
  window.fetch = (address, ...more) => { asked.push(String(address)); return fetched(address, ...more); };
"""
CONTROLS = """
  window.controls = {};
  navigator.mediaSession.setActionHandler = (name, act) => (window.controls[name] = act);
"""


def two(server):
    night = server.book.numbered(2)
    return night.first, night.last


def short(server, many=12):
    one = a_night(lines=many, seconds_a_line=A_LINE)
    server.read(one, the_night_after(one, lines=many, seconds_a_line=A_LINE))
    return server


def finished_one(server, code="en", way="ear"):
    return server.be(code, line=server.last, way=way).hold(*NIGHT, **LATER)


def its_pictures(first):
    return {first + after: f"{IN_TWO}{name}.webp" for after, name in ROWS}


@pytest.mark.parametrize("code", ["en", "kn"])
def test_by_ear_each_picture_of_two_stands_from_its_own_line_by_the_seconds_of_her_language_and_none_of_night_one(alone, opens, code):  # noqa: F811
    finished_one(short(alone), code)
    first, _ = two(alone)
    at, starts = its_pictures(first), alone.second[code]["starts"]
    page = opens(wait=".phone.home", locale=f"{code}-IN", script=WATCH)
    assert not [one for one in page.evaluate("asked") if "/2/" in one or IN_TWO in one]
    tap(page, "go_on", 2)
    page.wait_for_function(f"stood.some((one) => one.line >= {max(at) + 1})", timeout=15000)
    stood = page.evaluate("stood")
    assert not [one for one in stood if IN_TWO not in one["pic"]], "nor the last one of Milestone One, while it fades"
    own = {address: min(line for line, of in at.items() if of == address) for address in at.values()}
    assert not [one for one in stood if one["line"] < own[one["pic"]]], "one stood there before its own line"
    assert not [one for one in stood if one["at"] < starts[str(own[one["pic"]])] - 0.1], "or before its own second"
    assert {one["pic"] for one in stood} == set(at.values())


def test_after_the_end_of_night_one_its_last_picture_does_not_come_again_under_the_first_line_of_two(alone, opens):  # noqa: F811
    """She hears One to its end and begins Two in the same visit: nothing fades from the one into the other."""
    short(alone, 8).be(line=alone.last, finished=False).hold(*NIGHT, **LATER)
    page = opens(wait="[data-press=go_on]", script=WATCH)
    the_end(page, "ear")
    page.wait_for_selector(".phone.the-end .pic")
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    page.emulate_media(reduced_motion="no-preference")  # else nothing fades at all
    page.evaluate("stood.length = 0")
    tap(page, "go_on", 2)
    page.wait_for_function("stood.some((one) => one.how === 'in')")
    page.wait_for_timeout(1000)
    assert {one["pic"] for one in page.evaluate("stood")} == {f"{IN_TWO}01.webp"}


def test_by_eye_each_picture_of_two_stands_right_after_its_own_line(alone, opens):  # noqa: F811
    finished_one(alone, way="eye")
    first, last = two(alone)
    page = opens(wait=".phone.home", script=WATCH)
    tap(page, "go_on", 2)
    page.wait_for_selector(".page .plate img")
    after = page.evaluate("[...document.querySelectorAll('.page .plate')].map((one) => [Number(one.previousElementSibling.dataset.line), one.dataset.key.replace('plate ', '')])")
    assert after == [[line, f"{IN_TWO}{name}.webp"] for (line, name) in ((first, "01"), (first + 2, "02"), (first + 4, "03"), (first + 7, "04"))]
    lines = page.locator(".page [data-line]").evaluate_all("all => all.map((one) => Number(one.dataset.line))")
    assert lines == list(range(first, last + 1)), "its own lines, and none of Milestone One"
    assert page.locator(".page").get_attribute("aria-label") == CALLED["en"] == page.locator(".running").inner_text()


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_nothing_of_two_is_fetched_or_stands_there_before_one_is_finished_and_then_it_goes_on(alone, opens, way):  # noqa: F811
    short(alone, 8).be(line=alone.last - 3, way=way)
    first, _ = two(alone)
    page = opens(size=(320, 568))
    page.context.route("**/night/2/*.json", lambda route: (finished.append(alone.you["furthest"] >= alone.last), route.continue_()))
    finished = []
    tap(page, "go_on")
    page.wait_for_selector(".sheet .now, .page [data-line]")
    said = everything(page)
    assert finished == [] and PLAIN_IN_TWO["en"] not in said and CALLED["en"] not in said and page.locator(f'[data-line="{first}"]').count() == 0
    if way == "eye":
        page.wait_for_timeout(STILL)
        page.evaluate("document.querySelector('.page').scrollTop = 1e6")
    page.wait_for_selector(".goes-over", timeout=15000)
    assert set(finished) == {True} and "You reached Milestone One." in everything(page) and CALLED["en"] in everything(page)
    if way == "eye":
        scroll_to(page, first)
    wait_for(page, lambda: alone.you["line"] >= first, 12)


def test_the_phones_own_controls_say_what_the_part_is_called_and_do_what_the_page_does(alone, opens):  # noqa: F811
    first, _ = two(alone)
    alone.be("kn", line=first + 3).hold(*NIGHT, **LATER)
    page = opens(locale="kn-IN", script=CONTROLS)
    page.evaluate("controls.play()")
    wait_for(page, lambda: alone.you["place"] == "reading")
    until(page, "!book().paused")
    assert page.evaluate("navigator.mediaSession.metadata.title") == CALLED["kn"]
    page.evaluate("controls.pause()")
    wait_for(page, lambda: alone.you["place"] == "paused")
    assert alone.you["line"] >= first + 3 and page.evaluate("new URL(book().src).pathname") == "/sound/2/kn.m4a"


def test_the_phones_own_play_never_begins_a_night_that_she_has_not_pressed(alone, opens):  # noqa: F811
    finished_one(alone)
    page = opens(wait=".phone.home", script=CONTROLS)
    page.wait_for_timeout(900)
    page.evaluate("controls.play()")
    page.wait_for_timeout(300)
    assert alone.said("go_on") == [] and page.locator(".phone.home").count() == 1


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_in_the_other_language_two_goes_on_at_her_line(alone, opens, way):  # noqa: F811
    first, _ = two(alone)
    alone.be(line=first + 6, way=way).hold(*NIGHT, **LATER)
    page = opens(wait=".in-mid-night")
    tap(page, "language", "kn")
    page.wait_for_selector(":root[lang=kn] .in-mid-night")
    page.get_by_text(PLAIN_IN_TWO["kn"]).first.wait_for()
    assert "ಮೈಲಿಗಲ್ಲು 2" in page.locator(".meta").inner_text()
    tap(page, "go_on")
    wait_for(page, lambda: alone.you["place"] == ("reading" if way == "ear" else "text"))
    if way == "ear":
        until(page, "!book().paused && book().currentTime > 0")
        second = alone.second["kn"]["starts"][str(first + 6)]
        assert second <= page.evaluate("book().currentTime") < second + 1.5
        assert page.locator(".meta b").inner_text() == CALLED["kn"]
    else:
        page.wait_for_timeout(STILL)
        assert seen(page)[0] == first + 6
    assert alone.you["line"] >= first + 6 and PLAIN["kn"] not in everything(page)


def test_from_ear_to_eye_and_back_she_stays_in_two_at_her_line(alone, opens):  # noqa: F811
    first, _ = two(alone)
    alone.be(line=first + 4).hold(*NIGHT, **LATER)
    page = opens(wait=".in-mid-night")
    tap(page, "go_on")
    wait_for(page, lambda: alone.you["place"] == "reading")
    tap(page, "read")
    page.wait_for_timeout(STILL)
    here = alone.you["line"]
    assert alone.you["place"] == "text" and first + 4 <= here <= first + 7 and seen(page)[0] == here
    tap(page, "listen_on")
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert here <= alone.you["line"] <= here + 1 and "night" not in str(alone.said("go_on"))


def test_a_lost_line_holds_two_up_no_more_than_night_one(alone, opens):  # noqa: F811
    """She hears it to its end meanwhile, and the server is told."""
    first, last = (short(alone, 8), two(alone))[1]
    alone.be(line=last - 3).hold(*NIGHT, **LATER)
    page = opens(wait=".in-mid-night")
    tap(page, "go_on")
    wait_for(page, lambda: alone.you["place"] == "reading")
    alone.drop(stay_away=True)
    page.wait_for_selector(".phone.the-end", timeout=8000)
    assert "You reached Milestone Two." in everything(page) and alone.you["furthest"] < last
    alone.open = True
    wait_for(page, lambda: alone.you["furthest"] == last and alone.you["place"] == "ended", 12)
    assert alone.said("restart") == [] and alone.you["line"] == last


def test_the_back_key_leads_out_of_two_to_where_were_we(alone, opens):  # noqa: F811
    finished_one(alone)
    page = opens(wait=".phone.home", script=COUNTS)
    tap(page, "go_on", 2)
    wait_for(page, lambda: alone.you["furthest"] >= two(alone)[0])
    back_key(page)
    page.wait_for_selector("text=Where were we?")
    wait_for(page, lambda: alone.you["place"] == "door")
    assert "Milestone Two" in page.locator(".meta").inner_text() and page.evaluate("sounds.every((sound) => sound.paused)")


# While its lines are still coming

LOOKS = "Looking for the connection"


@pytest.mark.parametrize("how", ["slow", "refused"])
@pytest.mark.parametrize("way", ["ear", "eye"])
def test_while_the_lines_of_two_have_not_come_the_screen_says_so_and_then_it_begins_by_itself(alone, opens, way, how):  # noqa: F811
    finished_one(alone, way=way)
    first, _ = two(alone)
    page = opens(wait=".phone.home")
    waits = []
    page.context.route("**/night/2/en.json", lambda route: route.fulfill(status=503) if how == "refused" else waits.append(route))
    tap(page, "go_on", 2)
    page.get_by_text(LOOKS).wait_for(timeout=4000)
    assert has(page, "leave") and CALLED["en"] in everything(page) and PLAIN["en"] not in everything(page)
    assert page.locator(".phone.sheet").count() == 1 and page.locator(".pic, .plate").count() == 0
    assert signs(page) == [], "nobody is heard"
    page.context.unroute("**/night/2/en.json")
    for route in waits:
        route.continue_()
    page.get_by_text(PLAIN_IN_TWO["en"]).first.wait_for(timeout=6000)
    page.get_by_text(LOOKS).wait_for(state="detached")
    wait_for(page, lambda: alone.you["furthest"] >= first)
    if way == "ear":
        until(page, "!book().paused && book().currentTime > 0.2")


def test_a_phone_that_lets_a_sound_begin_only_in_a_tap_reads_two_as_soon_as_its_lines_come(alone, opens):  # noqa: F811
    """She has opened the app anew: "Begin" is the first tap, and the lines come after it."""
    finished_one(alone)
    page = opens(wait=".phone.home", script=AN_IPHONE)
    held = []
    page.context.route("**/night/2/en.json", held.append)
    tap(page, "go_on", 2)
    page.wait_for_timeout(600)
    held[0].continue_()
    until(page, "!book().paused && book().currentTime > 0.5")
    assert page.evaluate("new URL(book().src).pathname") == "/sound/2/en.m4a" and not has(page, "listen")


def test_on_a_good_line_nothing_is_said_of_the_connection(alone, opens):  # noqa: F811
    finished_one(alone)
    page = opens(wait=".phone.home", script=f"window.said = 0; setInterval(() => document.body?.innerText.includes('{LOOKS}') && window.said++, 20);")
    tap(page, "go_on", 2)
    wait_for(page, lambda: alone.you["line"] > two(alone)[0])
    assert page.evaluate("said") == 0


def test_inside_two_when_she_opens_the_app_and_its_lines_do_not_come_it_says_so(alone, opens, browser):  # noqa: F811
    first, _ = two(alone)
    alone.be(line=first + 3).hold(*NIGHT, **LATER)
    page = opens(wait=".in-mid-night")
    page.context.route("**/night/2/en.json", lambda route: route.fulfill(status=503))
    page.reload()
    page.get_by_text(LOOKS).wait_for(timeout=5000)
    assert "You reached" not in everything(page)
    page.context.unroute("**/night/2/en.json")
    page.wait_for_selector(".in-mid-night", timeout=6000)


def test_all_of_two_by_eye_from_begin_to_its_end(alone, opens):  # noqa: F811
    """Page by page; what she has read counts in Two, and One stays finished."""
    short(alone, 30)
    finished_one(alone, way="eye")
    first, last = two(alone)
    page = opens(wait=".phone.home")
    settle(page)
    tap(page, "go_on", 2)
    page.wait_for_selector(".page")
    while alone.you["furthest"] < last:
        page.wait_for_timeout(STILL)
        lines = seen(page)
        assert lines[0] >= first and alone.you["furthest"] == max(lines)
        if lines[-1] < last:
            scroll_to(page, lines[-1])
    page.get_by_text("You reached Milestone Two.").first.wait_for()
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert page.locator(".phone h1").inner_text() == "You reached Milestone Two." and alone.said("read_far") == []
