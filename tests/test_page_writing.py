"""Writing a letter to the others of a club: the field is hers while she types, it ends where the server's count ends, the same press sends one letter, and what was not sent stays."""

import pytest

from tests.page_hindi import LANGUAGES, speaks_the_language_of_each_test
from tests.page_writing_browser import FIELD, YOU, browser, club, keyboard, live, phone, press, reader, settle, to_the_field, until, wait_for, words, writes, wrote  # noqa: F401

pytestmark = pytest.mark.browser
in_its_language = speaks_the_language_of_each_test("club")
HERS = "My grandmother walked round the tree too."
HEART, FLAG, FAMILY = "\u2764\ufe0f", "\U0001f1ee\U0001f1f3", "\U0001f468\u200d\U0001f469\u200d\U0001f467"
NOT_SENT, ALL_TODAY = "It was not sent. Your words are still here.", "That is all for today."


def paste(page, text):
    page.evaluate("(text) => document.execCommand('insertText', false, text)", text)


def caret(page, at):
    page.evaluate("(at) => { const field = document.getElementById('letter'); field.focus(); field.setSelectionRange(at, at); }", at)


def where(page):
    return page.evaluate("[document.activeElement.id, document.activeElement.selectionStart]")


def is_off(page):
    return page.locator("[data-press=letter_send]").get_attribute("aria-disabled") == "true"


def in_view(page, high):
    """What is not wholly to be seen above the keyboard, or is covered by something else."""
    return page.evaluate(
        """(high) => ["#letter", ".read-by", "[data-press=letter_send]"].filter((what) => {
          const { top, bottom, height, left, width } = document.querySelector(what).getBoundingClientRect();
          return height < 20 || top < 0 || bottom > high || !document.elementFromPoint(left + width / 2, top + height / 2)?.closest(what);
        })""",
        high,
    )


# Who will read it


@pytest.mark.parametrize(
    ("readers", "sentence"),
    [
        ([reader("Meera"), reader("Nikhil")], "Meera and Nikhil will read it in Kannada."),
        ([reader("Meera", "en"), reader("Nikhil", "en")], "Meera and Nikhil will read it."),
        ([reader("Meera"), reader("Nikhil", "en")], "Meera will read it in Kannada, Nikhil in English."),
        ([reader("Meera")], "Meera will read it in Kannada."),
        ([reader("Meera"), reader("Nikhil"), reader("Anu")], "Meera, Nikhil and Anu will read it in Kannada."),
        ([reader("Meera"), reader("Nikhil", "en"), reader("Anu")], "Meera, Nikhil and Anu will read it, each in their own language."),
        ([reader(name, language) for name, language in zip("ABCDEFG", ["kn", "en"] * 4, strict=False)], "A, B and five others will read it, each in their own language."),
        ([reader(name, "en") for name in "ABCDEFGHIJK"], "A, B and nine others will read it."),
        ([], "Whoever comes along will read it."),
    ],
)
def test_it_is_said_who_will_read_it_and_in_which_language(club, writes, readers, sentence):
    club.readers = readers
    page = writes()
    assert page.locator(".read-by").inner_text() == sentence and YOU not in words(page)


def somebody(name, far, **more):
    return {"id": len(name) + 40, "name": name, "colour": 1, "inviter": False, "in": True, "here": False, "far": far, "line": 281, "language": "kn", **more}


@pytest.mark.parametrize(
    ("people", "stands"),
    [
        ([somebody("Meera", "finished"), somebody("Nikhil", "behind")], True),
        ([somebody("Meera", "finished"), somebody("Nikhil", "not_begun", **{"in": False})], True),  # a name that was given, and nobody has come under it yet
        ([], True),  # whoever comes along has the night before them
        ([somebody("Meera", "finished"), somebody("Nikhil", "finished")], False),
    ],
    ids=["one reads still", "one has not come", "nobody yet", "all have finished"],
)
def test_that_it_is_closed_for_them_until_they_finish_is_said_while_somebody_has_not(club, writes, people, stands):
    club.page = {**club.page, "people": people}
    page = writes()
    assert ("They read it when they finish." in words(page)) == stands
    if stands and people:
        page.keyboard.type("So")
        club.page = {**club.page, "people": [{**one, "far": "finished"} for one in people]}
        club.tell_state()
        page.wait_for_selector(".read-when", state="detached")
        assert page.input_value(FIELD) == "So", "the last of them has finished meanwhile"


