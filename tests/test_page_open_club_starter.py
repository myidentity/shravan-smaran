"""What whoever started a club has on its page: who may find it, behind the club's name; and taking somebody out of it. `server/MESSAGES.md`, "Starting one that anybody may find" and "Taking somebody out"."""

import pytest

from tests.page_club_screens import of_the_club
from tests.page_hindi import LANGUAGES, speaks_the_language_of_each_test
from tests.page_open_club_server import club  # noqa: F401
from tests.page_together_browser import browser, live, phone, press, until, words  # noqa: F401
from tests.phone import words_in

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", LANGUAGES)
in_its_language = speaks_the_language_of_each_test("club")
WAYS = pytest.mark.parametrize("kind", ["together", "apart", "letters"])
NIKHIL = 3  # `of_the_club(2)`, the second of the others


@pytest.fixture
def opened(phone):  # noqa: F811
    def open_page(code="en", **how):
        page = phone(locale=f"{code}-IN", wait="main.our-club", **how)
        live(page)
        return page

    return open_page


def go(page, name, value=None):
    """A press, past the moment in which one that has just come takes none."""
    page.locator(f'button[data-press="{name}"]' + (f'[data-value="{value}"]' if value is not None else "")).last.click()
    page.wait_for_timeout(870)


def shown(page):
    return " ".join(words(page).split())


def its_presses(page):
    return [one.get_attribute("data-press") for one in page.locator(".foot button").all()]


# Who may find it


@CODES
@WAYS
@pytest.mark.parametrize("door", ["open", "off", "shut"])
def test_the_clubs_name_says_who_may_find_it_and_leads_to_changing_that(club, opened, code, kind, door):  # noqa: F811
    club.on_its_page(code, door, kind=kind)
    page, say = opened(code), words_in(code)["open_club"]
    assert page.locator(".its-door small").inner_text().strip() == say["door"][door]
    go(page, "its_door")
    assert " ".join(page.locator("h1").inner_text().split()) == say["door_head"][door] and say["door_says"][door] in shown(page)
    assert its_presses(page) == {"open": ["take_off", "let_nobody", "our_page"], "off": ["put_back", "let_nobody", "our_page"], "shut": ["let_people", "our_page"]}[door]
    go(page, "our_page")
    assert page.locator(".its-door").count() == 1 and club.said("set_door") == []


@CODES
@WAYS
@pytest.mark.parametrize("door", ["open", "off", "shut"])
def test_it_says_there_too_how_somebody_is_taken_out_whichever_way_the_door_stands(club, opened, code, kind, door):  # noqa: F811
    """And what it says is so: a press on them on the club's page leads there."""
    club.on_its_page(code, door, kind=kind)
    page, say = opened(code), words_in(code)["open_club"]
    go(page, "its_door")
    assert page.locator(".wall .about").all_inner_texts() == [f"{say['door_says'][door]} {say['takes_out']}"]
    go(page, "our_page")
    page.locator("[data-press=who]").first.click()
    page.wait_for_selector("[data-press=take_out]")


def test_each_press_does_what_it_says_and_the_screen_says_how_it_is_now(club, opened):  # noqa: F811
    page, say = opened() if club.on_its_page() else None, words_in("en")["open_club"]
    go(page, "its_door")
    for name, door in (("take_off", "off"), ("put_back", "open"), ("let_nobody", "shut"), ("let_people", "off"), ("let_nobody", "shut")):
        go(page, name)
        assert club.said("set_door")[-1]["door"] == door and " ".join(page.locator("h1").inner_text().split()) == say["door_head"][door]


def test_whoever_has_only_taken_her_place_is_not_offered_to_put_it_back(club, opened):  # noqa: F811
    club.on_its_page(door="off")
    club.doors = ["shut"]
    page = opened()
    go(page, "its_door")
    assert its_presses(page) == ["let_nobody", "our_page"]


@WAYS
def test_nobody_else_has_it_and_nobody_in_a_club_by_invitation(club, opened, kind):  # noqa: F811
    club.on_its_page(started=False, kind=kind)
    page = opened()
    assert page.locator(".its-door").count() == 0 and page.locator("p.place").count() == 1
    club.on_its_page(door="invited", kind=kind)
    club.tell_state()
    page.wait_for_selector(".led")
    assert page.locator(".its-door").count() == 0 and page.locator("[data-press=leave_club]").count() == 1


def test_a_press_that_did_not_work_says_so_and_changes_nothing(club, opened):  # noqa: F811
    club.on_its_page()
    club.refused.add("set_door")
    page = opened()
    go(page, "its_door")
    go(page, "take_off")
    assert page.locator(".notice:not(:empty)").count() == 1 and its_presses(page)[0] == "take_off"


@WAYS
@pytest.mark.parametrize("door, stands", [("open", 1), ("off", 1), ("shut", 0), ("invited", 1)])
def test_no_invitation_is_sent_where_it_would_let_nobody_in(club, opened, kind, door, stands):  # noqa: F811
    club.on_its_page(door=door, kind=kind)
    assert opened().locator("[data-press=invite]").count() == stands


# Taking somebody out


