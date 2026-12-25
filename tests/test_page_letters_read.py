"""What they wrote, as somebody reads it who has finished the night: each in her language with the writer's own words open under it, never an error, never an empty letter."""

import pytest

from tests.page_browser import LOW
from tests.page_letters_screens import LONG, MOTHER, SHY, TREE, WENT, at_the_page, theirs, twelve_letters
from tests.page_letters_server import club  # noqa: F401
from tests.page_together_browser import browser, live, phone, until, wait_for, words  # noqa: F401
from tests.test_page_club_page import tap

pytestmark = pytest.mark.browser
SENTENCE = "Rajesh’s own words for now. English comes a little later."
LETTERS = """[...document.querySelectorAll('.letter')].map((one) => ({
  from: one.querySelector('.from').innerText, reads: one.querySelector('.reads').innerText, own: one.querySelector('.as-written .own')?.innerText ?? null,
  says: [...one.querySelectorAll('.whose-words')].map((said) => said.innerText), presses: [...one.querySelectorAll('button')].map((press) => press.dataset.press)}))"""


def opened(phone, first=".letter", **more):  # noqa: F811
    page = phone(wait="main.writes", **more)
    tap(page, "letters")
    page.wait_for_selector(first)
    return page


def shown(page):
    return page.evaluate(LETTERS)


def test_each_stands_in_her_language_with_its_writers_own_words_open_under_it(club, phone):  # noqa: F811
    at_the_page(club, "en")
    theirs(club, 2, SHY, "en")
    club.has(3, WENT["en"], "en")
    club.has(1, TREE["en"], "en", you=True)
    page = opened(phone)
    assert shown(page) == [
        {"from": "Nikhil", "reads": SHY["en"], "own": SHY["kn"], "says": ["Nikhil’s own words:"], "presses": []},
        {"from": "Meera", "reads": WENT["en"], "own": None, "says": [], "presses": []},
        {"from": "You", "reads": TREE["en"], "own": None, "says": [], "presses": ["take_back"]},
    ]
    assert page.locator(".as-written .own").is_visible() and page.locator(".where").inner_text() == "After Night One"
    page.wait_for_timeout(2300)
    assert "for now" not in words(page), "nothing of these is still to come"


def test_a_reader_of_kannada_sees_the_english_words_under_hers(club, phone):  # noqa: F811
    at_the_page(club, "kn")
    theirs(club, 2, SHY, "kn")
    page = opened(phone, locale="kn-IN")
    assert page.locator(".as-written .own").inner_text() == SHY["en"] and page.locator(".as-written .own").is_visible()


def test_her_own_stands_as_she_wrote_it_also_when_she_reads_in_another_language_now(club, phone):  # noqa: F811
    at_the_page(club, "en")
    club.has(1, TREE["kn"], "kn", you=True)
    page = opened(phone)
    assert page.locator(".reads").is_visible() and shown(page)[0]["reads"] == TREE["kn"] and shown(page)[0]["says"] == []


# ---- until it is in her language


def test_the_writers_words_stand_there_at_once_and_after_two_seconds_it_says_why(club, phone):  # noqa: F811
    at_the_page(club, "en")
    number = club.has(0, MOTHER["kn"], "kn", comes=True)
    page = opened(phone)
    page.wait_for_timeout(1500)
    assert shown(page)[0] == {"from": "Rajesh", "reads": MOTHER["kn"], "own": None, "says": [], "presses": []} and page.locator(".reads").is_visible()
    page.wait_for_selector(".whose-words", timeout=1200)
    assert shown(page)[0]["says"] == [SENTENCE]
    club.letter(number)["put"] = {"en": MOTHER["en"]}
    club.tell_letters()
    page.wait_for_selector(".as-written")
    assert shown(page)[0] == {"from": "Rajesh", "reads": MOTHER["en"], "own": MOTHER["kn"], "says": ["Rajesh’s own words:"], "presses": []}