def test_whoever_comes_along_meanwhile_stands_in_the_sentence_at_once(club, writes):
    page = writes()
    page.keyboard.type("So")
    club.readers = [*club.readers, reader("Anu", "en")]
    club.say(club.told())
    page.wait_for_selector("text=Meera, Nikhil and Anu will read it, each in their own language.")
    assert page.input_value(FIELD) == "So"


def test_a_name_with_signs_in_it_stands_there_as_it_was_typed(club, writes):
    club.readers = [reader("<b>Ann & Co</b>", "en")]
    assert writes().locator(".read-by").inner_text() == "<b>Ann & Co</b> will read it."


# The field is hers


def test_the_field_has_the_keyboard_from_the_press_on_and_its_name_is_read_out(club, writes):
    page = writes()
    assert where(page) == ["letter", 0] and page.get_attribute(FIELD, "aria-label") == "Your words" and page.get_attribute(FIELD, "placeholder") is None
    assert is_off(page)
    page.keyboard.type("S")
    until(page, "!document.querySelector('[data-press=letter_send]').hasAttribute('aria-disabled')")


def test_a_letter_of_somebody_else_that_comes_while_she_types_disturbs_nothing(club, writes):
    page = writes()
    page.evaluate("window.itsField = document.getElementById('letter')")
    page.keyboard.type("My mother too")
    caret(page, 3)
    club.somebody_writes()
    club.tell_state()
    page.wait_for_timeout(100)
    assert page.input_value(FIELD) == "My mother too" and where(page) == ["letter", 3]
    page.keyboard.type("own ")
    assert page.input_value(FIELD) == "My own mother too" and page.evaluate("itsField === document.activeElement")


def test_a_line_that_is_lost_and_comes_back_leaves_the_field_alone(club, writes):
    page = writes()
    page.keyboard.type(HERS)
    caret(page, 2)
    club.drop()
    wait_for(page, lambda: len(club.said("letters")) == 2, 8)
    page.wait_for_timeout(100)
    assert page.input_value(FIELD) == HERS and where(page) == ["letter", 2]


def test_back_keeps_her_words_line_breaks_too_and_a_reload_loses_them(club, writes):
    page = writes()
    paste(page, f"\n\n{HERS}\n")
    press(page, "write_back")
    page.wait_for_selector(FIELD, state="detached")
    to_the_field(page)
    assert page.input_value(FIELD) == f"\n\n{HERS}\n"
    page.reload()
    to_the_field(page)
    assert page.input_value(FIELD) == "" and club.kept == {}


def test_back_leads_to_where_she_came_from(club, phone):  # noqa: F811
    page = phone(wait="main")
    to_the_field(page)
    live(page)
    press(page, "write_back")
    page.wait_for_selector(".our-club")
    wait_for(page, lambda: club.said("letters_shut"))
    club.letters = [wrote("Meera", HERS, 9000)]
    club.page = {**club.page, "nights": [{"night": 1, "open": True, "new": True, "you": False, "wrote": [{"name": "Meera", "colour": 1}]}]}
    club.tell_state()
    page.wait_for_selector("[data-press=letters]")
    to_the_field(page, "letters")
    to_the_field(page)
    live(page)
    press(page, "write_back")
    page.wait_for_selector("[data-key=letters]")
    assert len(club.said("letters_shut")) == 1


def test_where_the_letters_do_not_open_she_is_back_on_the_clubs_page_and_it_is_said(club, phone):  # noqa: F811
    club.whys["letters"] = "not_finished"
    page = phone(wait="main")
    to_the_field(page, there=False)
    page.wait_for_selector(".our-club")
    page.wait_for_selector("text=That did not work. Press again.")


# At most 500, as the server counts


@pytest.mark.parametrize("sign", ["a", "ಕಿ", "\n", HEART, FLAG, FAMILY, "\U0001f600"], ids=["latin", "kannada", "break", "heart", "flag", "family", "face"])
def test_the_field_ends_at_500_code_points_for_a_paste_too_and_cuts_no_sign_in_two(club, writes, sign):
    page = writes()
    whole = 500 // len(sign)
    paste(page, sign * 600)
    assert page.input_value(FIELD) == sign * whole
    paste(page, sign)
    assert page.input_value(FIELD) == sign * whole
    page.wait_for_selector("text=No more words fit." if len(sign) * whole == 500 else "text=A few more words fit.")
    if sign != "\n":
        press(page, "letter_send")
        wait_for(page, lambda: club.kept)
        assert list(club.kept.values()) == [sign * whole]