@CODES
@WAYS
def test_in_an_open_club_it_asks_once_and_then_whether_nobody_new_shall_come_in(club, opened, code, kind):  # noqa: F811
    club.on_its_page(code, kind=kind)
    page, say = opened(code), words_in(code)["open_club"]
    go(page, "who", NIKHIL)
    assert page.locator("[data-press=let_in_again]").count() == 0 and its_presses(page) == ["take_out", "our_page"]
    go(page, "take_out")
    assert " ".join(page.locator("h1").inner_text().split()) == say["take_out_sure"].format(name="Nikhil") and say["what_they_wrote"] in shown(page)
    assert its_presses(page) == ["our_page", "take_out_sure"] and club.said("take_out") == [], "nothing has happened yet"
    go(page, "take_out_sure")
    assert [one["person"] for one in club.said("take_out")] == [NIKHIL]
    assert " ".join(page.locator("h1").inner_text().split()) == say["nobody_new"] and say["why_nobody_new"].format(name="Nikhil") in shown(page)
    assert page.locator(".foot button").all_inner_texts() == [say["leave_open"], say["yes"]]


@pytest.mark.parametrize("answer, door", [("let_nobody", "shut"), ("leave_open", None)])
def test_yes_shuts_it_and_no_leaves_it_open_and_both_lead_to_the_clubs_page(club, opened, answer, door):  # noqa: F811
    club.on_its_page()
    page = opened()
    for name in ("who", "take_out", "take_out_sure"):
        go(page, name, NIKHIL)
    go(page, answer)
    assert [one["door"] for one in club.said("set_door")] == ([door] if door else [])
    assert page.locator(".its-door").count() == 1 and "Nikhil" not in shown(page)


@pytest.mark.parametrize("door", ["shut", "invited"])
def test_where_nobody_new_comes_in_anyway_or_by_invitation_that_is_not_asked(club, opened, door):  # noqa: F811
    club.on_its_page(door=door)
    page = opened()
    for name in ("who", "take_out", "take_out_sure"):
        go(page, name, NIKHIL)
    assert page.locator("main.locked-out").count() == 0 and "Nikhil" not in shown(page) and club.said("set_door") == []


@CODES
def test_by_invitation_it_stands_beside_letting_somebody_in_again_and_says_that_the_invitation_still_opens_it(club, opened, code):  # noqa: F811
    club.on_its_page(code, "invited")
    page, say = opened(code), words_in(code)
    go(page, "who", NIKHIL)
    assert its_presses(page) == ["take_out", "let_in_again"]
    go(page, "take_out")
    assert say["open_club"]["invited_again"].format(name="Nikhil") in shown(page)
    go(page, "our_page")
    assert club.said("take_out") == [] and "Nikhil" in shown(page)


@pytest.mark.parametrize("door", ["open", "invited"])
@pytest.mark.parametrize("many", [3, 7])
def test_whoever_has_no_name_can_be_taken_out_too_and_has_nothing_to_be_let_in_with(club, opened, door, many):  # noqa: F811
    club.on_its_page(door=door, kind="together", people=[of_the_club(0), of_the_club(2, name=""), *(of_the_club(k) for k in range(3, 1 + many))])
    page = opened()
    go(page, "who", NIKHIL)
    assert "Guest" in page.locator("h1").inner_text() and its_presses(page) == ["take_out", "our_page"]
    for name in ("take_out", "take_out_sure"):
        go(page, name, NIKHIL)
    assert [one["person"] for one in club.said("take_out")] == [NIKHIL]


def test_a_name_that_waits_has_no_press(club, opened):  # noqa: F811
    club.on_its_page(door="invited", kind="together", people=[of_the_club(0), of_the_club(2, "not_begun", **{"in": False}), of_the_club(3)])
    page = opened()
    assert [one.get_attribute("data-value") for one in page.locator("[data-press=who]").all()] == ["2", "4"]


def test_when_it_did_not_work_the_question_stays_and_says_so(club, opened):  # noqa: F811
    club.on_its_page()
    club.refused.add("take_out")
    page = opened()
    for name in ("who", "take_out", "take_out_sure"):
        go(page, name, NIKHIL)
    assert page.locator(".notice:not(:empty)").count() == 1 and its_presses(page) == ["our_page", "take_out_sure"]


def test_whoever_is_taken_out_finds_their_own_book_and_this_phone_forgets_the_club(club, opened):  # noqa: F811
    club.on_its_page(started=False)
    page = opened()
    page.evaluate("""() => { const held = JSON.stringify({ secret: "hers", been: true }); localStorage.setItem(`club:${location.pathname.slice(3)}`, held); localStorage.setItem("club:/", held); }""")
    page.reload()
    page.wait_for_selector("main.our-club")
    club.say({"t": "left"})
    until(page, "location.pathname === '/'")
    assert page.evaluate("[...Object.keys(localStorage)].filter((one) => one.startsWith('club:'))") == ["club:/"]


# A letter that cannot stand there


@CODES
@pytest.mark.parametrize("why, block, key", [("words", "open_club", "cannot_stand"), ("wait", "open_club", "one_moment"), ("day", "letters", "all_today")])
def test_what_the_guard_says_of_a_letter_stands_under_it_and_her_words_stay(club, opened, code, why, block, key):  # noqa: F811
    club.on_its_page(code, started=False, mine="finished")
    club.whys["send_letter"] = why
    page = opened(code)
    go(page, "write", 1)
    page.fill("#letter", "My mother too.")
    go(page, "letter_send")
    assert page.locator(".notice:not(:empty)").inner_text() == words_in(code)[block][key] and page.input_value("#letter") == "My mother too."
    if why == "day":
        return
    assert page.locator("[data-press=letter_send]").get_attribute("aria-disabled") != "true", "the same words can be sent once more"
    go(page, "write_back")
    go(page, "write", 1)
    assert page.input_value("#letter") == "My mother too.", "they are kept, and do not only stand in the field"
    club.whys.clear()
    page.fill("#letter", "Mine as well.")
    assert page.locator(".notice:not(:empty)").count() == 0
    go(page, "letter_send")
    assert club.said("send_letter")[-1]["words"] == "Mine as well."
