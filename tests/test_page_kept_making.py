"""What stands on the screen is the file. Until it is there nothing can be sent, an older one never is, the page's letters are waited for, but not for long, and without a line there
is a way on."""

import json

import pytest

from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_browser import _font
from tests.page_kept_browser import COPIES, NO_SHEET, PAINTS, TAKES, finished, handed, painted, presses, the_picture, to_the_picture

pytestmark = pytest.mark.browser

# Every picture is made only when the test lets it: `window.let(k)` gives the k-th one its letters, and nobody loses patience meanwhile (3000 ms in `file.js`).
SLOWLY = """window.waits = []; { const real = document.fonts.load.bind(document.fonts), later = window.setTimeout; let asked = 0;
  document.fonts.load = (font, words) => { if (asked++ % 3 === 0) window.waits.push([]); return new Promise((come) => window.waits.at(-1).push(() => come(real(font, words)))); };
  window.setTimeout = (does, wait, ...more) => (wait === 3000 ? 0 : later(does, wait, ...more)); window.let = (k) => window.waits[k].forEach((one) => one()); }"""
MAIN = ".send-row .main"


def off(page, press="send_kept"):
    return page.locator(f"[data-press={press}]").get_attribute("aria-disabled") == "true"


def made(page, many):
    page.wait_for_function("(many) => window.waits.length === many", arg=many)


@pytest.mark.parametrize(("sheet", "press"), [(TAKES, "send_kept"), (NO_SHEET + COPIES, "keep_picture")])
def test_until_the_file_is_there_nothing_can_be_sent_or_kept(alone, opens, sheet, press):  # noqa: F811
    page = the_picture(alone, opens, script=sheet + SLOWLY, ready=".being-made")
    made(page, 1)
    assert off(page, press) and page.locator(".being-made [role=status]").inner_text() == "One moment."
    page.locator(MAIN).click(force=True)
    page.wait_for_timeout(100)
    assert page.evaluate("[window.handed?.length ?? 0, document.querySelectorAll('.picture img').length]") == [0, 0]
    page.evaluate("window.let(0)")
    page.wait_for_selector(".picture img")
    assert not off(page, press) and not has(page, "being-made")


def test_a_second_change_while_the_first_is_being_made_only_the_last_counts(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES + SLOWLY, ready=".being-made")
    made(page, 1)
    for name in ("Meera", "Ravi"):
        tap(page, "change_kept")
        page.locator("input").fill(name)
        tap(page, "change_done")
    page.wait_for_selector(".being-made")
    made(page, 3)
    page.evaluate("window.let(2)")
    page.wait_for_selector(".picture img")
    page.evaluate("[window.let(1), window.let(0)]")
    page.wait_for_timeout(300)
    tap(page, "send_kept")
    page.wait_for_function("window.handed.length > 0")
    assert handed(page)["same"] and page.evaluate("window.painted.map((one) => one.words.at(-1).words)") == ["Ravi", "Meera", "Asha"]
    last = page.evaluate("""async () => { const size = (await (await fetch(document.querySelector(".picture img").src)).blob()).size;
      return [size, window.handed[0].files[0].size]; }""")
    page.evaluate("window.waits.length = 0")
    tap(page, "leave_kept")
    tap(page, "share_kept")
    made(page, 1)
    page.evaluate("window.let(0)")
    page.wait_for_selector(".picture img")
    again = page.evaluate("async () => (await (await fetch(document.querySelector('.picture img').src)).blob()).size")
    assert last == [again, again], "the file is the one with the last name on it"


def test_an_older_picture_is_neither_shown_nor_sent_after_a_change(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES + SLOWLY, ready=".being-made")
    made(page, 1)
    page.evaluate("window.let(0)")
    page.wait_for_selector(".picture img")
    tap(page, "change_kept")
    page.locator("[data-press=choose_card]").first.click()
    tap(page, "change_done")
    page.wait_for_selector(".being-made")
    assert off(page) and page.locator(".picture img").count() == 0
    page.wait_for_timeout(850)
    page.locator(MAIN).click(force=True)
    page.wait_for_timeout(100)
    assert page.evaluate("window.handed") == []
    made(page, 2)
    page.evaluate("window.let(1)")
    page.wait_for_selector(".picture img")
    tap(page, "send_kept")
    page.wait_for_function("window.handed.length > 0")
    assert handed(page)["same"]


def test_it_does_not_wait_for_a_moment_in_which_the_phone_has_nothing_to_do(alone, opens):  # noqa: F811
    """Chrome gives a canvas's `toBlob` only the time that is left over: here none ever is."""
    the_picture(alone, opens, script=TAKES + "HTMLCanvasElement.prototype.toBlob = () => {};")


def letters_that_wait():
    """Google's pieces of a font do not come until `let()`; all else does."""
    held, state = [], {"open": False}

    def route(one):
        if "gstatic" in one.request.url and not state["open"]:
            return held.append(one)
        return _font(one)

    def let():
        state["open"] = True
        for one in held:
            _font(one)

    return route, let


