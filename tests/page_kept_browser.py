"""What the tests of "What I kept from it" do with the pretend phone: its way of sending something on, in every manner that phones have, its clipboard, and what was painted."""

import json

from tests import page_alone_screens
from tests.page_alone_browser import tap
from tests.page_cards_server import NIGHT
from tests.page_cards_screens import letters
from tests.page_hindi import hindi_too

# What is painted: every word with its place and its width in the letters that are set then, every card, every drawing. `window.painted` holds one list for each canvas.
PAINTS = """
(() => {
  window.painted = [];
  const real = {}, proto = CanvasRenderingContext2D.prototype, lists = new WeakMap();
  const list = (ctx) => { if (!lists.has(ctx)) { const all = { size: [ctx.canvas.width, ctx.canvas.height], words: [], cards: [], drawings: [] }; lists.set(ctx, all); window.painted.push(all); } return lists.get(ctx); };
  const at = (ctx) => { const { a, b, c, d, e, f } = ctx.getTransform(); return [a, b, c, d, e, f]; };
  for (const name of ["fillText", "drawImage", "beginPath", "arcTo", "fill"]) real[name] = proto[name];
  proto.fillText = function (words, x, y) {
    const wide = this.measureText(words).width, size = Number(this.font.match(/([\\d.]+)px/)[1]);
    list(this).words.push({ words, x: this.textAlign === "right" ? x - wide : x, y, wide, size, font: this.font, ink: this.fillStyle, at: at(this) });
    return real.fillText.apply(this, arguments);
  };
  proto.drawImage = function (image, x, y, wide, high) { list(this).drawings.push({ x, y, wide, high, own: [image.naturalWidth, image.naturalHeight], ready: image.complete, src: decodeURIComponent(image.src) }); return real.drawImage.apply(this, arguments); };
  proto.beginPath = function () { this.corners = []; return real.beginPath.apply(this, arguments); };
  proto.arcTo = function (a, b) { this.corners.push([a, b]); return real.arcTo.apply(this, arguments); };
  proto.fill = function () {
    if (this.corners?.length === 4) { const xs = this.corners.map(([x]) => x), ys = this.corners.map(([, y]) => y);
      list(this).cards.push({ x: Math.min(...xs), y: Math.min(...ys), right: Math.max(...xs), foot: Math.max(...ys), colour: this.fillStyle, at: at(this) }); }
    return real.fill.apply(this, arguments);
  };
})();
"""

# The phone's sheet. It opens only while a tap is being carried out: whoever has awaited anything before, be it nothing at all, comes too late. An iPhone is a little kinder, and
# nobody knows by how much. `window.handed`: what it was given.
A_SHEET = """
(() => {
  let tap = false;
  const real = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function (name, hear, ...more) {
    if (name !== "click") return real.call(this, name, hear, ...more);
    return real.call(this, name, function (event) { tap = true; try { return hear.call(this, event); } finally { tap = false; } }, ...more);
  };
  window.handed = [];
  const how = "%s", no = (name) => Promise.reject(new DOMException("no", name));
  navigator.share = (what) => {
    const stood = document.querySelector(".picture img")?.src ?? null;
    window.handed.push({ keys: Object.keys(what).sort(), text: what.text, files: what.files ?? [], stood, tap });
    if (!tap) return no("NotAllowedError");
    if (how === "stays open") return window.handed.length === 1 ? new Promise(() => {}) : no("InvalidStateError");
    if (how === "closes") return no("AbortError");
    if (how === "refuses all") return no("NotAllowedError");
    if (how === "refuses" && what.files) return no("NotAllowedError");
    if (how === "takes no file" && what.files) return Promise.reject(new TypeError("no files"));
    return Promise.resolve();
  };
  if (how !== "older") navigator.canShare = (what) => !what.files || (what.files.length > 0 && how !== "takes no file");
})();
"""
TAKES, SAYS_NO, REFUSES, CLOSES = (A_SHEET % how for how in ("takes", "takes no file", "refuses", "closes"))
OLDER = A_SHEET % "older"  # it takes words, and cannot be asked for files
REFUSES_ALL = A_SHEET % "refuses all"
STAYS_OPEN = A_SHEET % "stays open"  # some never say that they were closed, and a second one is refused as long as the first is there
NO_SHEET = "delete Navigator.prototype.share; delete Navigator.prototype.canShare;"

