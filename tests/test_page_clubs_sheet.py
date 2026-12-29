"""The sheet of one club, the way back from it to her place on the shelf, and "Come along": only that brings her page the club's address."""

import json

import pytest

from tests.back_key import COUNTS, back_key, is_left_by_the_next
from tests.page_browser import LOW, settle, wait_for
from tests.page_clubs_browser import browser, clubs, names, opens, opens_the_sheet, says, shown, tap, word  # noqa: F401
from tests.page_clubs_screens import REASONS, reasons
from tests.page_clubs_server import A_SUNDAY, KANNADA, LINK, LONGEST, MOTHERS, OWN, SLOW, SUNDAY, THE_APPS, row
from tests.page_hindi import LANGUAGES, speaks_the_language_of_each_test
from tests.page_evening_screens import holds

pytestmark = pytest.mark.browser
in_its_language = speaks_the_language_of_each_test("clubs")
PLACE = "document.querySelector('.rolls').scrollTop"
WAYS = {"arrow": "button.round", "words": ".wall [data-press=back_to_clubs]"}


def goes_back(page, way):
    if way == "key":
        return back_key(page)
    page.wait_for_timeout(850)
    return page.locator(WAYS[way]).click()


def on_the_sheet(clubs, opens, club, code="en", **how):  # noqa: F811
    page = opens(code, **how)
    settle(page)
    opens_the_sheet(page, club)
    return page


@pytest.mark.parametrize("code", LANGUAGES)
@pytest.mark.parametrize(("club", "kind"), [(SUNDAY, "together"), (LONGEST, "apart"), (SLOW, "letters")])
def test_it_says_what_the_board_said_what_one_will_meet_and_that_anybody_may_read_there(clubs, opens, code, club, kind):  # noqa: F811
    page = on_the_sheet(clubs, opens, club, code)
    row = next(one for one in clubs.visit["shelf"]["clubs"] if one["id"] == club)
    name, about = (word(code, f"ours.{row['ours']}.{one}") for one in ("name", "about")) if row["ours"] else (row["name"], row["about"])
    assert page.locator(".plank .club-name").inner_text() == name and page.locator(".plank .by-us").count() == bool(row["ours"])
    assert page.locator(".wall > .its-words").all_inner_texts() == ([about] if about else [])
    assert page.locator(".its-way b").inner_text() == word(code, "ways", "starting")[kind][0] and page.locator(".its-way p span").inner_text() == word(code, f"in_it.{kind}")
    assert page.locator(".anybody-reads").inner_text() == f"{word(code, 'anybody_reads')} {word(code, 'can_leave')}", "before she joins: who reads there, that she can leave, and what stays"
    assert page.locator(".its-place").inner_text().replace("\n", " ") == word(code, "a_place"), "what the dotted figure is"
    assert page.locator(".foot button").all_inner_texts() == [word(code, "come_along")]
    assert page.locator(".wall .meta b").inner_text() == word(code, "nights", "alone")[row["night"] - 1] and page.locator(".wall .stands").count() == 1
    assert LINK not in page.content() and {message["t"] for message in clubs.heard} == {"hello"}, "nothing was asked for it"


@pytest.mark.parametrize("way", ["arrow", "words", "key"])
@pytest.mark.parametrize("size", [(390, 844), LOW], ids=["844", "664"])
def test_the_way_back_leads_to_her_place_on_the_shelf_to_the_pixel(clubs, opens, way, size):  # noqa: F811
    if way == "words":
        clubs.whys["come_along"] = "gone"  # where that press stands in words
    page = opens("en", size=size, script=COUNTS)
    settle(page)
    page.locator(".mood textarea").fill("something that takes two rows of the field, or even three")
    for club in (OWN, KANNADA):
        place = opens_the_sheet(page, club)
        assert place > 100, "she has moved the shelf"
        if way == "words":
            tap(page, "come_along")
            page.wait_for_selector(".saying-first")
        goes_back(page, way)
        page.wait_for_selector(".its-club")
        page.wait_for_timeout(100)
        assert page.evaluate(PLACE) == place and page.locator(f'[data-value="{club}"]').is_visible()


