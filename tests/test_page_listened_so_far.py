""""You listened up to here" stands only for somebody who has listened: at her own book, or with her club."""

import pytest

from tests.page_alone_browser import alone, browser, opens, tap  # noqa: F401
from tests.page_browser import until
from tests.page_server import FIRST

pytestmark = pytest.mark.browser
MARK = ".page .kept"


def reads_herself(page, press="begin", value="eye"):
    tap(page, press, value)
    page.wait_for_selector(".page [data-line]")
    page.wait_for_timeout(200)


@pytest.mark.parametrize("way", [None, "ear", "eye"])
def test_whoever_has_heard_nothing_of_it_yet_has_no_mark(alone, opens, way):  # noqa: F811
    """Somebody already, through her club: with no way of her own here."""
    alone.be(line=FIRST, furthest=FIRST - 1, way=way)
    page = opens()
    reads_herself(page)
    assert page.locator(MARK).count() == 0 and page.get_by_text("You listened up to here").count() == 0


def test_nor_whoever_is_nobody_yet(alone, opens):  # noqa: F811
    page = opens()
    reads_herself(page)
    assert page.locator(MARK).count() == 0


@pytest.mark.parametrize("line", [FIRST, FIRST + 5])
def test_whoever_heard_it_with_her_club_keeps_hers(alone, opens, line):  # noqa: F811
    alone.be(line=line, way=None)
    page = opens()
    reads_herself(page, "read", None)
    assert page.locator(MARK).get_attribute("data-line") == str(line) and "You listened up to here" in page.locator(MARK).inner_text()


def test_whoever_listens_and_then_reads_has_it_where_she_stopped(alone, opens):  # noqa: F811
    page = opens()
    tap(page, "begin", "ear")
    until(page, "!book().paused && book().currentTime > 2.1")
    tap(page, "read")
    page.wait_for_selector(MARK)
    assert int(page.locator(MARK).get_attribute("data-line")) >= FIRST + 2
