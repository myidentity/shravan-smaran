"""The open evening on the book's own night: its real lines from the one at which an evening begins, its pictures, and what the three really say, with a made-up sound of the book, a
made-up LiveKit and a made-up Sarvam. Beside it lies no sound of the three, so their words stand alone, as where nobody has made one."""

import json
import logging

import pytest

from book.pictures import pictures_file
from server.live import Times
from tests.evening_phone import EveningPhone
from tests.made_call import LIBRARY, running
from tests.made_club_svaram import ClubSvaram
from tests.real_night import PART, the_books_night
from tests.test_walk_pictures import WATCH, each_came_at_its_line_and_none_before
from tests.walk import FONTS, Lines
from tests.walk import browser  # noqa: F401
from tests.worker_discussion_sarvam import HARMLESS
from tests.worker_discussion_sarvam import Sarvam as SarvamOfTheTalk
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
SETTLES = 256  # one of the lines that say what Shyam's mother had
DEV = 3  # who says the third turn, which the book has otherwise


@pytest.fixture(scope="module")
def night(tmp_path_factory):
    return the_books_night(tmp_path_factory.mktemp("book"))


@pytest.mark.parametrize("code", ["en", "kn"])
def test_the_end_of_the_night_is_read_with_its_pictures_and_each_says_what_the_file_says(code, night, tmp_path, browser):  # noqa: F811
    evening, log = night.evening(), Lines()
    rows = {line: name for line, name in map(tuple, json.loads(pictures_file(PART, night.folder).read_text(encoding="utf-8"))["by_ear"])}
    of = {turn.said["en"]: HARMLESS for turn in evening.turns if turn.number != 3}
    talk = SarvamOfTheTalk(of=of, line=SETTLES)
    logging.getLogger().addHandler(log)
    phone = EveningPhone(browser, code)
    phone.context.route("**/page/js/livekit.js", lambda route: route.fulfill(content_type="text/javascript", body=LIBRARY.read_text()))
    phone.context.route(FONTS, lambda route: route.abort())
    phone.page.add_init_script(WATCH)
    try:
        with running(tmp_path, night, lambda person: Sarvam(), times=Times(count=1.0), club_svaram=lambda room: ClubSvaram(room, talk)) as app:
            phone.open(f"{app.address}/club")
            phone.tap("join")
            for turn in evening.turns:
                phone.page.locator(".says-it", has_text=turn.said[code]).wait_for(timeout=25_000)
                assert phone.page.locator(".speaking").get_attribute("aria-label") == phone.word("label.speaking", name=phone.word("names")[turn.who - 1])
                if turn.who == DEV:
                    phone.page.locator(".leaf", has_text=night.lines(code)[SETTLES]).wait_for(timeout=15_000)
                    phone.page.get_by_label(phone.word("label.to", name=phone.word("names")[DEV - 1])).wait_for()
                phone.is_clean(*(turn.said[code] for turn in evening.turns))
            phone.sees(phone.word("now_you").split(". ")[0] + ".", timeout=15_000)
            seen = phone.ask_js("() => window.seen")
            assert min(one["line"] for one in seen) == evening.first == 335 and max(one["line"] for one in seen) == night.last
            each_came_at_its_line_and_none_before(seen, rows, begun=evening.first)
            assert not any(turn.said["en"] in line for turn in evening.turns for line in log.lines), "nobody's words in a log, a puppet's neither"
    finally:
        logging.getLogger().removeHandler(log)
        errors = phone.errors
        phone.close()
    assert errors == []
