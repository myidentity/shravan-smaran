""" "Change it": which cards stand on the picture, one to three of the night's, and her name. Both stay on her phone, and what is sent is what she has made of it."""

import pytest

from tests.page_alone_browser import KEPT, SECRET, alone, browser, opens, tap  # noqa: F401
from tests.page_cards_server import NIGHT
from tests.page_kept_browser import PAINTS, TAKES, a_card, finished, handed, holds, on_it, presses, says, the_picture, to_the_picture

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
TITLES = ["Shame is for doing wrong", "Too weak to walk", "Shyam goes after all"]
MORE = [{"en": "She waits at the door", "kn": "ಅವಳು ಬಾಗಿಲಲ್ಲಿ ಕಾಯುತ್ತಾಳೆ"}, {"en": "The thread round the tree", "kn": "ಮರದ ಸುತ್ತ ದಾರ"}]
QUOTE = {"en": "All the women had gone to the tree.", "kn": "ಎಲ್ಲ ಹೆಂಗಸರೂ ಮರದ ಬಳಿ ಹೋಗಿದ್ದರು."}
FIVE = [*NIGHT, *(a_card(k, title, QUOTE) for k, title in enumerate(MORE, 4))]  # a made-up night: the book's own gives three


ONCE = f"localStorage.getItem({KEPT!r}) || localStorage.setItem({KEPT!r}, JSON.stringify({{ secret: {SECRET!r} }}));"  # a page that is loaded again finds what the phone holds


def change(page):
    tap(page, "change_kept")
    page.wait_for_selector(".to-choose")
    page.wait_for_timeout(850)


def choose(page, *numbers):
    for number in numbers:
        page.locator(f'[data-press=choose_card][data-value="{number}"]').click()


def chosen(page):
    return page.locator("[data-press=choose_card]").evaluate_all("all => all.filter((one) => one.getAttribute('aria-pressed') === 'true').map((one) => Number(one.dataset.value))")


def done(page):
    page.locator(".main[data-press=change_done]").click()
    page.wait_for_selector(".picture img")
    page.wait_for_timeout(100)


def titles(page, of):
    """Which of these headlines stand on the picture, in their order."""
    all_of_it = " ".join(on_it(page))
    return [one for one in of if one in all_of_it]


@CODES
def test_the_nights_cards_and_her_name_stand_there_to_be_changed(alone, opens, code):  # noqa: F811
    page = the_picture(alone, opens, code, script=TAKES)
    change(page)
    rows = page.locator("[data-press=choose_card]").all_inner_texts()
    assert [" ".join(row.split()) for row in rows] == [f"{card['title'][code]} {card['quote'][code]}" for card in NIGHT]
    assert chosen(page) == [1, 2, 3] and page.locator("input").input_value() == "Asha"
    assert page.locator(".main").inner_text() == {"en": "Done", "kn": "ಆಯಿತು"}[code] and presses(page)[0] == "change_done", "and the arrow does the same"


@CODES
def test_she_takes_one_away_and_writes_another_name_and_that_is_what_is_sent(alone, opens, code):  # noqa: F811
    page = the_picture(alone, opens, code, script=TAKES)
    all_of_them = [card["title"][code] for card in NIGHT]
    assert titles(page, all_of_them) == all_of_them and on_it(page)[-1] == "Asha"
    change(page)
    choose(page, 2)
    assert chosen(page) == [1, 3]
    page.locator("input").fill("  Meera ")
    done(page)
    assert titles(page, all_of_them) == [all_of_them[0], all_of_them[2]] and on_it(page)[-1] == "Meera"
    assert all_of_them[1] not in page.locator(".picture img").get_attribute("alt") and all_of_them[0] in page.locator(".picture img").get_attribute("alt")
    tap(page, "send_kept")
    page.wait_for_function("window.handed.length > 0")
    assert handed(page)["same"]
    assert (holds(page)["chosen"], holds(page)["signed"]) == ({"1": [1, 3]}, "Meera"), "a list for each night"
    assert not [message for message in alone.heard if "Meera" in str(message) or "chosen" in str(message)], "it is told to nobody"


def test_the_arrow_does_what_done_does(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES)
    change(page)
    choose(page, 1)
    page.locator("[data-press=change_done].round").click()
    page.wait_for_selector(".picture img")
    assert titles(page, TITLES) == TITLES[1:]


def test_of_five_the_first_three_stand_there_and_a_fourth_has_no_room(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES, night=FIVE)
    every = [card["title"]["en"] for card in FIVE]
    assert titles(page, every) == every[:3]
    change(page)
    assert chosen(page) == [1, 2, 3] and says(page) == ""
    choose(page, 5)
    assert says(page) == "Three fit on it. Take one away first." and chosen(page) == [1, 2, 3]
    choose(page, 1)
    assert says(page) == "" and chosen(page) == [2, 3]
    choose(page, 5)
    done(page)
    assert titles(page, every) == [every[1], every[2], every[4]]


def test_the_last_one_stays(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES)
    change(page)
    choose(page, 1, 2)
    assert says(page) == ""
    choose(page, 3)
    assert says(page) == "One stays on it." and chosen(page) == [3]
    choose(page, 1)
    assert chosen(page) == [1, 3], "they stand in the night's order"
    done(page)
    assert titles(page, TITLES) == [TITLES[0], TITLES[2]]


