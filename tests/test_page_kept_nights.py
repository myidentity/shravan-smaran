"""What she kept from each of two nights: a picture a night, the newest finished one's first, one quiet press to the other's; and what she chose for one stays as it was when she chooses for the other."""

import json

import pytest

from tests.page_alone_browser import KEPT, alone, browser, everything, opens, tap  # noqa: F401
from tests.page_alone_server import SECRET
from tests.page_alone_texts import a_book, a_second
from tests.page_cards_server import NIGHT, NIGHT_TWO
from tests.page_kept_browser import COPIES, NO_SHEET, PAINTS, TAKES, handed, holds, on_it, presses, to_the_picture
from tests.page_goes_on_screens import the_end
from tests.page_server import a_night, the_night_after

pytestmark = pytest.mark.browser
LATER = {"due": 3}
TITLES = {number: [card["title"]["en"] for card in cards] for number, cards in ((1, NIGHT), (2, NIGHT_TWO))}
UNDER = {1: "Shyam’s Mother, Milestone One", 2: "Shyam’s Mother, Milestone Two"}
OTHER = "[data-press=kept_of]"


def finished_both(server, code="en", *, line=None):
    server.read(a_book(), a_second())
    last = server.book.numbered(2).last
    server.be(code, line=line or last, furthest=last, finished=line is None).hold(*NIGHT, *NIGHT_TWO, **LATER).own_name = "Asha"
    return server


def shown(page):
    """(the line under the headline, which cards) of the picture that was made last."""
    words = " ".join(on_it(page))
    [under] = [one for one in UNDER.values() if one in words]
    return under, [title for number in TITLES for title in TITLES[number] if title in words]


def of(number):
    return UNDER[number], TITLES[number]


def to_the_other(page, number):
    tap(page, "kept_of", number)
    page.wait_for_function("(under) => window.painted.at(-1).words.some(({ words }) => words === under)", arg=UNDER[number])
    page.wait_for_selector(".picture img")
    page.wait_for_timeout(100)


def phone_keeps(**more):
    return f"localStorage.getItem({KEPT!r}) || localStorage.setItem({KEPT!r}, {json.dumps(json.dumps({'secret': SECRET, **more}))});"


def test_from_the_first_screen_it_is_that_of_the_newest_night_she_has_finished_and_one_quiet_press_leads_to_the_other(alone, opens):  # noqa: F811
    finished_both(alone)
    page = to_the_picture(opens(script=PAINTS + TAKES, wait=".phone.home"))
    assert shown(page) == of(2) and page.locator(OTHER).all_inner_texts() == ["Milestone One"]
    assert "quiet" in page.locator(OTHER).get_attribute("class") and page.locator(".main").count() == 1
    to_the_other(page, 1)
    assert shown(page) == of(1) and page.locator(OTHER).all_inner_texts() == ["Milestone Two"]
    assert [one["night"] for one in alone.said("night_cards")] == [2, 1]
    to_the_other(page, 2)
    assert shown(page) == of(2)
    tap(page, "leave_kept")
    page.wait_for_selector(".phone.home")


def test_also_while_she_hears_night_one_once_more(alone, opens):  # noqa: F811
    """Her place is in Night One, and what she finished last is Two."""
    finished_both(alone, line=alone.book.numbered(1).first + 8)
    assert shown(to_the_picture(opens(script=PAINTS + TAKES, wait=".phone.home"))) == of(2)


@pytest.mark.parametrize("second", ["not_here", "not_begun", "inside"])
def test_who_has_finished_night_one_alone_finds_its_picture_and_no_word_of_another(alone, opens, second):  # noqa: F811
    alone.read(a_book(), None if second == "not_here" else a_second())
    alone.be(line=alone.last, furthest=alone.last + (20 if second == "inside" else 0)).hold(*NIGHT, **LATER)
    page = to_the_picture(opens(script=PAINTS + TAKES, wait=".phone.home"))
    assert shown(page) == of(1) and page.locator(OTHER).count() == 0 and "Milestone Two" not in everything(page)


@pytest.mark.parametrize(("way", "number"), [("ear", 1), ("ear", 2), ("eye", 2)])
def test_at_the_end_of_a_night_it_is_that_nights(alone, opens, way, number):  # noqa: F811
    """At One's end also for whoever has finished Two long ago: by ear, where she stops the book there; by eye it goes on under the text, and has no end."""
    one = a_night(lines=30)
    alone.read(one, the_night_after(one, lines=30))
    last = alone.book.numbered(2).last
    alone.be(line=alone.book.numbered(number).last, furthest=last, way=way, finished=False).hold(*NIGHT, *NIGHT_TWO, **LATER)
    page = opens(script=PAINTS + TAKES, wait=".phone.home")
    page.locator("[data-press=go_on]").wait_for()
    the_end(page, way)
    page.wait_for_selector(".phone.the-end" if way == "ear" else ".at-the-last-line [data-press=share_kept]")
    assert shown(to_the_picture(page)) == of(number)
    tap(page, "leave_kept")
    page.wait_for_selector(".phone.the-end" if way == "ear" else ".page")


