"""The covers of the shelf: every book of it has one, no two are the same drawing, and title and writer stand on the boards, in both languages, on a narrow phone too.
Asked of the page's own code, in the pretend phone, with the letters that the page is set in."""

import itertools
import re

import pytest

from tests.page_alone_browser import alone, browser, opens  # noqa: F401

pytestmark = pytest.mark.browser

# Each book as readers say it, and who wrote it: in English, and in Kannada letters, which no reader of Kannada has read yet.
BOOKS = {
    "shyamchi_aai": (("Shyam’s Mother", "Sane Guruji"), ("ಶ್ಯಾಮನ ತಾಯಿ", "ಸಾನೆ ಗುರೂಜಿ")),
    "hungry_stones": (("The Hungry Stones", "Rabindranath Tagore"), ("ಕ್ಷುಧಿತ ಪಾಷಾಣ", "ರವೀಂದ್ರನಾಥ ಟ್ಯಾಗೋರ್")),
    "koti_chennaya": (("Koti Chennaya", "Panje Mangesh Rao"), ("ಕೋಟಿ ಚೆನ್ನಯ", "ಪಂಜೆ ಮಂಗೇಶರಾವ್")),
    "gitanjali": (("Gitanjali", "Rabindranath Tagore"), ("ಗೀತಾಂಜಲಿ", "ರವೀಂದ್ರನಾಥ ಟ್ಯಾಗೋರ್")),
    "godaan": (("Godaan", "Premchand"), ("ಗೋದಾನ", "ಪ್ರೇಮಚಂದ್")),
    "panchatantra": (("Panchatantra", "Vishnu Sharma"), ("ಪಂಚತಂತ್ರ", "ವಿಷ್ಣು ಶರ್ಮ")),
    "thirukkural": (("Thirukkural", "Thiruvalluvar"), ("ತಿರುಕ್ಕುರಳ್", "ತಿರುವಳ್ಳುವರ್")),
    "kanyasulkam": (("Kanyasulkam", "Gurajada Apparao"), ("ಕನ್ಯಾಶುಲ್ಕಂ", "ಗುರಜಾಡ ಅಪ್ಪಾರಾವ್")),
    "saraswatichandra": (("Saraswatichandra", "Govardhanram Tripathi"), ("ಸರಸ್ವತೀಚಂದ್ರ", "ಗೋವರ್ಧನರಾಮ್ ತ್ರಿಪಾಠಿ")),
    "indulekha": (("Indulekha", "O. Chandu Menon"), ("ಇಂದುಲೇಖಾ", "ಒ. ಚಂದು ಮೆನನ್")),
    "chha_mana": (("Chha Mana Atha Guntha", "Fakir Mohan Senapati"), ("ಛ ಮಾಣ ಆಠ ಗುಂಠ", "ಫಕೀರ್ ಮೋಹನ್ ಸೇನಾಪತಿ")),
    "basavanna": (("The vachanas of Basavanna", "Basavanna"), ("ಬಸವಣ್ಣನ ವಚನಗಳು", "ಬಸವಣ್ಣ")),
    "sherlock_holmes": (("The Adventures of Sherlock Holmes", "Arthur Conan Doyle"), ("ಷರ್ಲಾಕ್ ಹೋಮ್ಸ್‌ನ ಸಾಹಸಗಳು", "ಆರ್ಥರ್ ಕಾನನ್ ಡಾಯ್ಲ್")),
    "devdas": (("Devdas", "Sarat Chandra Chattopadhyay"), ("ದೇವದಾಸ್", "ಶರತ್ ಚಂದ್ರ ಚಟ್ಟೋಪಾಧ್ಯಾಯ")),
    "experiments_with_truth": (("The Story of My Experiments with Truth", "Mohandas Karamchand Gandhi"), ("ಸತ್ಯದೊಂದಿಗೆ ನನ್ನ ಪ್ರಯೋಗಗಳು", "ಮೋಹನದಾಸ ಕರಮಚಂದ ಗಾಂಧಿ")),
    "mansarovar": (("Mansarovar", "Premchand"), ("ಮಾನಸರೋವರ", "ಪ್ರೇಮಚಂದ್")),
    "shakuntala": (("Shakuntala", "Kalidasa"), ("ಶಾಕುಂತಲ", "ಕಾಳಿದಾಸ")),
    "alice": (("Alice’s Adventures in Wonderland", "Lewis Carroll"), ("ಆಲಿಸ್ ಇನ್ ವಂಡರ್‌ಲ್ಯಾಂಡ್", "ಲೂಯಿಸ್ ಕ್ಯಾರಲ್")),
    "pride_and_prejudice": (("Pride and Prejudice", "Jane Austen"), ("ಪ್ರೈಡ್ ಅಂಡ್ ಪ್ರೆಜುಡೀಸ್", "ಜೇನ್ ಆಸ್ಟೆನ್")),
    "time_machine": (("The Time Machine", "H. G. Wells"), ("ದಿ ಟೈಮ್ ಮಷೀನ್", "ಎಚ್. ಜಿ. ವೆಲ್ಸ್")),
    "bhadrambhadra": (("Bhadrambhadra", "Ramanbhai Neelkanth"), ("ಭದ್ರಂಭದ್ರ", "ರಮಣಭಾಯಿ ನೀಲಕಂಠ")),
    "kabuliwala": (("Kabuliwala", "Rabindranath Tagore"), ("ಕಾಬೂಲಿವಾಲಾ", "ರವೀಂದ್ರನಾಥ ಟ್ಯಾಗೋರ್")),
}  # fmt: skip
CODES = ("en", "kn")
COLOUR = re.compile(r'(fill|stroke|opacity)="[^"]*"|(fill|stroke):[^;"]*|#[0-9a-fA-F]{3,8}\b|var\(--[\w-]+\)')
ALIKE = 0.77  # of two drawings by their outlines alone, 1 is the same: the two that are nearest to each other have 0.72, one and the same moved by a fortieth of its width 0.8 and more