def test_one_that_comes_within_two_seconds_never_says_it(club, phone):  # noqa: F811
    at_the_page(club, "en")
    number = club.has(0, MOTHER["kn"], "kn", comes=True)
    page = phone(wait="main.writes")
    page.evaluate("""() => { window.said = []; new MutationObserver(() => { const now = document.querySelector('.whose-words')?.innerText;
      if (now && said.at(-1) !== now) said.push(now); }).observe(document.getElementById('app'), { childList: true, subtree: true, characterData: true }); }""")
    tap(page, "letters")
    page.wait_for_selector(".letter")
    page.wait_for_timeout(1400)
    club.letter(number)["put"] = {"en": MOTHER["en"]}
    club.tell_letters()
    page.wait_for_timeout(1500)
    assert page.evaluate("said") == ["Rajesh’s own words:"]


def test_the_two_seconds_begin_anew_when_she_opens_them_again(club, phone):  # noqa: F811
    at_the_page(club, "en")
    club.has(0, MOTHER["kn"], "kn", comes=True)
    page = opened(phone)
    page.wait_for_selector(".whose-words")
    tap(page, "letters_shut")
    tap(page, "letters")
    page.wait_for_selector(".letter")
    assert page.locator(".whose-words").count() == 0


def test_what_will_not_come_is_not_promised(club, phone):  # noqa: F811
    at_the_page(club, "en")
    number = club.has(0, MOTHER["kn"], "kn", comes=True)
    page = opened(phone)
    page.wait_for_selector(".whose-words")
    club.letter(number)["comes"] = False
    club.tell_letters()
    page.wait_for_selector("text=Rajesh’s own words.")
    assert shown(page)[0] == {"from": "Rajesh", "reads": MOTHER["kn"], "own": None, "says": ["Rajesh’s own words."], "presses": []}


def test_an_english_letter_that_never_came_in_kannada_says_whose_words_they_are(club, phone):  # noqa: F811
    at_the_page(club, "kn")
    club.has(0, MOTHER["en"], "en")
    club.has(2, "Nanna ammanu heegeye iddaru", "kn")
    page = opened(phone, locale="kn-IN")
    first, second = shown(page)
    assert first["reads"] == MOTHER["en"] and len(first["says"]) == 1 and page.locator(".reads").first.is_visible()
    assert second["reads"].startswith("Nanna") and second["says"] == [], "Kannada typed in Latin letters is Kannada"


# ---- the page stays where it is


def top_of(page, k):
    return page.locator(".letter").nth(k).evaluate("one => one.getBoundingClientRect().top")


def test_what_comes_over_the_letter_she_reads_does_not_move_it(club, phone):  # noqa: F811
    at_the_page(club, "en")
    first = club.has(0, MOTHER["kn"], "kn", comes=True)
    for k in (2, 3, 4, 5):
        theirs(club, k, LONG, "en")
    page = opened(phone, size=LOW)
    page.wait_for_selector(".whose-words >> nth=0")
    page.evaluate("() => { const list = document.querySelector('.letters'); list.scrollTop += document.querySelectorAll('.letter')[2].getBoundingClientRect().top - 200; }")
    before = top_of(page, 2)
    club.letter(first)["put"] = {"en": LONG["en"]}
    club.tell_letters()
    page.wait_for_function("document.querySelectorAll('.letter')[0].querySelector('.as-written')")
    page.wait_for_timeout(100)
    assert abs(top_of(page, 2) - before) < 1.5
    club.goes(first)
    page.wait_for_function("document.querySelectorAll('.letter').length === 4")
    page.wait_for_timeout(100)
    assert abs(top_of(page, 1) - before) < 1.5


def test_with_twelve_write_to_them_is_always_in_view(club, phone):  # noqa: F811
    twelve_letters(club, "en")
    page = opened(phone, size=LOW)
    for _ in range(2):
        press = page.locator("button[data-press=write]").bounding_box()
        assert press["y"] > 0 and press["y"] + press["height"] <= LOW[1]
        page.evaluate("() => document.querySelector('.letters').scrollTo(0, 1e6)")
    last = page.locator(".letter").last.bounding_box()
    assert last["y"] + last["height"] <= page.locator(".wall").bounding_box()["y"], "the last one can be read to its end"
    tap(page, "write")
    page.wait_for_selector(".a-letter, .writing-one")


