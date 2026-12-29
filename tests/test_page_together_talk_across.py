"""What one of the others said aloud stands on the screen of whoever reads in another language, in that language: under the names, with the speaker's own words and what put it across. One at a
time, for half a minute at most, and never in the place of anything that Svaram says."""

import pytest

from tests.page_alone_browser import tap
from tests.page_hindi import LANGUAGES
from tests.page_talk_across import CAPTION, FROM_KANNADA, KAVYA, MEERA, NEXT, OTHER, RAJESH, SHORT, TOLD, WHO, across, is_shown, line_on
from tests.page_talk_browser import browser, club, into_the_talk, opens, passes, svaram, text  # noqa: F401
from tests.page_talk_screens import a_fact
from tests.page_talk_server import ME, NUMBER, a_club
from tests.phone import words_in

pytestmark = pytest.mark.browser
both = pytest.mark.parametrize("code", LANGUAGES)
SIGN = {"en": "From Kannada · by AI", "kn": "ಇಂಗ್ಲಿಷ್ ಮಾತಿನ ಎಐ ಅನುವಾದ", "hi": "अंग्रेज़ी से · एआई अनुवाद"}

# Where the point stands, against the name above it and the ground below: how far beside the middle of the name, how far below it, and whether it touches the ground.
POINT = """() => {
  const seat = document.querySelector(".bench .points"), drawn = getComputedStyle(seat, "::after"), at = seat.getBoundingClientRect();
  const name = seat.querySelector("b").getBoundingClientRect(), ground = document.querySelector(".across").getBoundingClientRect();
  const left = at.left + parseFloat(drawn.left) + parseFloat(drawn.marginLeft), top = at.top + parseFloat(drawn.top), wide = parseFloat(drawn.width), high = parseFloat(drawn.height);
  return { beside: left + wide / 2 - (name.left + name.right) / 2, below: top - name.bottom, into: top + high - ground.top, inside: left >= ground.left + 8 && left + wide <= ground.right - 8,
    colour: drawn.backgroundColor === getComputedStyle(document.querySelector(".across")).backgroundColor };
}"""


@pytest.fixture
def page(club, opens):  # noqa: F811
    return into_the_talk(club, opens, many=3)


def rows(page):
    """The three of it, one under the other."""
    return [row for row in page.locator(CAPTION).inner_text().split("\n") if row]


# ---- what stands there


@both
def test_what_she_said_stands_under_the_names_with_her_own_words_and_what_put_it_across(club, opens, code):  # noqa: F811
    page = into_the_talk(club, opens, code, many=3)
    across(page, code)
    translated, said = SHORT[code]
    assert rows(page) == [translated, said, SIGN[code]]
    own = page.locator(f"{CAPTION} .own")
    assert own.get_attribute("lang") == OTHER[code] and own.is_visible()
    sizes = page.evaluate("['.line', '.own', '.by-ai'].map((one) => parseFloat(getComputedStyle(document.querySelector('.across ' + one)).fontSize))")
    assert sizes == sorted(sizes, reverse=True) and sizes[0] == 18 and sizes[2] >= 14
    names, caption, presses = (page.locator(one).first.bounding_box() for one in (".bench", CAPTION, ".foot"))
    assert names["y"] + names["height"] < caption["y"] and caption["y"] + caption["height"] <= presses["y"]


def test_on_a_page_in_hindi_a_line_that_was_said_in_kannada_stands_with_its_own_words_and_says_so(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, "hi", many=3)
    across(page, "hi", FROM_KANNADA, language="kn")
    assert rows(page) == [*FROM_KANNADA["hi"], "कन्नड़ से · एआई अनुवाद"]
    assert page.locator(f"{CAPTION} .own").get_attribute("lang") == "kn" and page.locator(f"{CAPTION} .own").is_visible()


@pytest.mark.parametrize("many", [2, 3, 4])
def test_a_point_goes_up_to_the_name_of_who_said_it(club, opens, many):  # noqa: F811
    page = into_the_talk(club, opens, many=many)
    for person in [one["id"] for one in club.people]:
        across(page, "en", person=person)
        name = next(one["name"] for one in club.people if one["id"] == person)
        page.wait_for_selector(f".points:has-text('{name}')")
        assert page.locator(".points").count() == 1 and page.locator(f"{CAPTION} .face").count() == 0
        at = page.evaluate(POINT)
        assert abs(at["beside"]) <= 1 and 0 <= at["below"] <= 12 and at["into"] >= 1 and at["inside"] and at["colour"], at


def test_the_point_goes_with_the_line(page, club):  # noqa: F811
    across(page, "en")
    page.wait_for_selector(".points")
    club.tell_state(people=[club.people[0]])
    page.evaluate("call.part('p-3')")
    page.wait_for_selector(CAPTION, state="detached")
    assert page.locator(".points").count() == 0