def test_what_goes_with_it_names_its_night(alone, opens):  # noqa: F811
    finished_both(alone)
    page = to_the_picture(opens(script=PAINTS + TAKES, wait=".phone.home"))
    tap(page, "send_kept")
    page.wait_for_function("window.handed.length > 0")
    assert handed(page)["same"] and handed(page)["text"] == f"I reached Milestone Two of “Shyam’s Mother”. This is what I kept from it.\n{alone.address}"
    to_the_other(page, 1)
    tap(page, "send_kept")
    page.wait_for_function("window.handed.length > 1")
    assert handed(page)["same"] and handed(page)["text"].startswith("I reached Milestone One of ")


def takes_away(page, number):
    tap(page, "change_kept")
    page.wait_for_selector(".to-choose")
    page.locator(f'[data-press=choose_card][data-value="{number}"]').click()
    page.locator(".main[data-press=change_done]").click()
    page.wait_for_selector(".picture img")
    page.wait_for_timeout(100)


@pytest.mark.parametrize("first", [1, 2])
def test_choosing_for_one_night_forgets_nothing_of_the_other(alone, opens, first):  # noqa: F811
    finished_both(alone)
    page = to_the_picture(opens(script=PAINTS + TAKES + phone_keeps(), known=False, wait=".phone.home"))
    away = {1: 2, 2: 13}  # the second card of the one, the third of the other
    left = {1: [TITLES[1][0], TITLES[1][2]], 2: TITLES[2][:2]}
    if first == 1:
        to_the_other(page, 1)
    takes_away(page, away[first])
    assert shown(page) == (UNDER[first], left[first])
    to_the_other(page, 3 - first)
    assert shown(page) == of(3 - first), "nothing was chosen for this one yet"
    takes_away(page, away[3 - first])
    to_the_other(page, first)
    assert shown(page) == (UNDER[first], left[first])
    assert holds(page)["chosen"] == {"1": [1, 3], "2": [11, 12]}
    page.reload()
    page.wait_for_selector(".phone.home")
    assert shown(to_the_picture(page)) == (UNDER[2], left[2]), "also when she comes back"


def test_a_list_that_a_phone_has_from_before_is_night_ones(alone, opens):  # noqa: F811
    finished_both(alone)
    page = to_the_picture(opens(script=PAINTS + TAKES + phone_keeps(chosen=[1, 3], signed="Meera"), known=False, wait=".phone.home"))
    assert shown(page) == of(2) and on_it(page)[-1] == "Meera", "her name is hers on both"
    takes_away(page, 11)
    assert holds(page)["chosen"] == {"1": [1, 3], "2": [12, 13]}
    to_the_other(page, 1)
    assert shown(page) == (UNDER[1], [TITLES[1][0], TITLES[1][2]])


def test_who_presses_from_one_to_the_other_while_they_come_sees_the_one_she_pressed_last(alone, opens):  # noqa: F811
    finished_both(alone)
    page = opens(script=PAINTS + TAKES, wait=".phone.home")
    alone.silent.add("night_cards")
    tap(page, "share_kept")
    page.wait_for_selector(".being-made")
    assert page.locator(OTHER).inner_text() == "Milestone One"
    tap(page, "kept_of", 1)
    alone.silent.clear()
    late, now = (alone.night_cards({"n": 0, "night": number}) for number in (2, 1))
    asked = [one["n"] for one in alone.said("night_cards")]
    alone.say({**now, "n": asked[1]})
    alone.say({**late, "n": asked[0]})
    page.wait_for_selector(".picture img")
    page.wait_for_timeout(300)
    assert shown(page) == of(1)


def test_where_the_phone_has_no_sheet_the_press_is_there_too_and_what_is_said_has_its_room(alone, opens):  # noqa: F811
    finished_both(alone)
    page = to_the_picture(opens(script=PAINTS + NO_SHEET + COPIES, wait=".phone.home", size=(390, 664)))
    assert presses(page)[:2] == ["leave_kept", "kept_of"]
    tap(page, "copy_words")
    page.wait_for_selector(".notice:not(:empty)")
    said, other = (page.locator(one).bounding_box() for one in (".notice", OTHER))
    assert other is None or said["x"] + said["width"] <= other["x"] or said["y"] >= other["y"] + other["height"]
