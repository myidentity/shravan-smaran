"""Starting a club on the page: nothing is anywhere before the last press, Back keeps what was chosen, each has a figure of their own, and the invitation goes out by whatever way
the phone has."""

import json

import pytest

from tests.page_starting_browser import STARTED, browser, club, live, press, starts, until, wait_for, words  # noqa: F401

pytestmark = pytest.mark.browser
SAID = "Asha would like to read a book with you, in “Sunday readers”."


def go(page, *presses):
    for name in presses:
        press(page, name)


def add(page, *names):
    press(page, "add_name")
    for name in names:
        page.fill("#friend-name", name)
        press(page, "add")
    press(page, "step_back")


def ready(page, *names):
    """On "Who comes along?", with these friends and her own name."""
    press(page, "next")
    if names:
        add(page, *names)
    page.fill("#her-name", "Asha")


def figures(page):
    """The figure of each friend and of her, as they are drawn: no two drawings are alike."""
    return page.evaluate("[...document.querySelectorAll('.its-figure .person:not(:has(.kept-free))')].map((one) => one.outerHTML)")


def plank(page):
    return page.locator(".plank b").inner_text()


def wanted(club):
    return {key: value for key, value in club.said("start_club")[-1].items() if key not in ("t", "n")}


# Choosing


def test_three_ways_and_the_first_is_chosen_until_another_is_pressed(club, starts):
    page = starts()
    assert page.locator("[data-press=way]").count() == 3 and "Apart, then we talk" in words(page)
    assert page.locator("[data-value=together]").get_attribute("aria-pressed") == "true"
    page.locator("[data-value=apart]").click()
    press(page, "next")
    assert "First talk" in words(page) and "First evening" not in words(page)


@pytest.mark.parametrize("friends", [["Meera", "Nikhil"], ["Meera", "Nikhil", "Anu", "Appa"]], ids=["two", "four"])
def test_who_write_to_each_other_are_asked_for_no_day_and_no_hour(club, starts, friends):
    page = starts()
    page.locator("[data-value=letters]").click()
    assert "Apart, and we write\nNo need to meet." in page.locator("[data-value=letters]").inner_text()
    ready(page, *friends)
    said = words(page)
    assert page.locator("[data-press=when]").count() == 0 and not any(one in said for one in ("Sunday,", " pm", "First")), said
    press(page, "invite")
    page.wait_for_selector(".to-copy")
    assert wanted(club) == {
        "code": "en", "kind": "letters", "name": "Sunday readers", "her": {"name": "Asha", "colour": 0},
        "friends": [{"name": name, "colour": k + 1} for k, name in enumerate(friends)], "hour": None,
    }  # fmt: skip


def test_who_tries_that_way_and_takes_another_has_her_hour_again(club, starts):
    page = starts()
    page.locator("[data-value=letters]").click()
    page.locator("[data-value=apart]").click()
    ready(page)
    assert "Sunday, 8 pm" in words(page)
    press(page, "invite")
    page.wait_for_selector(".to-copy")
    assert (wanted(club)["kind"], wanted(club)["hour"]) == ("apart", {"days": 2, "half_hour": 40})


def test_nothing_is_sent_before_the_last_press(club, starts):
    page = starts()
    ready(page, "Meera", "Rajesh")
    go(page, "when", "later", "hour_done", "our_name")
    page.fill("#our-name", "Our street")
    press(page, "name_done")
    page.wait_for_timeout(100)
    assert [message["t"] for message in club.heard] == ["hello"]