ART = """async (ids) => { const { art, has, cover } = await import("/page/js/shelf/covers.js");
  return ids.map((id) => ({ has: has(id), art: art(id), cover: cover(id, { title: "One", writer: "Two", language: "en" })?.text ?? null })); }"""

# Each drawing as its outlines alone, so small that a line which is moved a little is the same line: how dark each of its 21 by 28 places is.
OUTLINES = """async (ids) => {
  const { art } = await import("/page/js/shelf/covers.js");
  const canvas = Object.assign(document.createElement("canvas"), { width: 21, height: 28 }), ctx = canvas.getContext("2d", { willReadFrequently: true });
  const all = [];
  for (const id of ids) {
    const image = new Image();
    image.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="84" height="112" viewBox="0 0 84 112"><style>* { fill: none !important; stroke: #000 !important; stroke-width: 1.5px !important; opacity: 1 !important; }</style>${art(id)}</svg>`);
    await image.decode();
    ctx.fillStyle = "#fff";
    ctx.fillRect(0, 0, 21, 28);
    ctx.drawImage(image, 0, 0, 21, 28);
    const dark = [...ctx.getImageData(0, 0, 21, 28).data].filter((_, k) => k % 4 === 0).map((light) => 255 - light);
    all.push(dark);
  }
  return all;
}"""

# The books stand on the shelf as the page has them; its own screen is taken away, or it would draw itself over them. Of each: its boards, every row on them, and how large its letters are.
STAND = """async ({ books, code }) => {
  document.documentElement.lang = code;
  const { cover } = await import("/page/js/shelf/covers.js");
  await new Promise((ready, no) => document.head.append(Object.assign(document.createElement("link"), { rel: "stylesheet", href: "/page/css/shelf.css", onload: ready, onerror: no })));
  document.body.innerHTML = `<main class="phone on-shelf"><div class="rolls"><ul class="books">${books.map(([id, title, writer]) => `<li data-id="${id}"><button type="button" class="its-book">${cover(id, { title, writer, language: code }).text}</button></li>`).join("")}</ul></div></main>`;
  const faces = ["400 20px 'Young Serif'", "700 20px 'Noto Serif Kannada'", "600 16px 'Anek Latin'", "600 16px 'Anek Kannada'"];
  await Promise.all(faces.map((face) => document.fonts.load(face, "aಕ")));
  await document.fonts.ready;
  return { set: faces.every((face) => document.fonts.check(face, "aಕ")), books: [...document.querySelectorAll(".books li")].map((li) => {
    const svg = li.querySelector("svg"), { x, y, width } = svg.getBoundingClientRect(), part = width / 128;
    const rows = (kind) => [...svg.querySelectorAll(kind)].map((text) => { const box = text.getBoundingClientRect(); return { words: text.textContent, left: box.left - x, right: box.right - x, top: box.top - y, bottom: box.bottom - y, size: parseFloat(getComputedStyle(text).fontSize) * part }; });
    return { id: li.dataset.id, boards: { right: 118 * part, bottom: 164 * part }, title: rows(".title"), writer: rows(".author") };
  }) };
}"""