def test_an_emoji_that_has_room_for_a_part_of_it_only_is_left_out_whole(club, writes):
    page = writes()
    paste(page, "abc" + FAMILY * 200)
    assert page.input_value(FIELD) == "abc" + FAMILY * 99


def test_what_is_typed_in_the_middle_of_a_full_field_takes_nothing_from_its_end(club, writes):
    page = writes()
    paste(page, "b" * 499 + "e")
    caret(page, 2)
    page.keyboard.type("x")
    assert page.input_value(FIELD) == "b" * 499 + "e" and where(page) == ["letter", 2]
    page.keyboard.press("Backspace")
    paste(page, "xyz")
    assert page.input_value(FIELD) == "bx" + "b" * 497 + "e" and where(page) == ["letter", 2]


def test_a_sign_that_finds_no_room_does_not_take_the_letter_before_it_along(club, writes):
    page = writes()
    paste(page, "ಅ" * 499 + "ಕ")
    paste(page, "ಿ")
    assert page.input_value(FIELD) == "ಅ" * 499 + "ಕ"


def test_how_much_still_fits_is_seen_only_from_430_on_and_never_as_a_number(club, writes):
    page = writes()
    paste(page, "a" * 429)
    page.wait_for_timeout(50)
    assert page.locator(".still-fits").count() == 0
    page.keyboard.type("a")
    page.wait_for_selector("text=A few more words fit.")
    before = page.evaluate("getComputedStyle(document.querySelector('.still-fits i'), '::before').width")
    paste(page, "a" * 69)
    assert "A few more words fit." in words(page)
    assert page.evaluate("getComputedStyle(document.querySelector('.still-fits i'), '::before').width") != before
    page.keyboard.type("a")
    page.wait_for_selector("text=No more words fit.")
    assert not any(sign.isdigit() for sign in words(page).replace(page.input_value(FIELD), ""))
    page.keyboard.press("Backspace")
    page.wait_for_selector("text=A few more words fit.")


# "Send"


def test_sent_she_stands_among_the_letters_and_the_next_field_is_empty(club, writes):
    page = writes()
    page.keyboard.type(HERS)
    press(page, "letter_send")
    page.wait_for_selector("[data-key=letters]")
    page.wait_for_selector(f"text={HERS}")
    assert [(one["night"], one["words"]) for one in club.said("send_letter")] == [(1, HERS)]
    to_the_field(page)
    assert page.input_value(FIELD) == ""
    page.keyboard.type("Again")
    live(page)
    press(page, "letter_send")
    wait_for(page, lambda: len(club.kept) == 2)


def test_two_taps_send_one_letter(club, writes):
    page = writes()
    page.keyboard.type(HERS)
    page.evaluate("for (let k = 0; k < 2; k++) document.querySelector('[data-press=letter_send]').click()")
    page.wait_for_selector("[data-key=letters]")
    page.wait_for_timeout(100)
    assert len(club.said("send_letter")) == 1


def test_after_a_lost_answer_her_words_stay_and_the_next_press_is_the_same_letter(club, writes):
    club.loses = 1
    page = writes()
    page.keyboard.type(HERS)
    press(page, "letter_send")
    page.wait_for_selector(f"text={NOT_SENT}")
    assert page.input_value(FIELD) == HERS and not is_off(page) and page.get_attribute(FIELD, "readonly") is None
    press(page, "letter_send")
    page.wait_for_selector("[data-key=letters]")
    assert len(club.said("send_letter")) == 2 and len({one["typed"] for one in club.said("send_letter")}) == 1 and list(club.kept.values()) == [HERS]


def test_other_words_after_a_lost_answer_are_another_letter(club, writes):
    club.loses = 1
    page = writes()
    page.keyboard.type(HERS)
    press(page, "letter_send")
    page.wait_for_selector(f"text={NOT_SENT}")
    caret(page, len(HERS))
    page.keyboard.type(" I never asked.")
    assert NOT_SENT not in words(page)
    press(page, "letter_send")
    wait_for(page, lambda: len(club.kept) == 2)
    assert list(club.kept.values())[1] == f"{HERS} I never asked."


def test_while_it_is_being_sent_the_field_takes_nothing(club, writes):
    club.silent.add("send_letter")
    page = writes()
    page.keyboard.type(HERS)
    press(page, "letter_send")
    until(page, "document.getElementById('letter').readOnly")
    caret(page, 3)
    page.keyboard.type("more")
    page.wait_for_selector(f"text={NOT_SENT}")
    assert page.input_value(FIELD) == HERS and not page.evaluate("document.getElementById('letter').readOnly")


