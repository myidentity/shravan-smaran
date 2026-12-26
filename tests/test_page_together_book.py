"""The book is read to all: the sound begins on somebody else's press, the marked line follows it, everybody's place stands on the bar, and one quiet
sign stops it for this reader alone."""

import re

import pytest

from tests.page_browser import SMALL
from tests.page_server import FIRST, a_night
from tests.page_texts import LONG_LINE
from tests.page_together_browser import box, browser, club, friend, friends, live, phone, press, settle, until, wait_for, words  # noqa: F401

pytestmark = pytest.mark.browser


def line(page):
    return page.locator("[aria-current=true]").inner_text()


def second(page):
    return page.evaluate("book().currentTime")


def silent(page):
    return page.evaluate("book().paused")


def numbered(lines=30, seconds_a_line=1.0):
    texts = {code: {n: f"{word} {n}." for n in range(FIRST, FIRST + lines)} for code, word in (("en", "Line"), ("kn", "ಸಾಲು"))}
    return a_night(lines, seconds_a_line, texts)


@pytest.fixture
def reader(club, phone):
    """Somebody whose book stands at the third line while Rajesh's goes on; the next press goes on."""
    club.read(numbered())
    club.be("en", "paused", "Amma", line=FIRST + 2).people = [friend(0, "reading", FIRST + 6)]
    club.may_discuss = True
    page = phone()
    page.wait_for_selector("button[data-press=go_on]")
    return page


def go_on(page):
    press(page, "go_on")
    until(page, "!book().paused && book().currentTime > 0")


def test_the_book_begins_on_somebody_elses_press_after_one_tap_of_their_own(club, phone):
    club.read(numbered())
    club.be("kn", name="Amma").people = friends(1)
    page = phone(locale="kn-IN")
    press(page, "come_in")
    page.wait_for_selector("main.gather")
    club.move("reading", line=FIRST)
    page.wait_for_selector("main.sheet")
    until(page, "!book().paused && book().currentTime > 0.1")
    assert line(page) == f"ಸಾಲು {FIRST}."
    assert page.evaluate("new URL(book().src).pathname") == "/sound/kn.m4a"


def test_whoever_chose_another_language_on_the_way_in_hears_the_book_in_it(club, phone):
    club.read(numbered())
    page = phone()
    page.locator("button[data-value=kn]").click()
    live(page)
    press(page, "be")
    page.wait_for_selector("button[data-press=come_in]")
    live(page)
    press(page, "come_in")
    page.wait_for_selector("main.gather")
    club.move("reading", line=FIRST)
    until(page, "!book().paused && book().currentTime > 0.1")
    assert line(page) == f"ಸಾಲು {FIRST}." and page.evaluate("new URL(book().src).pathname") == "/sound/kn.m4a"


def test_the_marked_line_follows_the_sound_and_the_server_hears_of_it(reader, club):
    go_on(reader)
    assert line(reader) == f"Line {FIRST + 2}."
    reader.wait_for_selector(f"[aria-current=true]:has-text('Line {FIRST + 3}.')")
    assert 3 <= second(reader) < 3.6
    wait_for(reader, lambda: club.you["line"] == FIRST + 3)
    assert [message["line"] for message in club.said("at")] == [FIRST + 3]


def test_the_sound_begins_in_the_tap_and_at_their_own_line(reader, club):
    club.silent.add("go_on")
    press(reader, "go_on")
    assert not silent(reader)
    assert 2 <= second(reader) < 2.5
    assert reader.locator("button[data-press=pause]").count() == 1


def test_the_quiet_sign_stops_it_for_this_reader_alone_before_the_server_answers(reader, club):
    go_on(reader)
    live(reader)
    club.silent.add("pause")
    sign = reader.locator("button.hold[data-press=pause]")
    assert sign.get_attribute("aria-label") == "Stop it for me alone"
    sign.click()
    assert silent(reader)
    assert reader.locator("button[data-press=go_on]").count() == 1
    assert club.said("pause")[0]["line"] == club.you["line"]
    assert club.said("discuss") == []


