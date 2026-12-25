"""The book on its sheet, in a club: under each reader's sentence stands the picture of their own moment, also while the others are far ahead; and on the
panel stands who listens."""

import pytest

from tests.made_pictures import IN, ROWS
from tests.page_server import FIRST, a_night
from tests.page_together_browser import browser, club, friend, friends, live, phone, press, until, wait_for  # noqa: F401
from tests.page_together_paper import on_paper
from tests.page_together_presses import presses_of

pytestmark = pytest.mark.browser
AT = {FIRST + after: name for after, name in ROWS}  # the line at which each moment begins
AHEAD = FIRST + 8  # the others are at the last moment, this reader at the first
TALK = {"number": 8812734551, "line": AHEAD, "by": 1, "open_ms": 0, "invited_ms": 30_000}
WATCH = """() => {
  window.seen = [];
  const name = (pic) => pic?.dataset.key.slice(-7, -5) ?? null;
  const look = () => ({ at: book().currentTime, line: Number(document.querySelector(".sheet p.now")?.dataset.key ?? 0), comes: name(document.querySelector(".moment .pic.in")) });
  window.look = look;
  setInterval(() => seen.push(look()), 40);
}"""


def moment_of(line):
    """The picture that belongs to a line: the one of the last row at or before it."""
    return AT[max(at for at in AT if at <= line)]


def of_another_moment(page):
    return [one for one in page.evaluate("seen") if one["line"] and one["comes"] not in (None, moment_of(one["line"]))]


@pytest.fixture
def behind(club, phone):
    """Somebody whose book stands at the first line, while two others are at the last picture: behind(language) opens their page."""

    def open_page(code="en", lines=30):
        club.read(a_night(lines=lines))
        club.be(code, "paused", "Amma", line=FIRST).people = [friend(0, "reading", AHEAD), friend(2, "reading", AHEAD + 1)]
        club.may_discuss = True
        page = phone(locale=f"{code}-IN")
        page.wait_for_selector(".moment .pic")
        page.evaluate(WATCH)
        return page

    return open_page


@pytest.mark.parametrize("code", ["en", "kn"])
def test_whoever_is_behind_the_others_sees_the_picture_of_their_own_line(behind, club, code):
    page = behind(code)
    assert page.evaluate("[look().line, look().comes]") == [FIRST, "01"]
    press(page, "go_on")
    until(page, f"seen.some((one) => one.line === {FIRST + 3} && one.comes)")
    club.tell_state(people=[friend(0, "ended", FIRST + 29), friend(2, "reading", AHEAD + 4)])
    until(page, f"seen.some((one) => one.line === {FIRST + 4} && one.comes)")
    assert of_another_moment(page) == [], "the others' picture stood under this reader's line"
    seen = {one["line"]: one["comes"] for one in page.evaluate("seen") if one["comes"]}
    assert seen == {FIRST: "01", FIRST + 1: "01", FIRST + 2: "02", FIRST + 3: "02", FIRST + 4: "03"}
    assert "04" not in club.pictures_asked
    # the third line, with its picture, begins at 2.0 s in English and at 3.5 s in Kannada: each goes by the seconds of their own language
    assert {one["comes"] for one in page.evaluate("seen") if 2.3 <= one["at"] <= 3.3} == {{"en": "02", "kn": "01"}[code]}


def test_through_a_stop_an_invitation_and_a_question_it_stays_the_picture_of_their_own_line(behind, club):
    page = behind()

    def is_theirs():
        page.wait_for_timeout(100)
        assert page.evaluate("look().comes") == moment_of(club.you["line"])

    press(page, "go_on")
    until(page, f"look().line === {FIRST + 2}")
    club.tell_state(discussion=TALK)
    page.wait_for_selector(".asks-you")
    is_theirs()
    club.tell_state(discussion=None)
    page.evaluate("phone.answer = 'no'")
    live(page)
    press(page, "ask")
    page.wait_for_selector(".of-no")
    is_theirs()
    live(page)
    press(page, "back")
    page.wait_for_selector(".place-kept")
    is_theirs()
    page.evaluate("phone.answer = 'yes'")
    live(page)
    press(page, "ask")
    until(page, "window.call?.published.length")
    page.evaluate("(ask) => { call.join('svaram'); call.svaram({ t: 'failed', ask }); }", club.asks)
    page.wait_for_selector("button[data-press=ask]")
    is_theirs()
    live(page)
    press(page, "go_on")
    until(page, f"look().line === {FIRST + 4}")
    assert of_another_moment(page) == [] and "04" not in club.pictures_asked


def test_at_the_end_the_last_picture_stays_and_begun_anew_the_first_is_back(club, phone):
    club.read(a_night(lines=8, seconds_a_line=0.6))
    club.be("en", "paused", "Amma", line=FIRST + 6).people = [friend(0, "ended", FIRST + 7)]
    page = phone()
    page.evaluate(WATCH)
    press(page, "go_on")
    page.wait_for_selector(".headline")
    until(page, "look().comes === '04'")
    live(page)
    press(page, "come_in")
    page.wait_for_selector("main.gather")
    page.evaluate("seen.length = 0")
    club.move("reading", line=FIRST)
    until(page, f"seen.some((one) => one.line === {FIRST + 1} && one.comes)")
    assert of_another_moment(page) == []


