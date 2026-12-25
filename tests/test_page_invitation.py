"""The invitation that somebody sends themselves: what stands in it, the phone's own sheet, and what is left where there is none or it refuses."""

import json

import pytest

from tests.page_together_browser import browser, club, phone  # noqa: F401

pytestmark = pytest.mark.browser
SECRET = "only-hers"
SAID = {
    "en": "Asha would like to read a book with you, in “Sunday readers”.",
    "kn": "Asha ನಿಮ್ಮ ಜೊತೆ ಒಂದು ಪುಸ್ತಕ ಓದಬೇಕು ಅಂತಿದ್ದಾರೆ, “Sunday readers” ಬಳಗದಲ್ಲಿ.",
}
# The phone's own sheet: what it is given, and whether that was in a tap. `answer`: what it does then
SHEET = """(answer) => {
  window.shared = [];
  const does = {
    sends: () => Promise.resolve(),
    closed: () => Promise.reject(new DOMException("closed", "AbortError")),
    refuses: () => Promise.reject(new DOMException("too late", "NotAllowedError")),
    throws: () => { throw new TypeError("not this"); },
    none: null,
  }[answer];
  Object.defineProperty(navigator, "share", { configurable: true, value: does && ((what) => (shared.push(what), does())) });
}"""
WITH = """async ({what, code}) => {
  const { speaker, loadWords } = await import("/page/js/words.js");
  await loadWords(code);
  const say = () => { throw new Error("only the words of its own"); };
  say.starting = (key, values) => speaker(code)(`starting.${key}`, values);
  const it = await import("/page/js/starting/invitation.js");
  return it[what]({ say, name: "Asha", club: "Sunday readers", link: "k7mq/2x9d", friends: ["Meera"], secret: "only-hers" });
}"""


def sheet(page, answer):
    page.evaluate(SHEET, answer)


@pytest.mark.parametrize("code", ["en", "kn"])
def test_it_says_who_invites_and_to_which_club_and_gives_the_clubs_address(club, phone, code):
    page = phone(secret="his-own")
    page.evaluate(f"localStorage.setItem('club:/', '{json.dumps({'secret': SECRET})}'); history.replaceState(null, '', location.pathname + '?from=there#{SECRET}')")
    sheet(page, "sends")
    assert page.evaluate(WITH, {"what": "invite", "code": code}) == "sent"
    assert page.evaluate("shared") == [{"text": SAID[code], "url": f"{club.address}/c/k7mq%2F2x9d"}]
    given = json.dumps(page.evaluate("shared"))
    assert SECRET not in given and "Meera" not in given and "from=there" not in given and club.address in given


@pytest.mark.parametrize(("answer", "left"), [("closed", "closed"), ("refuses", "none"), ("throws", "none"), ("none", "none")])
def test_where_there_is_no_sheet_or_it_does_not_send_that_is_told_and_nothing_breaks(club, phone, answer, left):
    page = phone()
    sheet(page, answer)
    assert page.evaluate(WITH, {"what": "invite", "code": "en"}) == left


def test_the_sheet_is_asked_for_in_the_tap_itself(club, phone):
    """An iPhone refuses one that is asked for later."""
    page = phone()
    sheet(page, "sends")
    page.evaluate(
        """async () => {
          const { invite } = await import("/page/js/starting/invitation.js");
          const say = Object.assign(() => "", { starting: () => "" });
          document.body.addEventListener("click", () => { invite({ say, name: "", club: "", link: "" }); window.atOnce = shared.length; });
        }"""
    )
    page.mouse.click(200, 300)
    assert page.evaluate("window.atOnce") == 1


def test_the_whole_letter_is_copied_and_a_phone_that_refuses_says_so(club, phone):
    page = phone()
    page.evaluate("Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: async (text) => void (window.copied = text) } })")
    assert page.evaluate(WITH, {"what": "copy", "code": "en"}) is True
    assert page.evaluate("copied") == f"{SAID['en']}\n{club.address}/c/k7mq%2F2x9d"
    for refuses in ("{ writeText: async () => { throw new DOMException('no', 'NotAllowedError'); } }", "undefined"):
        page.evaluate(f"Object.defineProperty(navigator, 'clipboard', {{ configurable: true, value: {refuses} }})")
        assert page.evaluate(WITH, {"what": "copy", "code": "en"}) is False
