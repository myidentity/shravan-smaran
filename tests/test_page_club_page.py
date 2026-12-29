"""The club's page as somebody of the club sees it: when, what for, who, how far, and one thing to do; and what she who started the club can do more."""

import json

import pytest

from tests.page_browser import LOW
from tests.page_club_screens import FOUR, HOUR, NOW, SCREENS, TONIGHT, TWELVE, WAITS, of_the_club, stands, who_started_it
from tests.page_hindi import LANGUAGES
from tests.page_server import FIRST, LINK, a_night
from tests.page_together_browser import browser, club, live, phone, press, until, wait_for, words  # noqa: F401
from tests.page_together_screens import bring
from tests.test_page_invitation import SHEET

pytestmark = pytest.mark.browser


def tap(page, name, value=None):
    more = f'[data-value="{value}"]' if value is not None else ""
    button = page.locator(f'button[data-press="{name}"]{more}').first
    button.wait_for()
    live(page)
    button.click()


def on_the_wall(page):
    """{name: what stands under it}."""
    return dict(page.evaluate("[...document.querySelectorAll('.bench li')].map((one) => [...one.querySelectorAll('.its-name, li > span')].map((part) => part.innerText.replace(/\\s+/g, ' ')))"))


def presses(page):
    return page.evaluate("[...document.querySelectorAll('.wall button')].map((one) => one.dataset.press)")


def headline(page):
    return page.locator("h1").inner_text().replace("\n", " ").replace("\u00a0", " ")


def test_it_says_when_what_for_who_and_how_far_and_has_one_thing_to_do(club, phone):
    club.read(a_night(seconds_a_line=20))
    stands(club, "en")
    page = phone(wait="main.our-club")
    page.wait_for_selector("text=3 minutes left")
    assert headline(page) == "Sunday at 8 pm we read." and page.locator(".place").inner_text() == "Sunday readers"
    assert on_the_wall(page) == {"You": "3 minutes left", "Rajesh": "finished", "Nikhil": "a little ahead of you", "Meera": "has not begun yet"}
    assert presses(page) == ["come_in"] and "Good to see you" not in words(page)
    press_and_come_in(page, club)
    assert "name" not in club.said("come_in")[0]


def press_and_come_in(page, club):
    tap(page, "come_in")
    wait_for(page, lambda: club.you["place"] == "room")


@pytest.mark.parametrize(("mine", "says"), [("finished", "finished"), ("not_begun", "not begun yet")])
def test_at_either_end_of_the_night_no_minutes_stand_under_you(club, phone, mine, says):
    stands(club, "en", mine=mine)
    assert on_the_wall(phone(wait="main.our-club"))["You"] == says


def test_who_is_here_is_said_in_the_place_of_how_far(club, phone):
    stands(club, "en", [of_the_club(0, "behind", here=True), *FOUR[1:]], hour=NOW)
    page = phone(wait="main.our-club")
    assert headline(page) == "We are meeting now." and on_the_wall(page)["Rajesh"] == "is here"


@pytest.mark.parametrize("many", [4, 11])
def test_from_the_fifth_on_the_words_are_dots_on_the_bar_and_are_read_out(club, phone, many):
    stands(club, "en", TWELVE[:many])
    page = phone(wait=".everybody")
    until(page, f"document.querySelectorAll('.place-of').length === {many}")
    said = page.locator(".progress").get_attribute("aria-label")
    assert said.startswith("How far everybody is: Rajesh, finished; Nikhil, a little ahead of you; Meera, a little behind you; Farida, where you are") and said.count(";") == many - 1
    where = page.evaluate("Object.fromEntries([...document.querySelectorAll('.place-of')].map((dot) => [dot.dataset.key, parseFloat(dot.style.getPropertyValue('--where'))]))")
    mine = page.evaluate("parseFloat(document.querySelector('.along').style.getPropertyValue('--at'))")
    assert where["3"] > mine > where["4"] and where["1"] > where["3"] and (many == 4 or where["7"] == 0)
    assert "a little ahead" not in page.locator(".wall").inner_text()


def test_nothing_on_it_is_a_number_of_a_line(club, phone):
    stands(club, "en", TWELVE)
    page = phone(wait=".everybody")
    assert not [n for n in range(FIRST, FIRST + 30) if str(n) in words(page)]


@pytest.mark.parametrize(("hour", "started", "says"), [
    (None, False, "No day is set yet."), (None, True, "When do you meet next?"), (TONIGHT, False, "Tonight at 8 pm we read."), (NOW, True, "We are meeting now."),
])  # fmt: skip
def test_the_headline_of_each_day(club, phone, hour, started, says):
    stands(club, "en", hour=hour, started=started)
    page = phone(wait="main.our-club")
    assert headline(page) == says
    assert ("Rajesh chooses the next one." in words(page)) == (hour is None and not started)


