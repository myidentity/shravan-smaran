"""Her page is open while a part is recorded anew: it was given the old times, and the old sound is gone. Through the real page and the real server, by ear."""

import subprocess

import pytest

from book.night import times_file, write_json
from tests.made_night import FIRST, LAST, PART, night_in
from tests.page_alone_browser import tap
from tests.page_browser import browser, until, wait_for  # noqa: F401
from tests.test_walk_alone import Alone

pytestmark = pytest.mark.browser
LONG = 3.0  # seconds of a line as it is said now: before it was one


@pytest.fixture
def made_night(tmp_path):
    """Of one test alone: its sound is written over."""
    return night_in(tmp_path / "book")


@pytest.fixture
def app(tmp_path, made_night, browser):  # noqa: F811
    with Alone(tmp_path, made_night, browser, "en") as app:
        yield app


def recorded_anew(night):
    """Other files on the disk, and the server started once more: what it had read of the times is forgotten. Her page knows nothing of it."""
    path, lines = night.numbered(1).sound("en"), LAST - FIRST + 1
    tone = ["-f", "lavfi", "-i", f"sine=frequency=700:duration={lines * LONG}", "-c:a", "aac", "-movflags", "+faststart"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *tone, str(path)], check=True)
    starts = {str(FIRST + place): place * LONG for place in range(lines)}
    write_json(times_file("en", PART, night.folder), {"language": "en", "part": PART, "seconds": lines * LONG, "starts": starts})
    for one in (night, *night.nights):
        one._times.clear()


def test_the_page_goes_on_with_the_new_sound_and_the_new_times_at_her_line(app, made_night):
    page = app.open()
    answers = []
    page.on("response", lambda answer: "/sound/" in answer.url and answers.append((answer.status, answer.url)))
    tap(page, "begin", "ear")
    until(page, f"!book().paused && book().currentTime > 3.2")
    before = page.evaluate("book().currentSrc")
    recorded_anew(made_night)
    page.evaluate("book().load()")  # the phone has let go of what it held, as it does with a sound it has not heard for long
    until(page, f"book().currentSrc !== {before!r} && !book().paused && book().currentTime > 0.1")
    assert (410, before) in answers, "the old sound is not given any more"
    now, line = page.evaluate("book().currentTime"), app.her["line"]
    assert FIRST + 3 <= line and (line - FIRST) * LONG <= now < (line - FIRST + 1) * LONG, "her line begins later in the new sound, and there it goes on"
    assert page.evaluate("Math.round(book().duration)") == (LAST - FIRST + 1) * LONG
    wait_for(page, lambda: app.her["line"] == line + 1, seconds=8)
    assert page.evaluate("book().currentTime") == pytest.approx((line + 1 - FIRST) * LONG, abs=1), "and the next line is marked when it is said"


def test_who_has_stopped_goes_on_in_the_new_sound_when_she_presses(app, made_night):
    page = app.open()
    tap(page, "begin", "ear")
    until(page, "!book().paused && book().currentTime > 2.2")
    tap(page, "pause")
    line, before = app.her["line"], page.evaluate("book().currentSrc")
    recorded_anew(made_night)
    page.evaluate("book().load()")
    until(page, f"book().src !== {before!r}")
    assert page.evaluate("book().paused"), "nothing sounds by itself for who has stopped"
    tap(page, "go_on")
    until(page, f"!book().paused && book().currentTime > {(line - FIRST) * LONG}")
    assert page.evaluate("book().currentTime") < (line - FIRST + 1) * LONG


def test_a_sound_that_fails_and_is_the_same_as_before_is_not_asked_for_without_end(app, made_night):
    page = app.open()
    asked = []
    page.on("request", lambda request: ("/sound/en" in request.url or "/night/en" in request.url) and asked.append(request.url))
    tap(page, "begin", "ear")
    until(page, "!book().paused && book().currentTime > 1.2")
    page.route("**/sound/en.m4a*", lambda route: route.abort())
    asked.clear()
    page.evaluate("book().load()")
    page.wait_for_timeout(1500)
    assert len([one for one in asked if "/night/" in one]) <= 2, asked
