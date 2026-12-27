"""What counts as read, and what the server is told after a lost line: the page's own small rules, each by itself."""

import pytest

from tests.page_alone_browser import alone, browser, opens  # noqa: F401
from tests.page_server import FIRST

pytestmark = pytest.mark.browser


@pytest.fixture
def rule(opens):
    page = opens()

    def run(file, name, *given):
        return page.evaluate(f"async (given) => (await import('/page/js/alone/{file}.js')).{name}(...given)", list(given))

    return run


@pytest.mark.parametrize(
    ("line", "furthest", "view", "then"),
    [
        (10, 9, (10, 15), (10, 15, False)),  # the first screen
        (10, 15, (12, 17), (12, 17, False)),  # a little further
        (10, 15, (2, 7), (2, 15, False)),  # looking back: only her place
        (10, 15, (22, 27), (22, 27, False)),  # just as many lines lie between as the screen holds
        (10, 15, (23, 28), (10, 15, True)),  # one more: looking ahead
        (10, 15, (300, 305), (10, 15, True)),  # a fling
        (10, 15, (12, 72), (10, 15, False)),  # more than sixty lines are no screen
        (10, 15, (12, 71), (12, 71, False)),
    ],
)
def test_what_a_still_screen_counts_for(rule, line, furthest, view, then):
    now = rule("numbers", "look", {"line": line, "furthest": furthest}, *view)
    assert (now["line"], now["furthest"], now["ahead"]) == then


LAST = 60  # of the night


@pytest.mark.parametrize(
    ("views", "kept"),
    [
        ([(10, 15), (11, 16), (12, 17), (16, 21)], [(16, 21)]),  # one after the other, slowly: the newest says it all
        ([(10, 15), (13, 18), (22, 27), (29, 34)], [(13, 18), (22, 27), (29, 34)]),  # each needed, or the next would be looking ahead
        ([(10, 15), (16, 21), (12, 17)], [(16, 21), (12, 17)]),  # back again: how far she came stays
        ([(10, 15), (16, 21), (14, 19), (12, 17), (11, 16)], [(16, 21), (11, 16)]),  # and so it does however slowly she goes back
        ([(10, 15), (16, 21), (12, 17), (14, 21)], [(14, 21)]),
        ([(50, 55), (55, 60), (52, 57), (50, 55)], [(55, 60), (50, 55)]),
    ],
)
def test_without_a_line_as_few_views_are_kept_as_bring_the_server_to_the_same_numbers(rule, views, kept):
    first = views[0][0] - 1
    untold, now = [], {"line": first, "furthest": first}
    for one in views:
        view = dict(zip(("first", "last"), one, strict=True))
        untold = rule("numbers", "withView", untold, view, now["furthest"], LAST)
        now = rule("numbers", "look", now, *one)
        assert not now["ahead"]
    assert [(view["first"], view["last"]) for view in untold] == kept
    there = {"line": first, "furthest": first}
    for view in untold:
        there = rule("numbers", "look", there, view["first"], view["last"])
    assert there == now


def test_a_night_that_was_finished_without_a_line_is_not_lost_when_she_goes_back_in_it_or_on_into_the_next(rule):
    """`furthest` was there before: she has begun it anew, and only the view of its last line says that she has come to its end again."""
    at_its_end = rule("numbers", "withView", [], {"first": 55, "last": 60}, 60, 60)
    back = rule("numbers", "withView", at_its_end, {"first": 52, "last": 57}, 60, 60)
    on = rule("numbers", "withView", at_its_end, {"first": 61, "last": 66}, 60, 90)
    assert [view["first"] for view in back] == [55, 52] and [view["first"] for view in on] == [55, 61]


HERE = {"place": "reading", "way": "ear", "line": FIRST + 3, "code": "en"}


@pytest.mark.parametrize(
    ("here", "there", "told"),
    [
        ({"place": "door"}, None, None),
        ({}, None, ["begin", {"code": "en", "way": "ear"}]),
        ({"place": "text", "way": "eye"}, None, ["begin", {"code": "en", "way": "eye"}]),
        ({}, ("reading", "ear"), None),
        ({}, ("paused", "ear"), ["go_on", {"way": "ear"}]),
        ({"place": "paused"}, ("reading", "ear"), ["pause", {"line": FIRST + 3}]),
        ({"place": "paused"}, ("text", "eye"), ["go_on", {"way": "ear"}]),
        ({"place": "text", "way": "eye"}, ("reading", "ear"), ["go_on", {"way": "eye", "line": FIRST + 3}]),
        ({"place": "text", "way": "eye"}, ("asking", "eye"), ["pause", {}]),
        ({"place": "ended"}, ("reading", "ear"), ["ended", {}]),
        ({"place": "door"}, ("reading", "ear"), ["leave", {}]),
        ({"place": "asking"}, ("paused", "ear"), None),
        ({"line": FIRST - 1}, ("ended", "ear"), ["restart", {"way": "ear"}]),  # she has begun again, or gone back by eye
        ({"place": "paused", "line": FIRST - 1}, ("reading", "ear"), ["restart", {"way": "ear"}]),
        ({"place": "door", "code": "kn"}, ("door", "ear"), ["language", {"code": "kn"}]),
        ({"code": "kn"}, ("door", "ear"), ["language", {"code": "kn"}]),
        ({"code": "kn"}, ("reading", "ear"), ["leave", {}]),  # a language is changed at the first screen only
    ],
)
def test_what_brings_the_server_to_where_the_page_is(rule, here, there, told):
    there = there and {"place": there[0], "way": there[1], "language": "en", "line": FIRST, "furthest": FIRST}
    assert rule("numbers", "nextPress", {**HERE, **here}, there) == told