@pytest.mark.parametrize("way", ["arrow", "key"])
def test_from_one_that_was_found_it_leads_back_to_those_that_were_found_at_their_place(clubs, opens, way):  # noqa: F811
    clubs.brings = reasons("en", SLOW, OWN, MOTHERS)
    page = opens("en", size=LOW, script=COUNTS)
    settle(page)
    says(page, "Somebody to write to")
    page.wait_for_selector(".three-of-them")
    place = opens_the_sheet(page, MOTHERS)
    assert place > 0
    goes_back(page, way)
    page.wait_for_selector(".three-of-them")
    assert [club for club, _ in shown(page)] == [SLOW, OWN, MOTHERS] and page.locator("textarea").input_value() == "Somebody to write to"
    assert page.evaluate(PLACE) == place and len(clubs.said("ask_clubs")) == 1
    back_key(page)
    page.wait_for_selector(".the-evening")
    assert page.locator("button.round").get_attribute("data-press") == "back" and is_left_by_the_next(page)


# "Come along"


def comes_along(page):
    tap(page, "come_along")


def test_the_answer_reaches_her_also_when_the_shelf_was_told_anew_while_she_waited(clubs, opens):  # noqa: F811
    """Somebody has come into the club meanwhile: it is the same club, and the sheet says why she cannot come along today."""
    clubs.silent.add("come_along")
    page = on_the_sheet(clubs, opens, SLOW)
    comes_along(page)
    wait_for(page, lambda: clubs.said("come_along"))
    clubs.stands([{**one, "empty": False} for one in THE_APPS], tell=True)
    wait_for(page, lambda: page.locator(".nobody-in-it").count() == 0)
    clubs.say({"t": "sorry", "n": clubs.said("come_along")[0]["n"], "why": "day"})
    page.wait_for_selector(".notice:not(:empty)")
    assert page.locator(".one-club").count() == 1 and page.locator(".foot [data-press=back_to_clubs]").count() == 1


def test_come_along_asks_once_by_the_clubs_word_and_leads_to_its_address(clubs, opens):  # noqa: F811
    page = on_the_sheet(clubs, opens, SUNDAY)
    page.wait_for_timeout(850)
    page.evaluate("() => { const one = document.querySelector('[data-press=come_along]'); one.click(); one.click(); }")
    page.wait_for_url(f"{clubs.address}/c/{LINK}")
    assert [message["club"] for message in clubs.said("come_along")] == [SUNDAY] and page.url == f"{clubs.address}/c/{LINK}", "and the address says nothing of whence she came"
    assert "shelf" not in json.dumps(clubs.said("hello")[-1]) and "club" not in clubs.said("hello")[-1]


def test_while_it_is_asked_the_press_waits_and_after_no_answer_it_can_be_pressed_again(clubs, opens):  # noqa: F811
    clubs.silent.add("come_along")
    page = on_the_sheet(clubs, opens, SUNDAY)
    comes_along(page)
    assert page.locator("[data-press=come_along]").get_attribute("aria-busy") == "true"
    page.wait_for_selector(".notice:not(:empty)", timeout=4500)
    assert page.locator(".notice").inner_text() == word("en", "did_not_work", "alone") and page.locator("[data-press=come_along]").get_attribute("aria-busy") is None
    clubs.silent.clear()
    comes_along(page)
    page.wait_for_url(f"{clubs.address}/c/{LINK}")


def test_an_answer_that_finds_her_gone_back_leads_nowhere(clubs, opens):  # noqa: F811
    clubs.silent.add("come_along")
    page = on_the_sheet(clubs, opens, SUNDAY)
    comes_along(page)
    wait_for(page, lambda: clubs.said("come_along"))
    goes_back(page, "arrow")
    page.wait_for_selector(".its-club")
    clubs.say({"t": "ok", "n": clubs.said("come_along")[0]["n"], "link": LINK})
    page.wait_for_timeout(400)
    assert page.url == f"{clubs.address}/club" and page.locator(".its-club").count() == 6


