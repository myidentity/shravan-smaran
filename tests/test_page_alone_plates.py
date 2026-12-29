"""The pictures for whoever reads herself: each stands once in the text, right after its line, like a plate in a book. It is fetched a screen ahead, has its
height before it comes, closes when it cannot be had, and makes nobody who simply reads on "ahead". The book itself is read here."""

import pytest

from tests.page_alone_book import BOOK, LAST, the_book
from tests.page_alone_browser import STILL, alone, browser, has, opens, scroll_to, seen, settle, tap  # noqa: F401
from tests.page_browser import LOW, wait_for
from tests.page_server import FIRST

pytestmark = pytest.mark.browser

PLATES = BOOK.pictures().plates
FAR = min(line for line in PLATES if line > FIRST + 20)  # the first plate that is nowhere near when the page opens
CODES = pytest.mark.parametrize("code", ["en", "kn"])
STANDS = "line => document.querySelector(`[data-line='${line}']`).getBoundingClientRect().top"
AFTER = """[...document.querySelectorAll(".plate")].map((plate) => [Number(plate.previousElementSibling.dataset.line), plate.dataset.key.slice(-7, -5)])"""


@pytest.fixture
def text(alone, opens):
    """The book by eye at one of its lines."""

    def begin(code="en", line=FIRST, hold=None, **phone):
        the_book(alone)
        alone.be(code, way="eye", line=line, finished=False)
        page = opens(locale=f"{code}-IN", **phone)
        settle(page)
        if hold:
            page.route("**/picture/**", hold)
        tap(page, "go_on")
        page.wait_for_selector(".page")
        return page

    return begin


@CODES
def test_each_of_the_nine_stands_once_right_after_its_own_line(text, code):
    page = text(code)
    assert dict(page.evaluate(AFTER)) == PLATES and len(page.evaluate(AFTER)) == 9, "in both languages after the same lines"


def test_each_is_fetched_a_screen_ahead_and_none_sooner(alone, text):
    asked = []
    page = text(hold=lambda route: (asked.append(route.request.url[-7:-5]), route.continue_()))
    page.wait_for_timeout(300)
    assert PLATES[FAR] not in asked and "10" not in asked, asked
    page.evaluate("""line => { const page = document.querySelector(".page"), own = page.querySelector(`[data-line="${line}"]`);
      page.scrollTop += own.getBoundingClientRect().top - page.getBoundingClientRect().bottom - page.clientHeight * 0.8; }""", FAR)
    wait_for(page, lambda: PLATES[FAR] in asked)
    assert FAR not in seen(page), "before it is to be seen"
    assert len(asked) == len(set(asked)), "and none twice"


def only(name, held):
    """This picture is not answered yet; the others come."""
    return lambda route: held.append(route) if route.request.url.endswith(f"/{name}.webp") else route.continue_()


def test_it_has_its_height_before_its_picture_comes(text):
    held = []
    page = text(line=FAR - 1, hold=only(PLATES[FAR], held))
    wait_for(page, lambda: held)
    its = "line => { const plate = document.querySelector(`[data-line='${line}'] + .plate`); return [plate.getBoundingClientRect().height, plate.querySelectorAll('img').length]; }"
    (before, none), below = page.evaluate(its, FAR), page.evaluate(STANDS, FAR + 1)
    held[0].continue_()
    page.wait_for_function("line => document.querySelector(`[data-line='${line}'] + .plate img`)", arg=FAR)
    assert (before, none) == (page.evaluate(its, FAR)[0], 0) and before >= 150
    assert page.evaluate(STANDS, FAR + 1) == below, "nothing moves when it comes"


ONCE_MORE = """async (name) => { const { pictures } = await import("/page/js/pictures.js");
  const [address, one] = [...pictures.held].find(([address]) => address.endsWith(`/${name}.webp`)); one.failed = 1; pictures.want(address); }"""


@pytest.mark.parametrize("answer", ["404", "none"])
def test_one_that_cannot_be_had_closes_and_her_line_stays_where_it_stood(alone, text, answer):
    held, line = [], 299  # the moment of line 305 is another: this picture was not fetched before the book opened
    page = text(line=305, hold=only(PLATES[line], held))
    wait_for(page, lambda: held)
    page.wait_for_timeout(STILL)
    scroll_to(page, 306, down=-30)
    page.wait_for_timeout(100)
    stood = [page.evaluate(STANDS, her) for her in (306, 307)]
    assert page.locator(".plate").count() == 9
    for route in held:
        route.fulfill(status=404) if answer == "404" else route.abort()
    page.wait_for_function("document.querySelectorAll('.plate').length === 8")
    page.wait_for_timeout(100)
    assert [page.evaluate(STANDS, her) for her in (306, 307)] == pytest.approx(stood, abs=1), "her line has jumped"
    gap = "line => { const [a, b] = [line, line + 1].map((n) => document.querySelector(`[data-line='${n}']`).getBoundingClientRect()); return b.top - a.bottom; }"
    assert page.evaluate(gap, line) == pytest.approx(page.evaluate(gap, line + 1), abs=1), "no hole is left"
    assert page.evaluate("[...document.images].every((image) => !image.complete || image.naturalWidth > 0)"), "no broken image"

    held.clear()  # some time later the page asks for it once more: its place opens again only when it is really there
    page.evaluate(ONCE_MORE, PLATES[line])
    wait_for(page, lambda: held)
    alone.tell_state()
    page.wait_for_timeout(200)
    assert page.locator(".plate").count() == 8, "an empty place opens and closes before her eyes"
    held[0].continue_()
    page.wait_for_function("document.querySelectorAll('.plate').length === 9")
    page.wait_for_timeout(100)
    assert [page.evaluate(STANDS, her) for her in (306, 307)] == pytest.approx(stood, abs=1), "nor does she lose her line when it comes after all"