@both
@pytest.mark.parametrize(("many", "away", "person"), [(5, 0, KAVYA), (12, 0, 9), (12, 9, MEERA)])
def test_among_five_and_more_it_begins_with_her_small_figure_and_her_name(club, opens, code, many, away, person):  # noqa: F811
    page = into_the_talk(club, opens, code, many=many, away=away)
    across(page, code, person=person)
    name = next(one["name"] for one in club.people if one["id"] == person)
    assert line_on(page) == f"{name} {SHORT[code][0]}" and page.locator(".points").count() == 0
    colour = next(one["colour"] for one in club.people if one["id"] == person)
    assert page.locator(f"{CAPTION} .face svg").count() == 1 and page.locator(f"{CAPTION} .face").inner_html() == page.evaluate("async (colour) => { const { figure } = await import('/page/js/together/figures.js'); const place = document.createElement('i'); place.innerHTML = figure(colour).text; return place.innerHTML; }", colour)
    figure, name_of_hers = (page.locator(f"{CAPTION} {one}").bounding_box() for one in (".face", ".whose"))
    assert figure["x"] + figure["width"] <= name_of_hers["x"] and figure["y"] < name_of_hers["y"] + name_of_hers["height"]


def test_one_who_is_only_a_face_while_a_board_hangs_is_named_too(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, many=12)
    a_fact(page, "en")
    page.evaluate("[1, 3].forEach((id) => { call.join(`p-${id}`, true); call.speak(`p-${id}`); })")
    across(page, "en", person=KAVYA)
    assert page.locator(f".faces [data-key='{KAVYA}']").count() == 1 and line_on(page).startswith("Kavya ")


def test_what_looks_like_a_tag_stands_there_as_letters(page):
    nasty = "<img src=x onerror='window.broken = 1'>"
    svaram(page, "put_across", person=MEERA, language="kn", text=nasty, said=f"{nasty} & so on")
    assert line_on(page) == nasty and text(page, f"{CAPTION} .own") == f"{nasty} & so on" and text(page, TOLD).startswith(f"Meera: {nasty}")
    assert page.locator("#app img").count() == 0 and page.evaluate("window.broken === undefined")


# ---- one at a time, and gone again


@both
def test_the_next_one_takes_its_place_whoever_says_it(club, opens, code):  # noqa: F811
    page = into_the_talk(club, opens, code, many=3)
    across(page, code)
    across(page, code, NEXT, RAJESH)
    assert rows(page) == [*NEXT[code], SIGN[code]] and "Rajesh" in page.locator(".points").inner_text()


def test_it_goes_half_a_minute_after_it_came_and_the_next_one_has_its_own(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, many=3, clock=True)
    across(page, "en")
    passes(page, 20)
    across(page, "en", NEXT)
    passes(page, 29)
    assert line_on(page) == NEXT["en"][0], "the first one's half a minute is not the second one's"
    page.clock.run_for(1_500)
    assert not is_shown(page) and page.locator(TOLD).inner_text() == ""
    assert page.locator(WHO).count() == 1, "and who Svaram is stands there again"


def test_a_message_that_is_let_go_does_not_make_the_line_before_stay_longer(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, many=3, clock=True)
    across(page, "en")
    passes(page, 20)
    across(page, "en", text=" ")
    across(page, "en", person=ME)
    passes(page, 11)
    assert not is_shown(page)


def test_it_goes_when_who_said_it_leaves_the_call_and_does_not_come_back_with_them(page):
    across(page, "en")
    page.evaluate("call.part('p-1')")
    assert line_on(page) == SHORT["en"][0], "somebody else has gone"
    page.evaluate("call.part('p-3')")
    page.wait_for_selector(CAPTION, state="detached")
    page.evaluate("call.join('p-3')")
    page.wait_for_timeout(100)
    assert not is_shown(page)


def test_it_goes_with_the_talk_and_the_next_talk_begins_without_it(page, club):  # noqa: F811
    club.may_discuss = True
    across(page, "en")
    club.ends("quiet")
    page.wait_for_selector(".talk", state="detached")
    assert not is_shown(page) and SHORT["en"][0] not in page.locator("#app").inner_text()
    club.over = None
    club.opens(number=77).tell_state()
    page.wait_for_selector(".talk")
    page.wait_for_timeout(100)
    assert not is_shown(page)


def test_it_goes_where_another_talk_takes_the_place_of_this_one(page, club):  # noqa: F811
    across(page, "en")
    club.opens(number=77).tell_state()
    page.wait_for_selector(CAPTION, state="detached")
    across(page, "en", NEXT, discussion=77)
    assert line_on(page) == NEXT["en"][0]


def test_it_stays_when_svaram_has_gone(page):
    across(page, "en")
    page.evaluate("call.part('svaram')")
    page.wait_for_timeout(100)
    assert line_on(page) == SHORT["en"][0], "it is what she said, not what Svaram says"


# ---- what is let go by


@pytest.mark.parametrize("who", ["p-3", "p-1"])
def test_from_anybody_but_svarams_place_in_the_call_nothing_is_believed(page, who):
    before = page.evaluate("document.getElementById('app').innerHTML")
    message = {"t": "put_across", "discussion": NUMBER, "person": MEERA, "language": "kn", "text": SHORT["en"][0], "said": SHORT["en"][1]}
    page.evaluate("([who, message]) => call.says(who, message)", [who, message])
    page.wait_for_timeout(100)
    assert page.evaluate("document.getElementById('app').innerHTML") == before


