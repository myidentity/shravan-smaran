"""The phone's own back key, and what a browser makes of it.

Chrome and Safari let nobody be kept on a page: an entry of the history that was laid down without a touch since the key was last pressed is skipped by the key, and the page is left. The
browser that a test drives does not skip any, so `untouched` holds every entry that a phone would skip now; the next touch frees them all."""

COUNTS = """
(() => {
  let touched = false;
  window.untouched = [];
  for (const kind of ["pointerdown", "keydown"]) addEventListener(kind, () => ((touched = true), (window.untouched = [])), true);
  addEventListener("popstate", () => (touched = false), true);
  const lay = history.pushState;
  history.pushState = function (...how) { if (!touched) window.untouched.push(how[2] ?? ""); return lay.apply(this, how); };
})();
"""
LEFT = "about:blank"  # what this phone showed before the app


def back_key(page):
    page.wait_for_timeout(120)  # the page may be on its way back to its first entry
    page.go_back()
    page.wait_for_timeout(120)


def goes_forward(page):
    page.go_forward()
    page.wait_for_timeout(250)


def entries(page):
    """Every address in the history of this window."""
    told = page.context.new_cdp_session(page).send("Page.getNavigationHistory")
    return [one["url"] for one in told["entries"]]


def is_left_by_the_next(page):
    """One press more, and the app is gone."""
    assert page.problems == []
    back_key(page)
    page.problems.clear()  # what the watching scripts miss on an empty page is no fault of the app
    return page.url == LEFT