def test_with_nobody_to_talk_with_the_main_press_stops_the_book(reader, club):
    go_on(reader)
    assert reader.locator("button.main").get_attribute("data-press") == "discuss"
    club.tell_state(may_discuss=False)
    reader.wait_for_selector("button.main[data-press=pause]")
    assert reader.locator("button.main").inner_text() == "Stop" and reader.locator(".hold, [data-press=discuss]").count() == 0
    live(reader)
    press(reader, "pause")
    assert silent(reader)


def test_a_double_tap_on_the_quiet_sign_does_not_go_on_again(reader, club):
    go_on(reader)
    live(reader)
    place = box(reader, "pause")
    for _ in range(2):
        reader.mouse.click(place["x"] + 20, place["y"] + 20)
    reader.wait_for_timeout(100)
    assert silent(reader) and len(club.said("go_on")) == 1


@pytest.mark.parametrize("where", [0.1, 0.5, 0.9])
def test_a_double_tap_on_and_then_opens_no_microphone_and_no_talk(reader, club, where):
    """In one row stand three other presses where the wide one was."""
    live(reader)
    wide = box(reader, "go_on")
    for _ in range(2):
        reader.mouse.click(wide["x"] + wide["width"] * where, wide["y"] + 25)
    reader.wait_for_timeout(200)
    assert not silent(reader) and reader.evaluate("phone.asked") == []
    assert [message["t"] for message in club.heard if message["t"] in ("ask", "pause", "discuss", "go_on")] == ["go_on"]


def test_a_stopped_book_goes_on_from_the_beginning_of_its_line(reader):
    go_on(reader)
    reader.wait_for_timeout(900)
    press(reader, "pause")
    stopped = second(reader)
    live(reader)
    press(reader, "go_on")
    assert second(reader) <= int(stopped) + 0.3


def test_a_phone_that_holds_the_sound_back_gets_one_big_button(reader, club):
    reader.evaluate("""() => { window.real = HTMLMediaElement.prototype.play;
      HTMLMediaElement.prototype.play = () => Promise.reject(new DOMException("", "NotAllowedError")) }""")
    club.move("reading")
    reader.wait_for_selector("text=Tap to listen", timeout=1000)
    assert reader.locator(".foot button").count() == 1
    reader.evaluate("() => { HTMLMediaElement.prototype.play = window.real }")
    live(reader)
    press(reader, "listen")
    reader.wait_for_selector("button[data-press=pause]")
    until(reader, "book().currentTime > 2.1")


def test_a_sound_that_does_not_move_within_a_second_is_held_back_too(reader, club):
    reader.evaluate("() => { HTMLMediaElement.prototype.play = () => new Promise(() => {}) }")
    club.move("reading")
    reader.wait_for_timeout(700)
    assert reader.locator("button[data-press=listen]").count() == 0
    reader.wait_for_selector("button[data-press=listen]", timeout=800)


# ---- the night's end


def to_the_end(club, phone, *others):
    club.read(numbered(lines=3, seconds_a_line=0.6))
    club.be("en", "paused", "Amma", line=FIRST + 1).people = list(others)
    page = phone()
    press(page, "go_on")
    page.wait_for_selector("text=You reached Milestone One.")
    assert len(club.said("ended")) == 1
    return page


def test_after_the_last_line_the_others_are_one_press_away_and_a_second_start_reads_from_the_first(club, phone):
    page = to_the_end(club, phone, friend(0, "ended", FIRST + 2))
    live(page)
    assert page.locator("button.main").inner_text() == "Talk with the others"
    press(page, "come_in")
    page.wait_for_selector("main.gather")
    page.wait_for_selector("button[data-press=start]")  # and not "And then?": the page knows that the night is over
    club.move("reading", line=FIRST)
    until(page, "!book().paused && book().currentTime < 0.6")


@pytest.mark.parametrize("open_already", [False, True])
def test_talk_with_the_others_at_the_end_leads_into_the_talk_and_opens_none_beside_the_open_one(club, phone, open_already):
    page = to_the_end(club, phone, friend(0, "ended", FIRST + 2))
    club.may_discuss = True
    if open_already:
        club.discussion = {"number": 77, "line": FIRST + 2, "by": 1, "open_ms": 900, "invited_ms": 0}
    live(page)
    press(page, "come_in")
    wait_for(page, lambda: club.you["place"] == "room" and club.discussion)
    page.wait_for_timeout(200)
    assert len(club.said("discuss")) == (0 if open_already else 1)