def test_every_book_of_the_shelf_has_a_drawing_and_another_has_none(opens):  # noqa: F811
    page = opens()
    drawn = dict(zip([*BOOKS, "nobody_drew_it", "toString"], page.evaluate(ART, [*BOOKS, "nobody_drew_it", "toString"]), strict=True))
    assert len(BOOKS) == 22
    assert [name for name in BOOKS if not (drawn[name]["has"] and drawn[name]["art"] and drawn[name]["cover"])] == []
    for name in ("nobody_drew_it", "toString"):
        assert drawn[name] == {"has": False, "art": None, "cover": None}
    assert [name for name in BOOKS if "<text" in drawn[name]["art"]] == []  # a drawing has no word of its own, in no language


def test_no_two_are_the_same_drawing_when_their_colours_are_taken_away(opens):  # noqa: F811
    page = opens()
    lines = {name: COLOUR.sub("", one["art"]) for name, one in zip(BOOKS, page.evaluate(ART, list(BOOKS)), strict=True)}
    assert [pair for pair in itertools.combinations(BOOKS, 2) if lines[pair[0]] == lines[pair[1]]] == []
    seen = dict(zip(BOOKS, page.evaluate(OUTLINES, list(BOOKS)), strict=True))
    likeness = {pair: alike(seen[pair[0]], seen[pair[1]]) for pair in itertools.combinations(BOOKS, 2)}
    assert {pair: round(much, 2) for pair, much in likeness.items() if much > ALIKE} == {}


def alike(one, other):
    """1: the same places are dark in both; 0: they have nothing in common."""
    middle, middle_too = sum(one) / len(one), sum(other) / len(other)
    a, b = [x - middle for x in one], [x - middle_too for x in other]
    return sum(x * y for x, y in zip(a, b, strict=True)) / (sum(x * x for x in a) * sum(y * y for y in b)) ** 0.5


@pytest.mark.parametrize("size", [(390, 664), (320, 640)], ids=["390", "320"])
@pytest.mark.parametrize("code", CODES)
def test_title_and_writer_stand_on_the_boards(opens, code, size):  # noqa: F811
    page = opens(size=size)
    longer = [["godaan", "An Unknown Gentleman of Bhadrambhadrapuram and His Neighbours", "Somebody Whose Name is Long"], ["devdas", "ಕನ್ನಡದಲ್ಲಿ ಒಂದು ಬಹಳ ಉದ್ದವಾದ ಹೆಸರಿನ ಪುಸ್ತಕ", "ಮೋಹನದಾಸ ಕರಮಚಂದ ಗಾಂಧಿ"]]
    told = page.evaluate(STAND, {"code": code, "books": [[name, *both[CODES.index(code)]] for name, both in BOOKS.items()] + longer})
    assert told["set"], "the page's own letters did not come"
    wrong = []
    for book in told["books"]:
        rows, boards = [*book["title"], *book["writer"]], book["boards"]
        out = [row["words"] for row in rows if row["left"] < 9 or row["right"] > boards["right"] - 2 or row["top"] < 0 or row["bottom"] > boards["bottom"] + 1]
        if out or not 1 <= len(book["title"]) <= 3 or not 1 <= len(book["writer"]) <= 2 or book["title"][-1]["bottom"] > boards["bottom"] * 0.45:
            wrong.append((book["id"], out, [round(row["right"] - boards["right"], 1) for row in rows]))
    assert wrong == []
    assert [book["id"] for book in told["books"][: len(BOOKS)] if min(row["size"] for row in book["title"]) < 10] == []  # and they can be read


def test_every_book_that_stands_there_clips_its_own_boards(opens):  # noqa: F811
    page = opens()
    page.evaluate(STAND, {"code": "en", "books": [[name, *BOOKS[name][0]] for name in ("godaan", "godaan", "devdas", "shyamchi_aai")]})
    clips, used = page.evaluate("""() => [[...document.querySelectorAll(".books clipPath")].map((one) => one.id), [...document.querySelectorAll(".books [clip-path]")].map((one) => one.getAttribute("clip-path"))]""")
    assert len(set(clips)) == 4
    assert used == [f"url(#{clip})" for clip in clips]


def test_a_title_from_outside_is_only_words(opens):  # noqa: F811
    page = opens()
    page.evaluate(STAND, {"code": "en", "books": [["godaan", "<b>One</b> & <i>", '"Two"']]})
    assert page.locator(".books b, .books i").count() == 0
    assert "&" in page.locator(".books svg").text_content()