def test_after_three_seconds_the_phones_own_letters_stand_there_and_the_pages_as_soon_as_they_come(alone, opens):  # noqa: F811
    route, let = letters_that_wait()
    finished(alone)
    page = opens(script=PAINTS + TAKES, late_fonts=route, wait="[data-press=share_kept]")
    page.wait_for_timeout(850)
    page.evaluate("() => { window.since = performance.now(); new MutationObserver(() => { if (document.querySelector('.picture img')) window.stood ??= performance.now(); }).observe(document.body, { childList: true, subtree: true }); }")
    page.locator("[data-press=share_kept]").click()
    page.wait_for_selector(".picture img", timeout=6000)
    took = page.evaluate("window.stood - window.since")
    assert 2900 < took < 4000, "three seconds, and not longer"
    own, first = painted(page), page.locator(".picture img").get_attribute("src")
    assert presses(page) == ["leave_kept", "change_kept", "send_kept"]
    let()
    page.wait_for_function("(first) => document.querySelector('.picture img') && document.querySelector('.picture img').src !== first", arg=first)
    now = painted(page)
    assert page.evaluate("window.painted.length") == 2, "made anew once"
    assert [one["words"] for one in now["words"]][-1] == "Asha" and now["words"][-1]["wide"] != own["words"][-1]["wide"]
    tap(page, "send_kept")
    page.wait_for_function("window.handed.length > 0")
    assert handed(page)["same"]


def test_a_font_that_cannot_be_had_at_all_holds_nothing_up(alone, opens):  # noqa: F811
    finished(alone)
    page = opens(script=PAINTS + TAKES, late_fonts=lambda one: one.abort() if "gstatic" in one.request.url else _font(one), wait="[data-press=share_kept]")
    page.wait_for_timeout(850)
    page.locator("[data-press=share_kept]").click()
    page.wait_for_selector(".picture img", timeout=2500)


@pytest.mark.parametrize("code", ["en", "kn"])
def test_without_a_line_there_is_a_press_and_the_arrow_and_with_one_the_picture(alone, opens, code):  # noqa: F811
    finished(alone, code)
    alone.silent.add("night_cards")
    page = opens(script=TAKES, wait="[data-press=share_kept]", locale=f"{code}-IN")
    to_the_picture(page, ".no-cards")
    assert page.locator(".crown h1").inner_text() == {"en": "No connection just now.", "kn": "ಈಗ ಸಂಪರ್ಕ ಇಲ್ಲ."}[code]
    assert presses(page) == ["leave_kept", "ask_again"] and page.locator(".main").inner_text() == {"en": "Try again", "kn": "ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ"}[code]
    tap(page, "leave_kept")
    to_the_picture(page, ".no-cards")
    tap(page, "ask_again")
    page.wait_for_selector(".being-made", timeout=1000)  # she sees that it is tried
    page.wait_for_selector(".no-cards")
    alone.silent.clear()
    tap(page, "ask_again")
    page.wait_for_selector(".picture img")


def test_a_press_that_comes_too_early_for_the_server_is_no_dead_end(alone, opens):  # noqa: F811
    """It says `sorry` where it does not know yet that she has finished."""
    finished(alone)
    alone.why = {"night_cards": "here"}
    page = opens(script=TAKES, wait="[data-press=share_kept]")
    to_the_picture(page, ".no-cards")
    alone.why = {}
    page.wait_for_selector(".picture img", timeout=8000)


def test_when_the_line_comes_back_the_picture_comes_by_itself(alone, opens):  # noqa: F811
    finished(alone)
    page = opens(script=TAKES, wait="[data-press=share_kept]")
    page.wait_for_timeout(300)
    alone.drop(stay_away=True)
    to_the_picture(page, ".no-cards")
    alone.open = True
    page.wait_for_selector(".picture img", timeout=12000)


def test_a_page_that_a_newer_one_has_replaced_is_hers_again_with_this_press(alone, opens):  # noqa: F811
    finished(alone)
    page = opens(script=TAKES, wait="[data-press=share_kept]")
    page.wait_for_timeout(300)
    alone.say({"t": "replaced"})
    page.wait_for_timeout(200)
    to_the_picture(page)


def test_an_answer_that_comes_after_she_has_gone_back_opens_nothing(alone, opens):  # noqa: F811
    finished(alone)
    page = opens(script=PAINTS + TAKES + SLOWLY, wait="[data-press=share_kept]")
    to_the_picture(page, ".being-made")
    made(page, 1)
    tap(page, "leave_kept")
    page.evaluate("window.let(0)")
    page.wait_for_timeout(300)
    assert has(page, "share_kept") and page.locator(".picture").count() == 0


def test_when_the_server_knows_her_no_more_the_picture_with_her_name_goes(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES)
    alone.you = None
    alone.drop()
    page.wait_for_selector("[data-press=begin]", timeout=8000)
    assert json.loads(page.evaluate("localStorage.getItem('club:/')")) == {} and page.locator(".picture").count() == 0