def test_an_emptied_name_stays_empty_and_one_never_touched_is_that_of_her_row(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES + ONCE, phone={"known": False})
    change(page)
    page.locator("input").fill("")
    done(page)
    assert "Asha" not in on_it(page) and holds(page)["signed"] == ""
    change(page)
    assert page.locator("input").input_value() == ""
    tap(page, "change_done")
    page.wait_for_selector(".picture img")
    tap(page, "leave_kept")
    to_the_picture(page)
    assert "Asha" not in on_it(page), "nor when it is opened again"
    page.reload()
    page.wait_for_selector("[data-press=share_kept]")
    to_the_picture(page)
    assert "Asha" not in on_it(page), "nor on another day"


def test_who_has_no_name_yet_can_write_one_and_none_is_no_empty_place(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES, name=None)
    assert on_it(page)[-2:] == ["Shravan", "Smaran"]
    change(page)
    assert page.locator("input").input_value() == ""
    page.locator("input").fill("Asha")
    done(page)
    assert on_it(page)[-1] == "Asha"


@pytest.mark.parametrize("letter", ["m", "ಆ", "🌳"])
def test_a_name_has_forty_letters_and_no_more(alone, opens, letter):  # noqa: F811
    """Counted as letters: a tree in one sign is one."""
    page = the_picture(alone, opens, script=TAKES)
    change(page)
    page.locator("input").fill(letter * 40)
    assert page.evaluate("[...document.querySelector('input').value].length") == 40
    page.locator("input").press_sequentially(letter) if len(letter.encode()) < 4 else page.locator("input").fill(letter * 41)
    assert page.locator("input").input_value() == letter * 40
    assert holds(page)["signed"] == letter * 40


def test_the_return_key_is_done(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES)
    change(page)
    page.locator("input").fill("Meera")
    page.keyboard.press("Enter")
    page.wait_for_selector(".picture img")
    assert on_it(page)[-1] == "Meera"


def test_with_the_keyboard_open_only_her_name_and_done_stand_there_and_done_works_at_once(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES)
    change(page)
    page.locator("input").click()
    keyboard(page, 300)
    page.wait_for_selector(".changing.typed")
    assert page.locator(".to-choose").count() == 0 and page.evaluate("document.activeElement.tagName") == "INPUT"
    page.keyboard.press("End")
    page.keyboard.type("m")
    assert page.locator("input").input_value() == "Asham"
    low = page.locator(".main").bounding_box()
    assert low["y"] + low["height"] <= 844 - 300, "over the keyboard"
    page.wait_for_timeout(850)
    page.locator(".main").click()
    keyboard(page, 0)
    page.wait_for_selector(".picture img")
    assert on_it(page)[-1] == "Asham"


def test_when_the_keyboard_is_put_away_the_cards_stand_there_again(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES)
    change(page)
    page.locator("input").click()
    keyboard(page, 300)
    page.wait_for_selector(".changing.typed")
    keyboard(page, 0)
    page.wait_for_selector(".to-choose")
    assert chosen(page) == [1, 2, 3]


def keyboard(page, high):
    page.evaluate(
        "(high) => { const left = innerHeight - high; Object.defineProperty(visualViewport, 'height', { get: () => left, configurable: true });"
        " visualViewport.dispatchEvent(new Event('resize')); }",
        high,
    )


def keeps(**more):
    import json

    return f"localStorage.setItem({KEPT!r}, {json.dumps(json.dumps({'secret': SECRET, **more}))});"


@pytest.mark.parametrize(("kept", "there"), [
    ([2, 9], [2]), ([9, 12], [1, 2, 3]), ([], [1, 2, 3]), ([3, 1], [1, 3]), ("nonsense", [1, 2, 3]), ([1, 2, 3, 4], [1, 2, 3]),
])  # fmt: skip
def test_a_number_that_the_night_does_not_have_is_passed_over(alone, opens, kept, there):  # noqa: F811
    finished(alone)
    page = opens(script=PAINTS + TAKES + keeps(chosen=kept), known=False, wait="[data-press=share_kept]")
    to_the_picture(page)
    assert titles(page, TITLES) == [TITLES[k - 1] for k in there]
    change(page)
    assert chosen(page) == there


def test_a_name_and_a_choice_do_not_stay_for_the_next_reader_of_the_phone(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES + ONCE, phone={"known": False})
    change(page)
    choose(page, 1)
    page.locator("input").fill("Meera")
    done(page)
    alone.you = None
    alone.drop()
    page.wait_for_selector("[data-press=begin]", timeout=8000)
    assert holds(page) == {}
    finished(alone, name="Ravi")
    page.evaluate("([place, secret]) => localStorage.setItem(place, JSON.stringify({ secret }))", [KEPT, SECRET])
    page.goto(alone.address)
    page.wait_for_selector("[data-press=share_kept]")
    to_the_picture(page)
    assert on_it(page)[-1] == "Ravi" and titles(page, TITLES) == TITLES


def test_no_page_loads_itself_anew_while_the_picture_or_change_it_is_open(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES)
    loaded = []
    page.on("domcontentloaded", lambda _: loaded.append(page.url))
    alone.say({"t": "made", "word": "new"})
    page.wait_for_timeout(1800)
    change(page)
    page.locator("input").fill("")
    page.wait_for_timeout(1800)
    assert loaded == []
    done(page)
    tap(page, "leave_kept")
    page.wait_for_timeout(2400)
    assert len(loaded) == 1, "and once she has gone back it does"