def test_one_that_gets_no_answer_leaves_its_paper_and_the_text_goes_on(alone, text):
    page = text(line=FAR - 1, hold=only(PLATES[FAR], []))
    page.wait_for_timeout(STILL)
    assert page.locator(".plate").count() == 9 and page.locator(f"[data-line='{FAR}'] + .plate img").count() == 0
    assert alone.you["furthest"] == seen(page)[-1] > FAR


# Reads on from every line of the book, always by the same part of what can be read on the screen, and counts as the page does (`look` in
# js/alone/numbers.js). Gives how many of these readers were told that they are ahead. `bare`: the text without its plates.
READS_ON = """async ([steps, bare]) => {
  const { look } = await import("/page/js/alone/numbers.js"), page = document.querySelector(".page");
  for (const plate of page.querySelectorAll(".plate")) plate.style.display = bare ? "none" : "";
  const start = page.getBoundingClientRect().top - page.scrollTop, room = page.getBoundingClientRect().height - 26;
  const lines = [...page.querySelectorAll("[data-line]")].map((line) => { const { top, bottom } = line.getBoundingClientRect(); return { n: Number(line.dataset.line), top: top - start, bottom: bottom - start }; });
  const isTold = (from, top, step) => {
    let her = { line: from, furthest: from - 1 };
    for (let at = Math.max(0, top - 4); at < lines.at(-1).bottom; at += room * step) {
      const whole = lines.filter((line) => line.top >= at - 0.5 && line.bottom <= at + room + 0.5);
      if (whole.length) her = look(her, whole[0].n, whole.at(-1).n);
      if (her.ahead) return true;
    }
    return false;
  };
  return steps.flatMap((step) => lines.filter(({ n, top }) => isTold(n, top, step))).length;
}"""


@CODES
@pytest.mark.parametrize("size", [(390, 844), LOW, (412, 915), (360, 640), (320, 568)])
def test_whoever_reads_on_and_passes_nothing_over_is_never_told_that_she_is_ahead(text, code, size):
    assert text(code, size=size).evaluate(READS_ON, [[1.0, 0.95, 0.9, 0.75, 0.6, 0.4], False]) == 0


@CODES
def test_on_a_low_phone_a_hasty_swipe_past_a_plate_is_told_so_hardly_oftener_than_one_in_the_bare_text(text, code):
    """Longer than the screen: a few sentences are passed over unread. Plates a quarter higher would make it more than twice as often."""
    page, hasty = text(code, size=LOW), [1.02, 1.04, 1.055, 1.07, 1.1, 1.15]
    with_plates, bare = page.evaluate(READS_ON, [hasty, False]), page.evaluate(READS_ON, [hasty, True])
    assert 0 < with_plates <= bare * 1.5, (with_plates, bare)


@CODES
def test_the_first_seven_sentences_and_on_a_screenful_at_a_time_on_a_low_phone(alone, text, code):
    page = text(code, size=LOW)
    alone.you = {**alone.you, "furthest": FIRST - 1}
    while alone.you["furthest"] < FIRST + 14:
        page.wait_for_timeout(STILL)
        assert not has(page, "read_far") and alone.you["line"] == seen(page)[0] and alone.you["furthest"] == seen(page)[-1]
        page.evaluate("document.querySelector('.page').scrollBy(0, document.querySelector('.page').clientHeight - 26)")


def test_where_the_listening_stopped_the_stroke_marks_the_sentence(alone, opens):
    the_book(alone)
    alone.be(line=FIRST + 4)
    page = opens()
    tap(page, "go_on")
    tap(page, "read")
    kept = page.locator(".page .kept")
    assert "You listened up to here" in kept.inner_text() and kept.get_attribute("data-line") == str(FIRST + 4)
    drawn = kept.evaluate("one => { const { borderImageSource, width, height, borderTopWidth } = getComputedStyle(one, '::before'); return [borderImageSource, parseFloat(width), parseFloat(height) + 2 * parseFloat(borderTopWidth)]; }")
    assert "stroke.webp" in drawn[0] and drawn[1] == 15 and drawn[2] >= kept.evaluate("one => one.getBoundingClientRect().height") - 12, "as long as the sentence"


def test_the_last_line_can_stand_at_the_top_in_the_book_itself(text):
    page = text(line=LAST, size=LOW)
    page.wait_for_timeout(200)
    assert seen(page)[0] == LAST, "under it stands the next milestone, or room"