def test_the_hour_comes_by_itself_and_three_hours_later_there_is_no_day(club, phone):
    stands(club, "en", hour={**TONIGHT, "left_ms": 20_000})  # less than the silence after which a page looks for the line anew
    page = phone(wait="main.our-club", clock=True)
    page.clock.run_for(19_000)
    assert headline(page) == "Tonight at 8 pm we read."
    page.clock.run_for(2_000)
    assert headline(page) == "We are meeting now.", "before the server has looked"
    club.tell_state(hour={**NOW, "left_ms": 20_000})
    page.clock.run_for(19_000)
    assert headline(page) == "We are meeting now."
    page.clock.run_for(2_000)
    assert headline(page) == "No day is set yet."


def test_a_page_that_stays_open_shows_what_the_server_says_next(club, phone):
    stands(club, "en", hour={**HOUR, "days": 1})
    page = phone(wait="main.our-club")
    assert headline(page) == "Tomorrow at 8 pm we read."
    club.tell_state(hour={**HOUR, "days": 0}, page={"people": [of_the_club(0, "ahead", here=True)], "mine": "begun"})
    page.wait_for_selector("text=is here")
    assert headline(page) == "Tonight at 8 pm we read." and len(on_the_wall(page)) == 2


def test_a_replaced_page_says_nothing_of_the_others_and_comes_back_by_a_press(club, phone):
    stands(club, "en")
    page = phone(wait="main.our-club")
    club.say({"t": "replaced"})
    until(page, "document.querySelectorAll('.bench li').length === 1")
    press_and_come_in(page, club)
    assert len(club.said("hello")) == 2


def test_on_the_way_out_of_the_room_the_page_is_whole_at_once(club, phone):
    """The server's word comes a moment later."""
    stands(club, "en")
    page = phone(wait="main.our-club")
    press_and_come_in(page, club)
    club.silent.add("leave")
    tap(page, "leave")
    page.wait_for_selector("main.our-club")
    assert set(on_the_wall(page)) == {"You", "Rajesh", "Nikhil", "Meera"}


# ---- who started the club


def test_only_who_started_it_can_send_the_invitation_set_the_day_and_free_a_name(club, phone):
    who_started_it(club, "en")
    page = phone(wait="main.our-club")
    assert presses(page) == ["who", "who", "when", "come_in", "invite"], "not for herself, nor for a name that waits"
    stands(club, "en")
    assert presses(phone(wait="main.our-club")) == ["come_in"]


def test_a_guest_without_a_name_cannot_be_freed(club, phone):
    """They can be taken out of the club (`test_page_open_club_starter.py`): so there is a press, and behind it no letting in again."""
    stands(club, "en", [FOUR[0], of_the_club(2, name="")], started=True)
    page = phone(wait="main.our-club")
    page.wait_for_timeout(850)
    page.locator('[data-press="who"][data-value="3"]').click()
    page.wait_for_selector(".locked-out")
    assert presses(page) == ["take_out", "our_page"]


def test_the_invitation_holds_her_name_the_clubs_and_its_address_and_nothing_else(club, phone):
    who_started_it(club, "en")
    page = phone(wait="main.our-club", secret="only-hers")
    page.evaluate(SHEET, "sends")
    tap(page, "invite")
    until(page, "shared.length")
    assert page.evaluate("shared") == [{"text": "Rajesh would like to read a book with you, in “Sunday readers”.", "url": f"{club.address}/c/{LINK}"}]
    page.wait_for_timeout(100)
    assert page.locator(".to-copy").count() == 0


def test_a_sheet_that_she_closes_leaves_her_where_she_was_and_one_that_refuses_gives_the_letter(club, phone):
    who_started_it(club, "en")
    page = phone(wait="main.our-club")
    page.evaluate(SHEET, "closed")
    tap(page, "invite")
    page.wait_for_timeout(200)
    assert page.locator("main.our-club .place").count() == 1
    page.evaluate(SHEET, "refuses")
    tap(page, "invite")
    page.wait_for_selector(".to-copy")
    assert "/c/k7Qm2x" in page.locator(".to-copy").inner_text().replace("\n", "")
    page.evaluate("() => { window.copied = []; Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: async (text) => copied.push(text) } }); }")
    tap(page, "copy")
    page.wait_for_selector("text=Copied. Now send it to them.")
    assert page.evaluate("copied") == [f"Rajesh would like to read a book with you, in “Sunday readers”.\n{club.address}/c/{LINK}"]
    tap(page, "our_page")
    page.wait_for_selector("main.our-club .place")