@pytest.mark.parametrize("way", ["arrow", "words", "key"])
def test_a_club_that_has_gone_meanwhile_is_not_here_any_more_and_the_shelf_stands_there_without_it(clubs, opens, way):  # noqa: F811
    page = on_the_sheet(clubs, opens, SUNDAY, script=COUNTS)
    clubs.stands([one for one in clubs.visit["shelf"]["clubs"] if one["id"] != SUNDAY], tell=True)
    page.wait_for_timeout(200)
    assert page.locator(".one-club").count() == 1, "nothing is torn from under her eyes"
    comes_along(page)
    page.wait_for_selector(".saying-first")
    assert page.locator(".saying-first").inner_text().replace("\xa0", " ").replace("\n", " ") == "That club is not here any more." and page.locator("button").count() == 2
    goes_back(page, way)
    page.wait_for_selector(".its-club")
    assert "Sunday readers" not in names(page) and len(names(page)) == 5


def test_one_that_was_found_and_has_gone_is_no_answer_any_more(clubs, opens):  # noqa: F811
    clubs.brings = {"how": "found", "clubs": [{"id": SUNDAY, "why": "You hear it together."}]}
    page = opens("en")
    says(page, "Together, please")
    page.wait_for_selector(".three-of-them")
    page.wait_for_timeout(850)
    page.locator(".its-club").click()
    clubs.stands(THE_APPS)
    comes_along(page)
    page.wait_for_selector(".saying-first")
    goes_back(page, "words")
    page.wait_for_selector(".the-evening")
    assert page.locator(".three-of-them").count() == 0 and len(names(page)) == 4


@pytest.mark.parametrize("code", LANGUAGES)
def test_after_ten_a_day_that_is_all_for_today_and_the_press_leads_back(clubs, opens, code):  # noqa: F811
    clubs.whys["come_along"] = "day"
    page = on_the_sheet(clubs, opens, SUNDAY, code)
    comes_along(page)
    page.wait_for_selector(".notice:not(:empty)")
    assert page.locator(".notice").inner_text() == word(code, "all_today", "letters") and page.locator(".foot button").all_inner_texts() == [word(code, "back")]
    goes_back(page, "words")
    page.wait_for_selector(".the-evening")
    assert len(clubs.said("come_along")) == 1


def test_whoever_turns_out_to_be_in_a_club_is_told_so_and_led_to_her_own(clubs, opens):  # noqa: F811
    """She has come into one in another window meanwhile."""
    clubs.whys["come_along"] = "in_club"
    page = on_the_sheet(clubs, opens, SUNDAY, known="hers", script=holds())
    clubs.stands([])
    clubs.visit |= {"you": {"language": "en"}, "club": {"name": "Our street"}}
    comes_along(page)
    page.wait_for_selector(".notice:not(:empty)")
    assert page.locator(".notice").inner_text() == word("en", "why.in_club", "starting")
    goes_back(page, "words")
    page.wait_for_selector("[data-press=to_her_club]")
    assert page.locator(".on-shelf").count() == 0 and page.locator("[data-press=to_her_club]").inner_text() == "To Our street"


def test_what_a_starter_wrote_stands_under_a_club_that_was_found_where_no_other_sentence_does(clubs, opens):  # noqa: F811
    fathers = row("w-1", "ಅಪ್ಪಂದಿರ ಬಳಗ", about="ಮಕ್ಕಳಿಗೆ ಓದಿ ಹೇಳುವ ಅಪ್ಪಂದಿರಿಗೆ.")
    clubs.stands([fathers, A_SUNDAY, *THE_APPS])
    clubs.brings = {"how": "found", "clubs": [{"id": "w-1", "why": fathers["about"]}, {"id": SUNDAY, "why": None}, {"id": SLOW, "why": REASONS["en"][SLOW]}]}
    page = opens("en")
    says(page, "Kannada")
    page.wait_for_selector(".three-of-them")
    assert shown(page) == [("w-1", fathers["about"]), (SUNDAY, None), (SLOW, REASONS["en"][SLOW])]
    assert page.locator(".its-club .its-words").evaluate_all("all => all.map((one) => one.lang)") == ["kn"] and page.locator(".reason").count() == 1