@pytest.mark.parametrize(
    "what",
    [{"discussion": NUMBER - 1}, {"person": ME}, {"person": 9}, {"person": None}, {"text": ""}, {"text": "  "}, {"said": " "}, {"text": None}, {"said": 5}, {"language": None}],
    ids=lambda what: " ".join(f"{key} {value}" for key, value in what.items()),
)  # fmt: skip
def test_what_is_not_as_it_is_agreed_changes_nothing(page, what):
    across(page, "en")
    before = page.evaluate("document.getElementById('app').innerHTML")
    across(page, "en", NEXT, **what)
    page.wait_for_timeout(100)
    assert page.evaluate("document.getElementById('app').innerHTML") == before


def test_a_line_of_her_own_is_not_put_across_to_her_though_her_older_page_is_still_in_the_call(page):
    page.evaluate("id => call.join(`p-${id}`, true)", ME)
    across(page, "en", person=ME)
    page.wait_for_timeout(100)
    assert not is_shown(page)


# ---- read out


WATCHES = """() => {
  window.changed = { told: 0, says: 0 };
  const of = (name) => new MutationObserver((all) => (changed[name] += all.length));
  const all = { childList: true, characterData: true, subtree: true };
  of("told").observe(document.querySelector(".put-across [role=status]"), all);
  of("says").observe(document.querySelector(".hangs"), all);
}"""


@both
def test_it_is_read_out_once_with_her_name_and_not_again_when_the_page_draws_itself_anew(club, opens, code):  # noqa: F811
    page = into_the_talk(club, opens, code, many=3)
    assert page.locator(TOLD).count() == 1 and page.locator(TOLD).inner_text() == "", "its place is there before there is anything to say"
    page.evaluate(WATCHES)
    across(page, code)
    from_ = {"en": "From Kannada, by AI", "kn": SIGN["kn"], "hi": "अंग्रेज़ी से, एआई अनुवाद"}[code]
    assert " ".join(page.locator(TOLD).inner_text().split()) == f"Meera: {SHORT[code][0]} {from_}"
    assert page.locator(CAPTION).get_attribute("aria-hidden") == "true", "or it would be there twice"
    changed = page.evaluate("changed")
    assert changed["told"] > 0 and changed["says"] == 0, "it does not break into what Svaram says"
    page.evaluate("call.speak('p-1')")
    a_fact(page, code)
    page.set_viewport_size({"width": 320, "height": 568})
    page.wait_for_timeout(150)
    page.evaluate("phone.answer = 'wait'")
    tap(page, "talk")
    page.wait_for_selector(CAPTION, state="detached")
    page.evaluate("phone.decide()")
    page.wait_for_selector(CAPTION)
    assert page.evaluate("changed.told") == changed["told"], "nothing of it is said a second time"


def test_what_is_read_out_is_not_seen_and_lets_every_finger_through_to_the_line(page):
    across(page, "en")
    at = page.locator(CAPTION).bounding_box()
    reads = page.locator(TOLD).bounding_box()
    assert abs(reads["y"] + reads["height"] - at["y"] - at["height"]) < 1 and reads["height"] >= at["height"], "a finger that feels its way over the line finds it"
    assert page.evaluate("getComputedStyle(document.querySelector('.put-across [role=status]')).opacity") == "0"
    assert page.evaluate("([x, y]) => document.elementFromPoint(x, y).closest('.across') !== null", [at["x"] + 40, at["y"] + at["height"] / 2])


def test_the_same_words_said_again_are_read_out_again(page):
    across(page, "en", NEXT)
    page.evaluate(WATCHES)
    across(page, "en", NEXT, RAJESH)
    across(page, "en", NEXT, RAJESH)
    assert page.evaluate("changed.told") >= 2 and text(page, TOLD).startswith("Rajesh: Same with us!")


def test_it_waits_politely_and_is_no_part_of_the_board(page):
    live = page.evaluate("[...document.querySelectorAll('.talk [aria-live], .talk [role=status]')].map((one) => [one.getAttribute('aria-live'), one.closest('.hangs') !== null])")
    assert ["assertive", True] not in live and ["assertive", False] not in live
    assert page.locator(".hangs [role=status], .hangs .across").count() == 0


# ---- where else


def test_every_language_that_a_page_can_be_in_has_its_name_in_every_other():
    for code in LANGUAGES:
        assert set(words_in(code)["together"]["languages"]) >= set(LANGUAGES)
        assert "{language}" in words_in(code)["together"]["put_across"]


def test_a_reader_who_comes_back_into_the_talk_finds_nothing_of_what_was_said(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, many=3)
    across(page, "en")
    page.reload()
    page.wait_for_selector(".talk")
    page.wait_for_timeout(200)
    assert not is_shown(page)
    assert a_club(3) == club.people