def test_back_keeps_at_every_step_what_was_chosen_and_a_reload_begins_anew(club, starts):
    page = starts()
    page.locator("[data-value=apart]").click()
    ready(page, "Meera", "Rajesh")
    page.locator('[data-press=another_figure][data-value="0"]').click()
    chosen = figures(page)
    go(page, "when")
    page.locator('[data-press=day][data-value="3"]').click()
    go(page, "later", "step_back", "add_name")
    page.fill("#friend-name", "Nik")
    go(page, "step_back", "step_back")
    assert page.locator("[data-value=apart]").get_attribute("aria-pressed") == "true"
    go(page, "step_back", "start_a_club", "next")
    assert page.input_value("#her-name") == "Asha" and figures(page) == chosen
    assert page.locator(".chip .its-name").all_inner_texts() == ["Meera", "Rajesh"] and "Monday, 8:30 pm" in words(page)
    press(page, "add_name")
    assert page.input_value("#friend-name") == "Nik", "also a name that is half typed"
    page.reload()
    page.wait_for_selector("[data-press=start_a_club]")
    go(page, "start_a_club", "next")
    assert page.locator(".chip .its-name").count() == 0 and page.input_value("#her-name") == ""


# The people


def test_a_press_on_a_figure_takes_the_next_free_one_and_no_two_are_ever_alike(club, starts):
    page = starts()
    ready(page, "Meera", "Rajesh", "Nikhil")
    first = figures(page)
    assert len(set(first)) == 4
    page.locator('[data-press=another_figure][data-value="0"]').click()
    then = figures(page)
    assert then[1:] == first[1:] and then[0] not in first
    for _ in range(8):
        page.locator('[data-press=another_figure][data-value="0"]').click()
        assert len(set(figures(page))) == 4
    assert figures(page) == first, "after the ninth free one comes the first again"
    page.locator('[data-press=another_figure][data-value="her"]').click()
    assert len(set(figures(page))) == 4 and figures(page)[:3] == first[:3]


def test_a_name_is_taken_away_again_and_its_figure_is_free(club, starts):
    page = starts()
    ready(page, "Meera", "Rajesh")
    page.locator('[data-press=take_away][data-value="0"]').click()
    assert page.locator(".chip .its-name").all_inner_texts() == ["Rajesh"]
    press(page, "invite")
    wait_for(page, lambda: club.said("start_club"))
    assert wanted(club)["friends"] == [{"name": "Rajesh", "colour": 2}]


def test_add_empties_the_field_keeps_the_keyboard_and_ends_with_the_eleventh(club, starts):
    page = starts()
    press(page, "next")
    press(page, "add_name")
    for k in range(11):
        assert page.evaluate("document.activeElement.id") == "friend-name"
        page.keyboard.type(f"Friend {k}")
        page.keyboard.press("Enter")
    page.wait_for_selector(".crew")
    assert page.locator(".chip .its-name").count() == 11 and page.locator("[data-press=add_name]").count() == 0
    page.fill("#her-name", "Asha")
    press(page, "invite")
    wait_for(page, lambda: club.said("start_club"))
    colours = [wanted(club)["her"]["colour"], *(one["colour"] for one in wanted(club)["friends"])]
    assert sorted(colours) == list(range(12))


def test_a_name_with_nothing_in_it_is_not_added(club, starts):
    page = starts()
    go(page, "next", "add_name")
    page.fill("#friend-name", "   ")
    assert page.locator("[data-press=add]").get_attribute("aria-disabled") == "true"
    page.keyboard.press("Enter")
    press(page, "step_back")
    assert page.locator(".chip .its-name").count() == 0


def test_with_the_keyboard_open_her_own_field_stays_the_same_one_and_in_view(club, starts):
    page = starts()
    ready(page, "Meera")
    page.locator("#her-name").focus()
    page.evaluate("Object.defineProperty(visualViewport, 'height', { get: () => 420, configurable: true }); visualViewport.dispatchEvent(new Event('resize'))")
    page.wait_for_selector("main.typed")
    box = page.locator("#her-name").bounding_box()
    assert box["y"] + box["height"] <= 420 and page.evaluate("document.activeElement.id") == "her-name"
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement.id") != "her-name", "the keyboard closes"


# The day and the hour