def test_her_letter_that_was_just_sent_is_in_view_when_she_comes_back(club, phone):  # noqa: F811
    twelve_letters(club, "en")
    page = opened(phone, size=LOW)
    tap(page, "write")
    page.locator("#letter").wait_for()
    page.fill("#letter", "One more of mine.")
    live(page)
    page.locator(".main").click()
    page.wait_for_selector(".letters >> text=One more of mine.")
    mine = page.locator(".letter").last.bounding_box()
    assert mine["y"] + mine["height"] <= page.locator(".wall").bounding_box()["y"] + 1


# ---- taken back


def test_one_that_is_taken_back_goes_from_the_open_page_at_once(club, phone):  # noqa: F811
    at_the_page(club, "en")
    first = theirs(club, 0, MOTHER, "en")
    theirs(club, 2, SHY, "en")
    page = opened(phone)
    club.goes(first)
    until(page, "document.querySelectorAll('.letter').length === 1")
    assert MOTHER["en"] not in words(page) and MOTHER["kn"] not in words(page)


def test_when_the_last_one_is_taken_back_the_page_says_that_nobody_has_written(club, phone):  # noqa: F811
    at_the_page(club, "en")
    first = theirs(club, 0, MOTHER, "en")
    page = opened(phone)
    club.goes(first)
    page.wait_for_selector("text=Nobody has written yet.")
    assert page.locator(".letter").count() == 0 and page.locator("button[data-press=write]").is_visible()


def test_she_takes_hers_back_after_one_question(club, phone):  # noqa: F811
    at_the_page(club, "en")
    theirs(club, 0, MOTHER, "en")
    hers = club.has(1, TREE["en"], "en", you=True)
    page = opened(phone)
    tap(page, "take_back")
    page.wait_for_selector("text=Nobody can read it then.")
    assert page.locator(".asked-about .reads").inner_text() == TREE["en"] and page.locator("button[data-press=write]").count() == 0 and club.said("take_back") == []
    tap(page, "keep_it")
    page.wait_for_selector("button[data-press=write]")
    assert club.said("take_back") == [] and len(shown(page)) == 2
    tap(page, "take_back")
    tap(page, "take_back_sure")
    until(page, "document.querySelectorAll('.letter').length === 1")
    assert [message["letter"] for message in club.said("take_back")] == [hers]
    page.wait_for_selector("button[data-press=write]")


def test_the_letter_she_is_asked_about_is_in_view(club, phone):  # noqa: F811
    at_the_page(club, "en")
    theirs(club, 0, LONG, "en")
    club.has(1, TREE["en"], "en", you=True)
    page = opened(phone, size=LOW)
    page.evaluate("() => { const list = document.querySelector('.letters'); list.scrollTop += document.querySelector('[data-press=take_back]').getBoundingClientRect().bottom - 560; }")
    tap(page, "take_back")
    page.wait_for_selector(".is-asking")
    words_end = page.locator(".asked-about .reads").evaluate("one => one.getBoundingClientRect().bottom")
    assert words_end <= page.locator(".wall").bounding_box()["y"]


def test_one_that_could_not_be_taken_back_stays_and_it_says_so(club, phone):  # noqa: F811
    at_the_page(club, "en")
    club.has(1, TREE["en"], "en", you=True)
    club.refused.add("take_back")
    page = opened(phone)
    tap(page, "take_back")
    tap(page, "take_back_sure")
    page.wait_for_selector(".notice:not(:empty)")
    assert len(shown(page)) == 1


# ---- a line that dies


def test_a_line_that_comes_back_asks_again_and_shows_only_what_it_is_told_then(club, phone):  # noqa: F811
    at_the_page(club, "en")
    first = theirs(club, 0, MOTHER, "en")
    theirs(club, 2, SHY, "en")
    page = opened(phone)
    club.letters.remove(club.letter(first))
    club.drop()
    until(page, "document.querySelectorAll('.letter').length === 1")
    assert len(club.said("letters")) == 2 and MOTHER["en"] not in words(page)


def test_when_they_are_refused_after_the_line_came_back_nothing_of_them_stays(club, phone):  # noqa: F811
    at_the_page(club, "en")
    theirs(club, 0, MOTHER, "en")
    page = opened(phone)
    club.refused.add("letters")
    club.drop()
    page.wait_for_selector("main.writes")
    assert MOTHER["en"] not in words(page)
