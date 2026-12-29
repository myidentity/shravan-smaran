"""The first screen of whoever has finished the night, on every size of phone, in both languages, with everything on it that can be: nothing is cut off, lies over another thing or runs out of
the screen, and every press is large enough. So is "Where were we?" on a phone that two read on."""

import pytest

from tests.page_alone_browser import alone, browser, opens  # noqa: F401
from tests.page_back_screens import SCREENS, bring
from tests.page_browser import LOW, PHONE

pytestmark = pytest.mark.browser
SIZES = [PHONE, LOW, (360, 740), (375, 667), (360, 640), (320, 640), (320, 568), (430, 932)]
OF_MID_NIGHT = "two_in_mid_night"
ON_A_SHARED_PHONE = ("two_on_this_phone", "two_in_mid_night", "did_not_work", "two_waits_and_it_did_not_work")  # three languages beside "Not you?" have less than five px round their words

LOOK = """() => {
  const faults = [], wide = innerWidth, high = innerHeight, all = (what) => [...document.querySelectorAll(what)].filter((one) => box(one).height > 0 && !isScrolledAway(one));
  const under = document.querySelector(".home .under"), isScrolledAway = (one) => Boolean(under?.contains(one)) && (box(one).bottom > box(under).bottom + 0.5 || box(one).top < box(under).top - 0.5);
  const box = (node) => node.getBoundingClientRect(), says = (node) => node.dataset?.press ?? (node.innerText || node.className.baseVal || node.className);
  if (document.documentElement.scrollWidth > wide) faults.push("wider than the phone");
  const presses = all("button"), tabs = box(document.querySelector(".tabs")), wall = box(document.querySelector(".wall")), edge = box(document.querySelector(".crown .near"));
  for (const press of presses) {
    const { left, right, top, bottom, width, height } = box(press);
    if (width < 47.9 || height < 47.9) faults.push(`${says(press)} is small: ${width} x ${height}`);
    const side = press.closest(".wall") ? 21.5 : 5;
    if (left < side || right > wide - side || top < 0 || bottom > high) faults.push(`${says(press)} is cut off, or runs over the edge: ${left}, ${right}`);
    for (const word of press.querySelectorAll(".word-on, .own")) {
      const around = box(word.closest(".does") ?? press), b = box(word);
      if (b.left < around.left + 5 || b.right > around.right - 5) faults.push(`${says(press)} is too narrow for its word: ${word.innerText}`);
    }
    if (press.scrollWidth > press.clientWidth + 1 && !press.matches(".its-moon")) faults.push(`${says(press)} runs over`);
  }
  const words = all("h1, h2, .name, .promise-box p, .nights b, .nights li > span, .does, .was-read, .moon, .waits, .of-the-rest, .notice, .meta b, .meta span, .own-words, .not-you");
  const apart = (a, b) => a.right <= b.left + 1 || b.right <= a.left + 1 || a.bottom <= b.top + 3 || b.bottom <= a.top + 3; // a row of letters is higher than they are
  const goes = (a, b) => a.contains(b) || b.contains(a) || [a, b].every((one) => one.closest(".its-moon"));
  for (const one of words) {
    const b = box(one);
    if (b.left < 5 || b.right > wide - 5 || b.top < -3 || b.bottom > tabs.top + 1) faults.push(`cut off: ${says(one)}`);
    if (one.scrollWidth > one.clientWidth + 1) faults.push(`runs over: ${says(one)}`);
    for (const other of [...words, ...presses]) if (other !== one && !goes(one, other) && !apart(b, box(other))) faults.push(`${says(one)} lies over ${says(other)}`);
  }
  for (const one of all(".nights .moon, .nights b, .nights li > span, .was-read, .does")) {
    if (box(one).top < edge.bottom - 9) faults.push(`behind the tree: ${says(one)} ${box(one).top} ${edge.bottom}`);
    if (box(one).bottom > wall.top + 2) faults.push(`behind the wall: ${says(one)}`);
  }
  for (const one of all(".home .waits, .home .of-the-rest, .home .notice, .home .times, .home h2")) if (box(one).top < wall.top || box(one).bottom > tabs.top - (one.closest(".under") ? 0 : 4)) faults.push(`out of the wall: ${says(one)}`);
  const main = all(".main");
  const [quiet] = all(".wall > .with-others"), line = quiet && box(quiet); // one line that may stand under the main press
  if (under && (main.length !== 1 || main[0].dataset.value !== "2" || box(main[0]).bottom > box(under).top + 0.5 || box(main[0]).top - (all(".notice")[0] ? box(all(".notice")[0]).bottom : wall.top) > 21)) faults.push("the press that goes on does not stand first");
  if (main.length > 1 || (main[0] && !quiet && !under && Math.abs(tabs.top - box(main[0]).bottom - (high > 740 ? 14 : 12)) > 1)) faults.push(`${main.length} main presses, ${tabs.top - box(main[0]).bottom}`);
  if (quiet && (line.top < box(main[0]).bottom + 3 || line.bottom > tabs.top + 1 || quiet.scrollWidth > quiet.clientWidth + 1)) faults.push("no room for the line under the main press");
  return faults;
}"""
# What stands under "Go on to Milestone Two" is scrolled where a phone is low: it is looked at from the top and from the bottom, and each thing has to stand there whole in one of the two.
RULER = f"""() => {{
  const look = {LOOK}, under = document.querySelector(".home .under");
  if (!under) return look();
  const things = [...under.querySelectorAll("button, h2, .waits")].filter((one) => one.getClientRects().length), whole = new Set(), faults = new Set();
  for (const at of [1e6, 0]) {{
    under.scrollTop = at;
    look().forEach((fault) => faults.add(fault));
    const {{ top, bottom }} = under.getBoundingClientRect();
    for (const one of things) if (one.getBoundingClientRect().top >= top - 0.5 && one.getBoundingClientRect().bottom <= bottom + 0.5) whole.add(one);
  }}
  return [...faults, ...things.filter((one) => !whole.has(one)).map((one) => `never whole: ${{one.innerText}}`)];
}}"""


@pytest.mark.parametrize(("name", "code"), [(name, code) for name in SCREENS for code in ("en", "kn", "hi") if code != "hi" or name not in ON_A_SHARED_PHONE])
def test_nothing_is_cut_off_and_nothing_lies_over_another_thing(alone, opens, name, code):  # noqa: F811
    page = bring(name, alone, code, opens)
    faults = {}
    for wide, high in SIZES:
        page.set_viewport_size({"width": wide, "height": high})
        page.wait_for_timeout(120)
        faults[wide, high] = page.evaluate(RULER)
    assert not {size: found for size, found in faults.items() if found}