def test_the_next_day_is_chosen_and_everybody_can_see_it(club, phone):
    stands(club, "en", hour=None, started=True)
    page = phone(wait="main.our-club")
    tap(page, "when")
    page.wait_for_selector(".days")
    assert page.locator(".plank b").inner_text().endswith("at 8 pm")
    tap(page, "day", 3)
    tap(page, "later")
    until(page, "document.querySelector('.plank b').innerText.endsWith('8:30 pm') && document.getElementById('hour').value === '41'")
    page.select_option("#hour", "20")
    until(page, "document.querySelector('.plank b').innerText.endsWith('10 am')")
    tap(page, "earlier")
    until(page, "document.getElementById('hour').value === '19'")
    tap(page, "hour_done")
    page.wait_for_selector("main.our-club .changes")
    assert {name: club.said("set_hour")[0][name] for name in ("days", "half_hour")} == {"days": 3, "half_hour": 19}
    assert "at 9:30 am" in headline(page)


def test_an_hour_that_the_server_refuses_stays_to_be_changed(club, phone):
    stands(club, "en", started=True)
    club.refused.add("set_hour")
    page = phone(wait="main.our-club")
    tap(page, "when")
    tap(page, "hour_done")
    page.wait_for_selector(".notice:not(:empty)")
    assert page.locator(".days").count() == 1
    tap(page, "our_page")
    page.wait_for_selector(".changes")


def test_somebody_is_let_in_again_only_after_both_consequences_stood_there(club, phone):
    who_started_it(club, "en")
    page = phone(wait="main.our-club")
    tap(page, "who", 3)
    page.wait_for_selector("text=Nikhil cannot get in?")
    assert "Nikhil’s place in the book stays. What Nikhil asked alone is deleted." in words(page) and club.said("let_in_again") == []
    tap(page, "our_page")
    tap(page, "who", 3)
    tap(page, "let_in_again")
    page.wait_for_selector(".changes")
    assert [message["person"] for message in club.said("let_in_again")] == [3] and presses(page).count("who") == 1


def test_when_the_name_is_free_already_her_page_goes_back_by_itself(club, phone):
    who_started_it(club, "en")
    page = phone(wait="main.our-club")
    tap(page, "who", 3)
    page.wait_for_selector(".locked-out")
    club.tell_state(page={**club.page, "people": [{**one, **WAITS} for one in club.page["people"]]})
    page.wait_for_selector(".locked-out", state="detached")


def test_who_is_nobody_any_more_is_asked_who_they_are_and_keeps_no_secret(club, phone):
    """Their name was freed, and the page is loaded anew."""
    page = phone()
    page.fill("#name", "Amma")
    tap(page, "be")
    page.wait_for_selector("main.our-club")
    assert page.evaluate("JSON.parse(localStorage.getItem('club:/')).secret") == "s3cret", "the same person at her own address"
    club.you = None
    page.reload()
    page.wait_for_selector("#name")
    kept = page.evaluate("Object.values(localStorage)")
    assert "s3cret" not in json.dumps(kept)


@pytest.mark.parametrize("started", [False, True])
@pytest.mark.parametrize(("mine", "says"), [("not_begun", "Read to Milestone One"), ("begun", "Read on"), ("finished", None)])
def test_the_press_to_her_own_book_says_what_it_does_for_who_has_not_begun(club, phone, mine, says, started):
    """"Read on" is for whoever stands in the middle of something."""
    stands(club, "en", kind="apart", mine=mine, started=started)
    page = phone(wait="main.our-club")
    assert [one for one in presses(page) if one not in ("who", "when", "invite")] == (["read_on"] if says else []) + ["come_in"]
    assert page.locator("[data-press=read_on]").all_inner_texts() == ([says] if says else [])


@pytest.mark.parametrize("code", LANGUAGES)
def test_who_started_it_and_has_not_begun_sees_everybody_on_a_low_phone_too(club, phone, code):
    """Two presses in one row, or the figures would go."""
    page = bring("apart_not_begun_who_started_it", club, code, phone, SCREENS, size=LOW)
    page.wait_for_timeout(200)
    assert page.locator(".bench .person").evaluate_all("all => all.map((one) => one.getBoundingClientRect().height > 60)") == [True] * 4
    on, talk = (page.locator(f"[data-press={name}]").bounding_box() for name in ("read_on", "come_in"))
    assert abs(on["y"] + on["height"] / 2 - talk["y"] - talk["height"] / 2) < 1
