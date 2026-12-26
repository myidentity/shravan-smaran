"""What this phone holds of her at her own book beside the secret (when the book suits her, which cards, which name) goes when the secret goes: nothing stays for its next reader.
And once she has finished the night she has finished it, also inside a second reading, which keeps its place."""

import json

import pytest

from tests import page_alone_screens
from tests.page_alone_browser import KEPT, alone, browser, opens, tap  # noqa: F401
from tests.page_cards_server import NIGHT
from tests.page_server import LINK

pytestmark = pytest.mark.browser
HERS = {"secret": "gone", "hour": {"which": "sleep", "day": 1}, "chosen": [8], "signed": "Asha"}


def holds(page, place=KEPT):
    return json.loads(page.evaluate("(place) => localStorage.getItem(place)", place) or "{}")


def holding(**more):
    return f"localStorage.getItem({KEPT!r}) || localStorage.setItem({KEPT!r}, {json.dumps(json.dumps({**HERS, **more}))})"


def test_where_the_server_knows_nobody_by_her_secret_nothing_of_hers_stays(alone, opens):  # noqa: F811
    page = opens(script=holding(), wait="[data-press=begin]")
    assert holds(page) == {}


@pytest.mark.parametrize(("same", "stays"), [(True, {}), (False, {**HERS, "secret": "own"})])
def test_where_a_clubs_page_learns_that_she_is_nobody_hers_goes_and_anothers_stays(alone, opens, same, stays):  # noqa: F811
    """On one phone the club's secret may be hers, or that of somebody else whose own book is at "/"."""
    page = opens(wait="[data-press=begin]")
    page.evaluate("([place, held]) => localStorage.setItem(place, JSON.stringify(held))", [KEPT, {**HERS, "secret": "one" if same else "own"}])
    page.evaluate(f"""async () => {{ const keep = await import("/page/js/keep.js"); keep.keepFor("{LINK}").set("secret", "one"); keep.isNobody(keep.keepFor("{LINK}")); }}""")
    assert holds(page) == stays


def test_it_stays_as_long_as_she_is_known(alone, opens):  # noqa: F811
    alone.be()
    page = opens(known=False, script=holding(secret="s3cret"), wait="[data-press]")
    assert holds(page) == {**HERS, "secret": "s3cret"}


def presses(page):
    return page.locator(".phone.home [data-press]").evaluate_all("all => all.map((one) => one.dataset.press)")


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_inside_a_second_reading_she_has_still_finished_and_goes_on_where_she_was(alone, opens, way):  # noqa: F811
    alone.read(page_alone_screens.a_book(), None)
    alone.be(line=page_alone_screens.LINE, furthest=alone.last, way=way, finished=False).hold(*NIGHT, due=3)
    page = opens(wait=".phone.home")
    assert "go_on" in presses(page) and "restart" not in presses(page)
    tap(page, "go_on")
    page.wait_for_selector(".page" if way == "eye" else ".phone:not(.home)")
    assert alone.you["line"] == page_alone_screens.LINE and alone.said("restart") == []


def test_once_more_begins_at_the_beginning_and_what_was_begun_is_gone_on_with(alone, opens):  # noqa: F811
    """Without a word of the server in between: the page knows by itself that she has begun anew. With Night Two beside it: `test_page_back_nights.py`."""
    alone.read(page_alone_screens.a_book(), None)
    alone.be(line=alone.last, way="eye").hold(*NIGHT, due=3)
    page = opens(wait=".phone.home")
    assert "restart" in presses(page) and "go_on" not in presses(page)
    alone.drop(stay_away=True)
    tap(page, "restart")
    page.wait_for_selector(".page")
    page.wait_for_timeout(1300)
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert "go_on" in presses(page) and "restart" not in presses(page)
    assert alone.said("restart") == [] and alone.you["finished"]