def test_the_coming_sunday_at_eight_until_she_changes_it(club, starts):
    page = starts()
    go(page, "next")
    assert "Sunday, 8 pm" in words(page)
    press(page, "when")
    assert plank(page) == "Sunday at 8 pm" and page.locator("[data-press=day][aria-pressed=true]").get_attribute("data-value") == "2"
    assert [one.split("\n")[0] for one in page.locator("[data-press=day]").all_inner_texts()] == ["Today", "Sat", "Sun", "Mon", "Tue", "Wed", "Thu"]
    press(page, "earlier")
    assert plank(page) == "Sunday at 7:30 pm"
    page.locator('[data-press=day][data-value="1"]').click()
    assert plank(page) == "Tomorrow at 7:30 pm"
    page.locator(".the-hour").select_option("12")
    assert plank(page) == "Tomorrow at 6 am" and page.locator("[data-press=earlier]").get_attribute("aria-disabled") == "true"
    press(page, "hour_done")
    ready_name(page)
    assert wanted(club)["hour"] == {"days": 1, "half_hour": 12}


def ready_name(page):
    page.fill("#her-name", "Asha")
    press(page, "invite")
    page.wait_for_selector(".to-copy")


def test_today_offers_only_what_is_still_to_come(club, starts):
    page = starts()
    go(page, "next", "when")
    page.locator('[data-press=day][data-value="0"]').click()
    assert plank(page) == "Tonight at 9 pm", "it is half past eight"
    assert page.locator(".the-hour option").evaluate_all("(all) => all.map((one) => Number(one.value))") == [42, 43, 44, 45, 46, 47]


@pytest.mark.parametrize(
    ("what", "gives"),
    [
        ("m.today({weekday: 6, half_hours: 47}, 40 * 60000)", {"turned": 1, "weekday": 0, "half_hours": 0}),  # the page stays open over midnight
        ("m.comingSunday(m.today({weekday: 6, half_hours: 20}, 0))", {"days": 0, "half_hour": 40}),
        ("m.comingSunday(m.today({weekday: 6, half_hours: 40}, 0))", {"days": 6, "half_hour": 40}),  # this Sunday's hour has begun
        ("m.week(m.today({weekday: 4, half_hours: 47}, 0))[0]", {"days": 0, "weekday": 4, "off": True}),
        ("m.halfHours(m.today({weekday: 4, half_hours: 3}, 0), 0).length", 36),
        ("m.dateOf({weekday: 4}, 2, Date.parse('2026-12-25T20:00:00+05:30'))", "27"),
        ("m.dateOf({weekday: 4}, 2, Date.parse('2026-12-26T20:00:00+05:30'))", ""),  # the phone's clock is a day ahead
    ],
)
def test_the_days_are_those_of_india_as_the_server_says_them(club, starts, what, gives):
    assert starts().evaluate(f"import('/page/js/starting/days.js').then((m) => {what})") == gives


# The last press


def test_without_her_own_first_name_the_field_is_where_the_sentence_points(club, starts):
    page = starts()
    press(page, "next")
    press(page, "invite")
    page.wait_for_selector("text=Your own first name first.")
    assert page.evaluate("document.activeElement.id") == "her-name" and club.said("start_club") == []
    page.keyboard.type("Asha")
    assert "Your own first name first." not in words(page)


def test_the_club_is_made_and_then_the_phones_own_way_of_sending_opens_with_its_address_alone(club, starts):
    page = starts(sheet="sends")
    page.evaluate("localStorage.setItem('club:/', JSON.stringify({secret: 'only-hers'}))")
    ready(page, "Meera", "Rajesh")
    press(page, "invite")
    until(page, f"location.pathname === '/c/{STARTED}'")
    assert wanted(club) == {
        "code": "en", "kind": "together", "name": "Sunday readers", "her": {"name": "Asha", "colour": 0},
        "friends": [{"name": "Meera", "colour": 1}, {"name": "Rajesh", "colour": 2}], "hour": {"days": 2, "half_hour": 40},
    }  # fmt: skip


