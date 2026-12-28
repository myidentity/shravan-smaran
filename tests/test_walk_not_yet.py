"""A newcomer asks the book itself for what comes later: the real page, the real server and the real Svaram, with a made-up Sarvam that chooses the line. Fourteen seconds into "Shyam's Mother" he wants to know what the son
is worried about; he is told that it comes, and in how many minutes, and one press leads there. At the milestone's end he asks for what no line tells. By ear and by eye, in both languages, and never loaded again."""

import json
import shutil
import subprocess

import pytest

from book.cut import FOLDER
from book.reading import Night
from tests.page_alone_browser import scroll_to, seen, tap
from tests.page_browser import browser, until, wait_for  # noqa: F401
from tests.page_not_yet_screens import sentence, types
from tests.phone import words_in
from tests.test_walk_alone import Alone, Sarvams
from tests.test_worker_ahead import there
from tests.where import three_words
from tests.worker_stand_ins import NO_LINE_ANSWERS_IT, stands_on

pytestmark = pytest.mark.browser
PART, LAUGH, FIRST = 2, 297, 252  # "But women will laugh at me."
QUESTION = {"en": "What is the concern of the son?", "kn": "ಮಗನ ಚಿಂತೆ ಏನು?"}
WELL = {"en": "Does his mother get well again?", "kn": "ಅವನ ತಾಯಿಗೆ ಮತ್ತೆ ಹುಷಾರಾಗುತ್ತದಾ?"}
MINUTES = {"en": "About 2 minutes from here.", "kn": "ಇಲ್ಲಿಂದ ಸುಮಾರು 2 ನಿಮಿಷ."}  # 137 seconds of the sound, and 146 in Kannada


class Chooses(Sarvams):
    """Holds back what comes later, and finds the line that tells it where it is one of those to choose from; for any other question none."""

    def __init__(self, code):
        super().__init__(code)
        self.later = True

    async def _check(self, **request):
        asked = request["questions"]
        if "there 0 0" in asked:
            self.asked_to_check.append(request)
            return await self._next([], there(0.95))
        if "line" in asked:
            self.asked_to_check.append(request)
            is_his = QUESTION[self.code] in asked["line"]["instructions"] and str(LAUGH) in asked["line"]["criteria"]
            return await self._next([], stands_on({LAUGH: 0.9}) if is_his else NO_LINE_ANSWERS_IT)
        return await super()._check(**request)


@pytest.fixture(scope="module")
def the_book(tmp_path_factory):
    """Milestone One with its real lines, pictures and seconds, and a silence as long as its sound. Milestone Two is not here."""
    folder = tmp_path_factory.mktemp("book")
    texts, sounds = folder / "texts", folder / "sounds"
    texts.mkdir()
    for file in FOLDER.iterdir():
        if file.is_file() and file.suffix != ".m4a" and "night-02" not in file.name:
            shutil.copy(file, texts / file.name)
    (texts / "pictures").symlink_to(FOLDER / "pictures")
    for language in ("en", "kn"):
        times = json.loads((texts / f"night-01.{language}.part-{PART}.times.json").read_text(encoding="utf-8"))
        (sounds / language).mkdir(parents=True)
        silence = ["-f", "lavfi", "-i", "anullsrc=r=8000:cl=mono", "-t", str(times["seconds"]), "-c:a", "aac", "-movflags", "+faststart"]
        subprocess.run(["ffmpeg", "-v", "error", *silence, str(sounds / language / f"part-{PART}.m4a")], check=True)
    return Night(folder=texts, sounds=sounds, part=PART)


@pytest.fixture
def opens(tmp_path, the_book, browser, monkeypatch):  # noqa: F811
    monkeypatch.setattr("tests.test_walk_alone.Sarvams", Chooses)
    begun = []

    def begin(code):
        begun.append(Alone(tmp_path, the_book, browser, code))
        return begun[0].__enter__()

    yield begin
    begun[0].__exit__(None, None, None)


def told(page):
    return [one.strip() for one in page.locator(".told").inner_text().split("\n") if one.strip()]


def main(page):
    one = page.locator(".wall .main")
    return one.get_attribute("data-press"), one.inner_text().strip()


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize("way", ["ear", "eye"])
def test_a_newcomer_is_told_where_it_is_and_one_press_leads_there(opens, code, way):
    app = opens(code)
    page, words = app.open(), words_in(code)
    tap(page, "begin", way)
    if way == "ear":
        until(page, "!book().paused && book().currentTime > 0.2")
        page.evaluate("book().currentTime = 14")
        wait_for(page, lambda: app.her and app.her["line"] >= FIRST + 3)
    else:
        page.wait_for_selector("article.page")
        page.wait_for_timeout(1300)
    types(page, QUESTION[code])
    line = app.her["line"]
    assert told(page) == [sentence(code, "held_here"), *([MINUTES[code]] if way == "ear" else [])]
    assert main(page) == ("go_on", words["alone"]["not_yet"]["reads_on"] if way == "ear" else words["letters"]["read_on"])
    his = app.night.line(code, LAUGH)
    assert not three_words(" ".join(told(page)), his) and his not in "".join(app.frames), "no word of what stands there, on the screen or on its way"
    app.is_hers(page, QUESTION[code])

    # And nothing goes on until he presses.
    page.wait_for_timeout(1500)
    assert app.her["line"] == line and page.evaluate("book().paused")
    tap(page, "go_on")
    if way == "ear":
        until(page, "!book().paused")
        wait_for(page, lambda: app.her["place"] == "reading" and app.her["line"] in (line, line + 1))
        page.wait_for_timeout(600)  # it moves: only then is a jump of the sound a jump of the book
        page.evaluate(f"book().currentTime = {149.0 if code == 'en' else 161.0}")
        page.locator(".now").get_by_text(his).wait_for(timeout=9000)  # the line that told it, after so many minutes
    else:
        page.wait_for_selector(".told", state="detached")
        assert seen(page)[0] == line


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize("way", ["ear", "eye"])
def test_at_the_milestones_end_he_is_told_that_it_is_not_here_and_led_where_the_end_leads(opens, code, way):
    app = opens(code)
    page, words = app.open(), words_in(code)
    tap(page, "begin", way)
    last = app.night.last
    if way == "ear":
        until(page, "!book().paused && book().currentTime > 0.2")
        page.evaluate("book().currentTime = book().duration - 3")
        wait_for(page, lambda: app.her["place"] == "ended", seconds=12)
        page.wait_for_selector("[data-press=back_to_it], .crown [data-press]")
        page.wait_for_timeout(900)
        page.get_by_role("button", name=words["alone"]["label"]["back"]).click()  # his cards have come first
        page.wait_for_selector(".phone.the-end")
    else:
        page.wait_for_selector("article.page")
        counts = lambda: app.her["furthest"] >= seen(page)[-1]  # a screen that is left before it has counted, also the first one, leaves the next one ahead of him
        wait_for(page, counts)
        while seen(page)[-1] < last:
            scroll_to(page, seen(page)[-1])
            wait_for(page, counts)
        wait_for(page, lambda: app.her["furthest"] == last)
        page.wait_for_timeout(1300)
    types(page, WELL[code])
    assert told(page) == [sentence(code, "held_nowhere"), words["back"]["goes_on"]]
    assert main(page) == ("cards", words["cards"]["see"])
    tap(page, "cards")
    page.wait_for_selector(".phone.cards, .cards")
    assert not page.locator(".told").count()