@pytest.mark.parametrize(("place", "line", "first"), [("room", FIRST, "01"), ("paused", FIRST + 5, "02"), ("door", FIRST, "01")])
def test_the_picture_of_their_line_is_fetched_before_the_book_is_read(club, phone, place, line, first):
    club.be("en", place, "Amma", line=line)
    page = phone()
    wait_for(page, lambda: club.pictures_asked)
    page.wait_for_timeout(150)
    assert club.pictures_asked == [first] and not club.said("go_on")


def test_a_picture_that_comes_late_appears_by_itself(club, phone):
    club.pictures_come.clear()
    club.be("en", "paused", "Amma", line=FIRST)
    page = phone()
    page.wait_for_selector("p.now")
    page.wait_for_timeout(300)
    assert page.locator(".moment img").count() == 0
    club.pictures_come.set()
    page.wait_for_selector(".moment .pic.in", timeout=1500)


@pytest.mark.parametrize("why", ["not there", "no answer"])
def test_a_picture_that_does_not_come_holds_up_neither_the_sound_nor_the_words(club, phone, why):
    if why == "not there":
        for file in (club.folder / "pictures" / IN).iterdir():
            file.unlink()
    else:
        club.pictures_come.clear()
    club.be("en", "paused", "Amma", line=FIRST).people = friends(3, "reading", AHEAD)
    club.may_discuss = True
    page = phone()
    press(page, "go_on")
    until(page, f"document.querySelector('p.now')?.dataset.key === '{FIRST + 2}'")
    assert page.evaluate("!book().paused && book().currentTime > 1.9") and club.pictures_asked
    assert page.locator(".moment").count() == 1 and page.locator("main img").count() == 0, "the paper stands, and no broken image"
    assert [press for press, _ in presses_of("book_four", "en")] == page.locator("main button").evaluate_all("(all) => all.map((one) => one.dataset.press)")


# ---- who listens


@pytest.mark.parametrize("others", [1, 2, 3, 4, 11])
@pytest.mark.parametrize("place", ["paused", "ended"])
def test_up_to_four_stand_there_by_name_and_more_by_their_faces(club, phone, others, place):
    club.be("en", place, "Amma", line=FIRST + 2).people = friends(others, place, FIRST + 4)
    page = phone()
    page.wait_for_selector(".who")
    names = ["You", *(one["name"] for one in club.people)]
    assert page.locator(".who .face .person").count() == others + 1
    assert page.locator(".who .its-name").all_inner_texts() == (names if others < 4 else [])
    if place == "ended":  # there is no bar that says who they are
        assert page.locator(".who li").evaluate_all("(all) => all.map((one) => one.getAttribute('aria-label'))") == names
        assert page.locator(".who").get_attribute("aria-label") == "Who is here"


def test_a_face_has_the_colour_of_its_dot_and_whoever_reads_alone_has_no_row_of_faces(club, phone):
    club.be("en", "paused", "Amma", line=FIRST + 2).people = friends(3, "reading", FIRST + 6)
    page = phone()
    page.wait_for_selector(".place-of >> nth=2")
    colour = "(all) => Object.fromEntries(all.map((one) => [one.closest('[data-key]').dataset.key, one.style.getPropertyValue('--of')]))"
    faces, on_the_bar = (page.locator(what).evaluate_all(colour) for what in (".who .of-figure", ".place-of"))
    assert faces == on_the_bar and len(faces) == 3
    club.tell_state(people=friends(3))  # in the room: nobody else has the book
    page.wait_for_selector(".who", state="detached")
    assert page.locator(".progress").get_attribute("aria-label") == "How far you are"


@pytest.mark.parametrize("others", [3, 11])
def test_three_dots_one_on_the_other_stand_clear_of_the_faces(club, phone, others):
    club.be("en", "paused", "Amma", line=FIRST + 2).people = friends(others, "reading", FIRST + 6)
    club.may_discuss = True
    page = phone()
    page.wait_for_selector(".place-of >> nth=2")
    assert on_paper(page, "stopped_with_friends", "en") == []
    club.tell_state(discussion=TALK)
    page.wait_for_selector(".asks-you")
    assert on_paper(page, "stopped_with_an_invitation", "en") == []


def test_whoever_has_stopped_wears_no_headphones(club, phone):
    club.be("en", "paused", "Amma", line=FIRST + 2).people = [friend(0, "reading", FIRST + 6), friend(2, "paused", FIRST + 1)]
    page = phone()
    page.wait_for_selector(".who")
    wears = page.evaluate("""() => import('/page/js/together/figures.js').then(({ figure }) => [...document.querySelectorAll('.who li')].map((one, k) => {
      const box = document.createElement('i');
      box.innerHTML = figure([1, 0, 2][k], 'phones').text;
      return one.querySelector('.person').outerHTML === box.innerHTML;
    }))""")
    assert wears == [False, True, False]