@pytest.mark.parametrize("does", ["closed", "refuses", "never says", "none"])
def test_whatever_the_sheet_does_the_letter_stands_there_with_the_sentence_and_the_address(club, starts, does):
    page = starts(sheet=does)
    ready(page, "Meera")
    press(page, "invite")
    page.wait_for_selector(".to-copy")
    page.wait_for_timeout(50)
    said = "".join(page.locator(".to-copy").inner_text().split("\n"))
    assert said == f"{SAID}{club.address}/c/{STARTED}" and "s3cret" not in words(page) and "Meera" not in words(page)
    if does != "none":
        assert page.evaluate("shared") == [{"text": SAID, "url": f"{club.address}/c/{STARTED}"}]
    live(page)
    press(page, "to_our_club")
    until(page, f"location.pathname === '/c/{STARTED}'")


def test_she_is_one_person_there_and_at_her_own_book(club, starts):
    page = starts()
    ready(page)
    press(page, "invite")
    page.wait_for_selector(".to-copy")
    kept = page.evaluate("Object.fromEntries(Object.entries(localStorage))")
    assert json.loads(kept["club:/"]) == {"secret": "s3cret"} and kept["last-club"] == STARTED
    assert json.loads(kept[f"club:{STARTED}"]) == {"secret": "s3cret", "name": "Sunday readers", "colour": 0}


def test_the_letter_is_copied_and_where_the_phone_refuses_that_too_it_is_said(club, starts):
    page = starts()
    ready(page)
    press(page, "invite")
    page.wait_for_selector(".to-copy")
    page.evaluate("Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: () => Promise.reject(new DOMException('no', 'NotAllowedError')) } })")
    live(page)
    press(page, "copy")
    page.wait_for_selector("text=This phone did not copy it. Hold the letter, and copy it yourself.")
    page.evaluate("Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: async (text) => void (window.copied = text) } })")
    press(page, "copy")
    page.wait_for_selector("text=Copied. Now send it to them.")
    assert page.evaluate("copied") == f"{SAID}\n{club.address}/c/{STARTED}" and page.locator("#app button.main").inner_text() == "To our club"


@pytest.mark.parametrize(
    ("why", "sentence"),
    [
        ("clubs", "No more new clubs today. Come back tomorrow."),
        ("hour", "That hour is over. Choose another one."),
        ("in_club", "You are in a club already."),
        ("name", "Your own first name first."),
        (None, "That did not work. Press again."),
    ],
)
def test_why_it_was_not_made_is_said_and_all_that_was_chosen_stays(club, starts, why, sentence):
    page = starts(sheet="sends")
    ready(page, "Meera")
    if why:
        club.whys["start_club"] = why
    else:
        club.refused.add("start_club")
    press(page, "invite")
    page.wait_for_selector(f"text={sentence}")
    assert page.evaluate("shared") == [] and page.locator(".chip .its-name").all_inner_texts() == ["Meera"]
    club.whys.clear()
    club.refused.clear()
    press(page, "invite")
    until(page, f"location.pathname === '/c/{STARTED}'")


def test_two_taps_make_one_club(club, starts):
    page = starts()
    ready(page)
    page.evaluate("for (let k = 0; k < 2; k++) document.querySelector('[data-press=invite]').click()")
    page.wait_for_selector(".to-copy")
    assert len(club.said("start_club")) == 1


def test_a_long_name_for_the_club_is_hers_and_an_empty_one_is_the_first_again(club, starts):
    page = starts()
    go(page, "next", "our_name")
    assert page.input_value("#our-name") == "Sunday readers" and page.evaluate("document.activeElement.id") == "our-name"
    page.fill("#our-name", "Our street")
    page.keyboard.press("Enter")
    assert plank(page) == "Our street"
    press(page, "our_name")
    page.fill("#our-name", " ")
    press(page, "name_done")
    assert plank(page) == "Sunday readers"