A_CLIPBOARD = """
window.copied = [];
Object.defineProperty(navigator, "clipboard", { configurable: true, value: %s });
"""
COPIES = A_CLIPBOARD % "{ writeText: async (words) => void window.copied.push(words) }"
REFUSES_TO_COPY = A_CLIPBOARD % '{ writeText: () => Promise.reject(new DOMException("no", "NotAllowedError")) }'
NO_CLIPBOARD = A_CLIPBOARD % "undefined"

# What the phone was given to keep: the name of the file, and what is in it.
KEEPS = """
window.saved = [];
addEventListener("click", (event) => { const a = event.target.closest?.("a[download]"); if (a) { event.preventDefault(); window.saved.push({ name: a.download, href: a.href }); } }, true);
"""

SENTENCE = {
    "en": "I reached Milestone One of “Shyam’s Mother”. This is what I kept from it.",
    "kn": "ನಾನು “ಶ್ಯಾಮನ ತಾಯಿ” ಪುಸ್ತಕದ ಮೈಲಿಗಲ್ಲು 1 ತಲುಪಿದೆ. ನನ್ನ ನೆನಪಲ್ಲಿ ಉಳಿದದ್ದು ಇದು.",
}
READY = ".picture img"


def finished(alone, code="en", *, cards=NIGHT, night=None, name="Asha", way="ear", held=None):
    """She has finished the night; `night`: every card of it in the book's file; `held`: her own cards, none of them of today."""
    alone.read(page_alone_screens.a_book())
    alone.be(code, line=alone.last, way=way).hold(*(held or cards), due=3)
    alone.kept, alone.own_name = list(night or cards), name
    return alone


def to_the_picture(page, ready=READY):
    tap(page, "share_kept")
    page.wait_for_selector(ready)
    page.wait_for_timeout(100)
    return page


def the_picture(alone, opens, code="en", *, script="", ready=READY, phone=None, **more):
    """From the first screen to the picture."""
    finished(alone, code, **more)
    page = opens(script="".join([PAINTS, KEEPS, script or NO_SHEET + COPIES]), wait="[data-press=share_kept]", locale=f"{code}-IN", **(phone or {}))
    return to_the_picture(page, ready)


def painted(page):
    """What stands on the last picture that was made."""
    return page.evaluate("window.painted.at(-1)")


def on_it(page):
    """Every word of it, in the order in which it was painted."""
    return [one["words"] for one in painted(page)["words"]]


def handed(page):
    """What the sheet was given, last: {keys, text, files: how many, tap, same: whether the file is, byte by byte, what stood on the screen}."""
    return page.evaluate("""async () => {
      const last = window.handed.at(-1);
      if (!last) return null;
      const { files, stood, ...more } = last, bytes = async (blob) => [...new Uint8Array(await blob.arrayBuffer())].join();
      const same = files.length === 1 && stood !== null && (await bytes(files[0])) === (await bytes(await (await fetch(stood)).blob()));
      return { ...more, files: files.map(({ name, type, size }) => ({ name, type, size })), same };
    }""")


def presses(page):
    """What can be pressed now, from the top to the foot."""
    return page.evaluate("[...document.querySelectorAll('button[data-press]')].filter((one) => one.getAttribute('aria-disabled') !== 'true').map((one) => one.dataset.press)")


def word_of(page, press):
    return page.locator(f"[data-press={press}]").inner_text()


def says(page):
    return page.locator(".notice").inner_text()


def a_card(number, title, quote, drawing="lamp"):
    return {"number": number, "from": "night", "drawing": drawing, "title": title, "quote": quote}


def longest(k):
    """A card with as many letters as the book's own check lets through (`book.cards.LONGEST`)."""
    from book.cards import LONGEST

    both = ("en", "kn")
    title = {code: letters(code, LONGEST["title"], 9 + 5 * k) for code in both}
    return hindi_too(a_card(k, title, {code: letters(code, LONGEST["line"], 5 + 11 * k) for code in both}))


def holds(page):
    return json.loads(page.evaluate("localStorage.getItem('club:/')") or "{}")
