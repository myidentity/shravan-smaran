"""Every screen in both languages in a low window and on a small phone: no button under another, none outside, nothing cut."""

import pytest

from tests.page_browser import LOW, SMALL, browser, club, phone  # noqa: F401
from tests.page_screens import SCREENS, bring

pytestmark = pytest.mark.browser
ALL = [(name, code) for name in SCREENS for code in ("en", "kn")]

LAYOUT = """
() => {
  const box = (node) => { const { x, y, width, height } = node.getBoundingClientRect(); return { x, y, width, height, what: node.dataset.press }; };
  return {
    buttons: [...document.querySelectorAll("button")].map(box),
    wide: document.documentElement.scrollWidth - innerWidth,
    high: document.documentElement.scrollHeight - innerHeight,
    cut: [...document.querySelectorAll("button, .band, .when, .fact, .head h1, .panel")]
      .filter((node) => node.scrollWidth > node.clientWidth + 1).map((node) => node.className + ": " + node.innerText),
  };
}
"""


def overlap(a, b):
    return (
        a["x"] < b["x"] + b["width"] - 0.5 and b["x"] < a["x"] + a["width"] - 0.5
        and a["y"] < b["y"] + b["height"] - 0.5 and b["y"] < a["y"] + a["height"] - 0.5
    )  # fmt: skip


@pytest.mark.parametrize("size", [LOW, SMALL], ids=["low", "small"])
@pytest.mark.parametrize(("name", "code"), ALL)
def test_no_button_under_another_and_none_outside_the_window(name, code, size, club, phone):
    page = bring(name, club, code, phone, size=size, look="dark")
    seen = page.evaluate(LAYOUT)
    assert seen["wide"] <= 0
    assert seen["cut"] == []
    buttons = seen["buttons"]
    for k, one in enumerate(buttons):
        assert one["x"] >= 0 and one["x"] + one["width"] <= size[0], one
        assert one["y"] >= 0 and one["y"] + one["height"] <= size[1], one
        assert one["height"] >= 48, one
        for other in buttons[k + 1 :]:
            assert not overlap(one, other), (one, other)