def test_who_went_back_before_the_answer_stays_where_she_is(club, writes):
    club.may_answer.clear()
    page = writes()
    page.keyboard.type(HERS)
    press(page, "letter_send")
    wait_for(page, lambda: club.kept)
    press(page, "write_back")
    page.wait_for_selector(".our-club")
    club.may_answer.set()
    page.wait_for_timeout(200)
    assert page.locator(".our-club").count() == 1
    to_the_field(page)
    assert page.input_value(FIELD) == ""
    live(page)
    press(page, "write_back")
    page.wait_for_selector(".our-club")  # where she came from, and not the letters, although hers is there now


def test_who_went_back_and_got_no_answer_finds_her_words_again(club, writes):
    club.loses = 1
    page = writes()
    page.keyboard.type(HERS)
    press(page, "letter_send")
    press(page, "write_back")
    page.wait_for_selector(".our-club")
    page.wait_for_timeout(3300)
    assert page.locator(".our-club").count() == 1
    to_the_field(page)
    assert page.input_value(FIELD) == HERS


@pytest.mark.parametrize("why", ["long", "not_finished", None])
def test_a_refused_letter_stays_in_the_field(club, writes, why):
    if why:
        club.whys["send_letter"] = why
    else:
        club.refused.add("send_letter")
    page = writes()
    page.keyboard.type(HERS)
    press(page, "letter_send")
    page.wait_for_selector(f"text={NOT_SENT}")
    assert page.input_value(FIELD) == HERS


def test_with_nothing_to_see_in_it_nothing_happens(club, writes):
    club.whys["send_letter"] = "nothing"
    page = writes()
    page.keyboard.type("  ")
    assert is_off(page)
    paste(page, "\u200d")
    press(page, "letter_send")
    wait_for(page, lambda: club.said("send_letter"))
    page.wait_for_timeout(100)
    assert page.locator(".notice:not(:empty)").count() == 0 and page.locator(FIELD).count() == 1


def test_the_last_of_the_day_is_said_and_stays_said_while_she_types(club, writes):
    club.whys["send_letter"] = "day"
    page = writes()
    page.keyboard.type(HERS)
    press(page, "letter_send")
    page.wait_for_selector(f"text={ALL_TODAY}")
    assert page.input_value(FIELD) == HERS and is_off(page) and NOT_SENT not in words(page)
    caret(page, len(HERS))
    page.keyboard.type(" More")
    page.wait_for_timeout(50)
    assert ALL_TODAY in words(page) and is_off(page) and page.input_value(FIELD) == f"{HERS} More"
    club.whys.clear()
    club.say(club.told())  # the next day has begun
    page.wait_for_function("!document.querySelector('.notice')?.innerText")
    assert not is_off(page)


def test_who_has_used_up_the_day_is_told_so_before_she_types_and_asked_anew_when_she_comes_again(club, writes):
    club.left = 0
    page = writes()
    assert ALL_TODAY in words(page) and is_off(page)
    press(page, "write_back")
    page.wait_for_selector(".our-club")
    club.left = 20
    to_the_field(page)
    page.wait_for_function("!document.querySelector('.notice')?.innerText")


# The keyboard


@pytest.mark.parametrize("code", LANGUAGES)
@pytest.mark.parametrize("state", ["empty", "full", "lost"])
def test_with_the_keyboard_open_on_a_low_phone_field_sentence_and_send_are_in_view(club, writes, code, state):
    club.be(code, name=YOU, line=281)
    club.readers = [reader("Venkatalakshmi"), reader("Subramaniam", "en")]
    page = writes(size=(390, 664), locale=f"{code}-IN")
    if state == "full":
        paste(page, "ಕ" * 500)
    if state == "lost":
        club.whys["send_letter"] = "long"
        page.keyboard.type(HERS)
        press(page, "letter_send")
        page.wait_for_selector(".notice:not(:empty)")
        caret(page, len(HERS))
    settle(page)
    keyboard(page)
    assert page.locator(".letter .person").is_hidden(), "she steps aside for her words"
    assert in_view(page, 394) == [] and where(page)[0] == "letter"
    assert page.locator(FIELD).bounding_box()["height"] >= 60, "two rows of what she writes"
    if state == "full":
        assert page.evaluate("(({ scrollTop, scrollHeight, clientHeight }) => scrollHeight - clientHeight - scrollTop)(document.getElementById('letter'))") < 2, "the end, where she writes"