def test_at_the_end_with_nobody_there_no_talk_is_offered_and_there_is_a_way_out(club, phone):
    page = to_the_end(club, phone)
    assert page.locator("button[data-press=come_in]").count() == 0
    live(page)
    press(page, "enough")
    page.wait_for_selector("main.our-club")
    assert club.you["place"] == "door"


# ---- everybody's place


def places(page):
    return page.locator(".place-of").evaluate_all(
        "(all) => all.map((one) => [one.dataset.key, one.style.getPropertyValue('--of'), one.getBoundingClientRect().x, one.getBoundingClientRect().y])"
    )


def test_each_ones_place_is_a_dot_in_the_colour_of_their_figure_and_is_read_out_in_words(reader, club):
    here = FIRST + 2
    club.tell_state(people=[friend(0, "reading", here + 6), friend(2, "paused", here - 2), friend(3, "reading", here), friend(4, "ended", FIRST + 29)])
    reader.wait_for_selector(".place-of >> nth=3")
    assert reader.locator(".progress").get_attribute("aria-label") == (
        "How far everybody is: Rajesh, a little ahead; Nikhil, a little behind; Meera, where you are; Farida, finished"
    )
    dots = {key: (colour, x) for key, colour, x, _ in places(reader)}
    assert [dots[key][0] for key in "1345"] == [f"var(--figure-{number})" for number in (0, 2, 3, 4)]
    lamp = reader.locator(".along").evaluate("(bar) => bar.getBoundingClientRect().x + bar.offsetWidth * parseFloat(bar.style.getPropertyValue('--at')) / 100")
    assert dots["3"][1] < lamp < dots["1"][1] < dots["5"][1]


def test_no_dot_hides_another_also_when_eleven_are_at_one_place(reader, club):
    club.tell_state(people=friends(11, "reading", FIRST + 6))
    reader.wait_for_selector(".place-of >> nth=10")
    assert len({(round(x), round(y)) for _, _, x, y in places(reader)}) == 11
    bar = reader.locator(".progress").bounding_box()
    assert all(bar["x"] - 8 <= x and x + 15 <= bar["x"] + bar["width"] + 8 for _, _, x, _ in places(reader))


def test_whoever_is_in_the_room_has_no_place_in_the_book(reader, club):
    club.tell_state(people=[friend(0, "room"), friend(2, "reading", FIRST + 3)])
    reader.wait_for_selector("[data-key='3'].place-of")
    assert [key for key, *_ in places(reader)] == ["3"] and "Rajesh" not in words(reader)


def test_no_number_of_a_line_is_shown_or_read_out(club, phone):
    club.be("en", "paused", "Amma", line=FIRST + 2).people = friends(3, "reading", FIRST + 6)
    page = phone()
    page.wait_for_selector(".place-of >> nth=2")
    assert not re.search(r"\d{3}", words(page))


# ---- a long sentence


def test_a_long_line_stands_there_whole_on_the_smallest_phone(club, phone):
    club.read(a_night(3, 3.0, {"kn": {FIRST + 1: LONG_LINE["kn"]}}))
    club.be("kn", "paused", "Amma", line=FIRST + 1).people = friends(3, "reading", FIRST + 1)
    page = phone(size=SMALL, locale="kn-IN")
    settle(page)
    press(page, "go_on")
    page.wait_for_selector("[aria-current=true]")
    assert line(page) == LONG_LINE["kn"]
    seen = page.locator("[aria-current=true]").bounding_box()
    wall, tree = (page.locator(what).bounding_box() for what in (".wall", ".crown"))
    assert tree["y"] + tree["height"] <= seen["y"] and seen["y"] + seen["height"] <= wall["y"]


def test_the_minutes_are_counted_from_their_own_line(club, phone):
    club.read(a_night(10, 30.0))
    club.be("en", "paused", "Amma", line=FIRST + 6)
    page = phone()
    assert page.locator("[data-key=left]").inner_text() == "2 minutes left"
