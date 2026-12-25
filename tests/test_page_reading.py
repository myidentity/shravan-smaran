"""The book is read: the sound begins on somebody else's press, the marked line follows it, the buttons stop it at once."""

import pytest

from tests.page_browser import SMALL, box, browser, club, live, phone, press, settle, until, wait_for  # noqa: F401
from tests.page_screens import LONG_LINE
from tests.page_server import FIRST, a_night, somebody

pytestmark = pytest.mark.browser
RAJESH = somebody(1, "Rajesh", 0, inviter=True)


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
    """Somebody whose book is paused at the third line; the next press goes on."""
    club.read(numbered())
    club.be("en", "paused", "Amma", line=FIRST + 2).people = [{**RAJESH, "place": "reading", "line": FIRST + 6}]
    page = phone()
    page.wait_for_selector("button[data-press=go_on]")
    return page


def go_on(page):
    press(page, "go_on")
    until(page, "!book().paused && book().currentTime > 0")


def test_the_book_begins_on_somebody_elses_press_after_one_tap_of_hers(club, phone):
    club.read(numbered())
    club.be("kn", name="Amma").people = [RAJESH]
    page = phone(locale="kn-IN")
    press(page, "come_in")
    page.wait_for_selector(".room")
    club.move("reading", line=FIRST)
    page.wait_for_selector(".reading")
    until(page, "!book().paused && book().currentTime > 0.1")
    assert line(page) == f"ಸಾಲು {FIRST}."
    assert page.evaluate("new URL(book().src).pathname") == "/sound/kn.m4a"


def test_the_marked_line_follows_the_sound_and_the_server_hears_of_it(reader, club):
    go_on(reader)
    assert line(reader) == f"Line {FIRST + 2}."
    reader.wait_for_selector(f"[aria-current=true]:text('Line {FIRST + 3}.')")
    assert 3 <= second(reader) < 3.6
    wait_for(reader, lambda: club.you["line"] == FIRST + 3)
    assert [message["line"] for message in club.said("at")] == [FIRST + 3]


def test_the_sound_begins_in_the_tap_and_at_her_line(reader, club):
    club.silent.add("go_on")
    press(reader, "go_on")
    assert not silent(reader)
    assert 2 <= second(reader) < 2.5
    assert reader.locator("button[data-press=pause]").count() == 1


def test_pause_silences_the_book_before_the_server_answers(reader, club):
    go_on(reader)
    live(reader)
    club.silent.add("pause")
    press(reader, "pause")
    assert silent(reader)
    assert reader.locator("button[data-press=go_on]").count() == 1
    assert club.said("pause")[0]["line"] == club.you["line"]


def test_a_double_tap_on_pause_does_not_go_on_again(reader, club):
    go_on(reader)
    live(reader)
    place = box(reader, "pause")
    reader.mouse.click(place["x"] + 100, place["y"] + 30)
    reader.mouse.click(place["x"] + 100, place["y"] + 30)
    reader.wait_for_timeout(100)
    assert silent(reader) and len(club.said("go_on")) == 1


def test_a_paused_book_goes_on_from_the_beginning_of_its_line(reader):
    go_on(reader)
    reader.wait_for_timeout(900)
    press(reader, "pause")
    stopped = second(reader)
    live(reader)
    press(reader, "go_on")
    assert second(reader) <= int(stopped) + 0.3


def test_again_goes_back_to_the_beginning_of_the_line(reader, club):
    go_on(reader)
    reader.wait_for_timeout(500)
    press(reader, "say_line")
    until(reader, "book().currentTime < 2.3")
    assert not silent(reader)
    assert club.said("pause") == []


def test_again_while_paused_says_one_line_and_stays_paused(reader, club):
    press(reader, "say_line")
    until(reader, "!book().paused")
    until(reader, "book().paused")
    assert 2.8 < second(reader) < 3.3
    assert club.you["place"] == "paused" and club.said("go_on") == []
    assert reader.locator("button[data-press=go_on]").count() == 1


def test_a_phone_that_holds_the_sound_back_gets_one_big_button(reader, club):
    reader.evaluate("""() => { window.real = HTMLMediaElement.prototype.play;
      HTMLMediaElement.prototype.play = () => Promise.reject(new DOMException("", "NotAllowedError")) }""")
    club.move("reading")
    reader.wait_for_selector("text=Tap to listen", timeout=1000)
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


def test_after_the_last_line_the_night_has_ended_and_a_second_start_reads_from_the_first(club, phone):
    club.read(numbered(lines=3, seconds_a_line=0.6))
    club.be("en", "paused", "Amma", line=FIRST + 1)
    page = phone()
    press(page, "go_on")
    page.wait_for_selector(".night-ended")
    assert len(club.said("ended")) == 1
    live(page)
    press(page, "come_in")
    page.wait_for_selector(".room")
    club.move("reading", line=FIRST)
    until(page, "!book().paused && book().currentTime < 0.6")


def test_everybodys_place_is_on_the_ruler_and_nobody_stands_on_anybody(reader, club):
    label = reader.locator(".ruler").get_attribute("aria-label")
    assert label == f"You: line {FIRST + 2}, paused. Rajesh: line {FIRST + 6}"
    here = FIRST + 2
    club.tell_state(people=[{**RAJESH, "place": "paused", "line": here}, somebody(3, "Nikhil", 2, "reading", here)])
    reader.wait_for_selector(".at >> nth=2")
    places = reader.locator(".at .face").evaluate_all("(all) => all.map((one) => one.getBoundingClientRect().x).sort((a, b) => a - b)")
    assert all(b - a >= 42 for a, b in zip(places, places[1:]))
    assert reader.locator(".at .still").count() == 2


def test_the_minutes_are_counted_from_her_line(reader, club):
    assert reader.locator(".night p").inner_text() == "1 minute"


def test_a_long_line_is_shown_in_pieces_while_each_is_spoken(club, phone):
    text = LONG_LINE["kn"]
    club.read(a_night(3, 3.0, {"kn": {FIRST: text}}))
    club.be("kn", "paused", "Amma")
    page = phone(size=SMALL, locale="kn-IN")
    settle(page)
    seen = [line(page)]
    press(page, "go_on")
    for _ in range(40):
        page.wait_for_timeout(100)
        now = line(page)
        if now != seen[-1] and now in text:
            seen.append(now)
    assert len(seen) >= 2
    assert " ".join(seen) == text
    assert page.evaluate("document.querySelector('.band').scrollHeight <= document.querySelector('.band').clientHeight")


def test_a_long_line_takes_the_room_of_its_neighbours(club, phone):
    club.read(a_night(3, 3.0, {"kn": {FIRST + 1: LONG_LINE["kn"]}}))
    club.be("kn", "paused", "Amma", line=FIRST + 1)
    page = phone(locale="kn-IN")
    settle(page)
    assert line(page) == LONG_LINE["kn"]
    assert page.locator(".before, .after").count() == 0
    assert box(page, "go_on")["y"] == 750


