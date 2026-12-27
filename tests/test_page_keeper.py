"""The keeper's page as somebody uses it on a laptop: every step is pressed, from the word to what was read, without a page that is loaded again but where the test says so."""

import json
import shutil

import pytest

from book.books import BOOKS
from tests.keeper_browser import PHONE, KeeperServer, lays_down, on_a_laptop, press, says_its_rights
from tests.made_scan import RIGHTS, a_locked_pdf, a_pdf, name_of
from tests.made_third import KEY, THIRDS_FIRST, called, three_books_in, together
from tests.page_browser import browser, wait_for  # noqa: F401
from tests.stand_in import MadeDocAi, pages_read, refused

pytestmark = pytest.mark.browser
KOTI = BOOKS[KEY]
KNOWN = KOTI.scanned.scan
PDF = a_pdf(5)
FAULT = ".fault:not(:empty)"


@pytest.fixture(scope="module")
def three_books(tmp_path_factory):
    first, *others = three_books_in(tmp_path_factory.mktemp("three"))
    for file in first.nights[0].missing(first.ready()):  # the voices that its cards lack
        file.touch()
    return together(first, *others)


@pytest.fixture
def sarvam():
    return MadeDocAi(pages_read(5))


@pytest.fixture
def server(tmp_path, three_books, sarvam):
    server = KeeperServer(tmp_path, three_books, sarvam)
    yield server
    server.stop()


@pytest.fixture
def page(browser, server):  # noqa: F811
    page = on_a_laptop(browser, server)
    yield page
    assert page.problems == []
    page.context.close()


def text(page):
    return page.locator("#desk").inner_text()


def brought(page, pdf=PDF):
    says_its_rights(page)
    lays_down(page, pdf)
    page.wait_for_selector('[data-press="read"]')


@pytest.mark.parametrize("size", [(1280, 800), PHONE])
def test_a_long_sentence_about_the_rights_is_seen_whole_and_comes_in_on_one_line(browser, server, size):  # noqa: F811
    page = on_a_laptop(browser, server, size)
    long = "The Internet Archive names none for the item; Wikimedia Commons marks the file made from it “Public domain”, for a writer who died in 1937."
    page.locator('[name="rights"]').fill(long)
    cut = page.locator('[name="rights"]').evaluate("one => [one.scrollWidth - one.clientWidth, one.scrollHeight - one.clientHeight, document.documentElement.scrollWidth - innerWidth]")
    assert max(cut) <= 1, cut
    says_its_rights(page, rights=long.replace("; ", ";\n"))
    page.wait_for_selector(".lay-here")
    assert [row["source"]["rights"] for row in server.keeper._desk._rows.values()] == [long]
    page.context.close()


def read(page):
    brought(page)
    press(page, "read")
    page.wait_for_selector(".spread")


def test_from_the_rights_to_what_was_read_and_nothing_is_sent_before_its_price_is_pressed(page, server, sarvam):
    loaded, asked = [], []
    page.on("domcontentloaded", lambda page: loaded.append(page.url))
    page.on("request", lambda one: asked.append(f"{one.url} {one.headers} {one.post_data_buffer if len(one.post_data_buffer or b'') < 5000 else b''}"))
    assert page.url == f"{server.address}/keeper", "the word does not stay in the address"

    # The rights come first: without them there is nowhere to lay a file.
    assert page.locator("input[type=file]").count() == 0
    says_its_rights(page, died="1966")
    page.wait_for_selector(FAULT)
    assert "its writer did not die in 1965 or earlier" in text(page) and page.locator("input[type=file]").count() == 0
    assert page.locator('[name="lies_at"]').input_value() == RIGHTS["lies_at"], "what was typed stays"
    says_its_rights(page, rights="")
    wait_for(page, lambda: "host" in page.locator(FAULT).inner_text())
    says_its_rights(page)

    # The file: what the page says of it before one is chosen, and what is refused.
    page.wait_for_selector(".lay-here")
    assert "One PDF, at most 20 pages and 100 MiB. Bring a longer book in parts." in text(page) and page.locator(FAULT).count() == 0
    for pdf, said in ((a_pdf(21), "21 pages, and 20 are the most"), (b"no pdf", "This is no PDF"), (a_locked_pdf(), "locked")):
        lays_down(page, pdf)
        wait_for(page, lambda said=said: page.locator(FAULT).count() and said in page.locator(FAULT).inner_text())
    lays_down(page, PDF)

    # The price stands there before anything is sent.
    page.wait_for_selector('[data-press="read"]')
    assert "5 pages. Reading them costs Rs 2.50." in text(page) and "Nothing has been sent yet." in text(page)
    page.wait_for_function("document.querySelectorAll('.its-pages img').length === 5 && [...document.images].every((one) => one.naturalWidth === 1400)")
    assert sarvam.sent == [] and page.url.endswith(f"#{name_of(PDF)}")
    sarvam.pending = 200
    press(page, "read")
    page.wait_for_selector(".waits")
    wait_for(page, lambda: "Sarvam has the file. It says: pending." in text(page) and "1 second" in text(page))
    assert "%" not in text(page) and page.locator('[data-press="read"]').count() == 0
    sarvam.pending = 0

    # What was read.
    page.wait_for_selector(".spread")
    assert "Not on the shelf yet." in text(page) and page.locator('.shelved a').count() == 0 and page.locator(".cut").count() == 0
    assert "31 blocks were found; 7 are no text of the book and are left out." in text(page) and "2 blocks" in text(page)
    assert "What is not marked can be wrong too. Read it beside the scan." in text(page)
    assert len(sarvam.sent) == 1 and loaded == []
    assert len(asked) > 10 and not [one for one in asked if "a name that nobody is told" in one], "the file's own name leaves the browser with nothing"


def test_every_line_that_sarvam_read_stands_beside_its_own_frame(page, sarvam):
    read(page)
    given = [json.loads(one) for one in pages_read(5).values()]
    for number, its in enumerate(given, start=1):
        spread = page.locator(f"#page-{number}")
        for block in its["blocks"]:
            there = spread.locator(f'.block[data-block="{block["block_id"]}"]')
            assert "\n".join(line.strip() for line in there.locator(".line").all_text_contents()) == block["text"]
            left_out = block["layout_tag"] in ("header", "footer", "page-number")
            assert ("left-out" in there.get_attribute("class")) == left_out == (f"Left out: {block['layout_tag']}" in there.inner_text())
            unsure = not left_out and block["confidence"] < 0.80
            assert there.locator(".sure").count() == spread.locator(f'.frame[data-block="{block["block_id"]}"] b').count() == int(unsure)
            frame, scan, words = (spread.locator(one).bounding_box() for one in (f'.frame[data-block="{block["block_id"]}"]', ".scan", f'.block[data-block="{block["block_id"]}"]'))
            left, top, right, bottom = block["bbox_norm"]
            assert abs(frame["x"] - scan["x"] - left * scan["width"]) < 2 and abs(frame["width"] - (right - left) * scan["width"]) < 2
            assert abs(frame["y"] - scan["y"] - top * scan["height"]) < 2 and abs(frame["height"] - (bottom - top) * scan["height"]) < 2
            assert abs(words["y"] - frame["y"]) < 2, "what was read stands at the height of what is printed"


def test_a_block_and_its_frame_light_up_together_and_no_other(page):
    read(page)
    for one, other in ((".block", ".frame"), (".frame", ".block")):
        page.locator(f'{one}[data-block="p1-b4"]').hover()
        assert page.locator(".both").evaluate_all("all => all.map((one) => one.dataset.block)") == ["p1-b4", "p1-b4"]
        assert "both" in page.locator(f'{other}[data-block="p1-b4"]').get_attribute("class")
    page.locator("h1").first.hover()
    assert page.locator(".both").count() == 0


@pytest.mark.parametrize("size", [(1280, 800), PHONE])
def test_nothing_reaches_out_of_the_window_or_of_its_page(browser, server, size):  # noqa: F811
    page = on_a_laptop(browser, server, size)
    wide = "document.documentElement.scrollWidth <= innerWidth"
    assert page.evaluate(wide)
    says_its_rights(page, died="1966", rights="In the public domain, for its writer died more than sixty years ago. " * 3)
    page.wait_for_selector(FAULT)
    assert page.evaluate(wide)
    says_its_rights(page)
    page.wait_for_selector(".lay-here")
    assert page.evaluate(wide)
    lays_down(page, PDF)
    page.wait_for_selector('[data-press="read"]')
    assert page.evaluate(wide)
    press(page, "read")
    page.wait_for_selector(".spread")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(500)
    assert page.evaluate(wide)
    out = """() => [...document.querySelectorAll(".letters .line, .letters small, .letters .sure")].filter((one) => {
      const its = one.getBoundingClientRect(), page = one.closest(".letters").getBoundingClientRect();
      const range = document.createRange(); range.selectNodeContents(one);
      return its.left < page.left || range.getBoundingClientRect().right > page.right + 1;
    }).map((one) => one.textContent)"""
    assert page.evaluate(out) == []
    if size == PHONE:
        scan, letters = (page.locator(f"#page-1 {one}").bounding_box() for one in (".scan", ".letters"))
        assert scan["y"] + scan["height"] <= letters["y"] + 1, "the scan above its text"
    page.context.close()


def test_two_presses_and_a_server_that_is_started_anew_between_make_one_job(page, server, sarvam):
    sarvam.pending = 10_000
    brought(page)
    page.locator('[data-press="read"]').dblclick()
    page.wait_for_selector(".waits")
    wait_for(page, lambda: sarvam.jobs)
    server.restart()
    page.wait_for_selector(".ended")
    assert "Open the keeper’s address with its word once more." in text(page) and "second" not in text(page), "no seconds go on where nobody can say how it stands"
    sarvam.pending = 0
    page = on_a_laptop(page.context.browser, server)  # the new server asks for the word again
    page.goto(f"{server.address}/keeper#{name_of(PDF)}")
    page.wait_for_selector(".spread")
    assert len(sarvam.sent) == 1 and server.keeper.ledger.spent() == 2.5
    page.context.close()


def test_what_sarvam_refuses_is_said_and_the_price_stands_there_again(page, sarvam):
    sarvam.breaks["parse"] = [refused(402)]
    brought(page)
    press(page, "read")
    page.wait_for_selector(".ended")
    assert "Sarvam refused (status 402). Nothing was read, and it cost nothing." in text(page) and "Reading them once more costs Rs 2.50 again." in text(page)
    press(page, "read")
    page.wait_for_selector(".spread")
    assert len(sarvam.jobs) == 1


def test_the_same_file_opens_its_reading_at_once_and_reading_it_again_lies_beside_it(page, server, sarvam):
    read(page)
    press(page, "another")
    page.wait_for_selector("form")
    assert page.locator('[name="name"]').input_value() == "" and page.url == f"{server.address}/keeper"
    says_its_rights(page)
    lays_down(page, PDF)
    page.wait_for_selector(".spread")
    assert len(sarvam.sent) == 1 and "Read it again (Rs 2.50)" in text(page) and "27 December 2026, 08:25" in text(page)
    sarvam.pages = {number: one.replace("ಬಹು".encode(), "ಬಾಹು".encode()) for number, one in sarvam.pages.items()}
    sarvam.looks = 0
    sarvam.pending = 40
    press(page, "read")
    page.wait_for_selector(".waits")
    assert page.locator(".spread").count() == 5, "the reading that is there stays to be seen"
    wait_for(page, lambda: "This is its reading 2 of 2; the other one is kept." in text(page))
    assert page.locator('.block[data-block="p1-b4"]').inner_text().startswith("ಬಾಹು") and len(sarvam.sent) == 2
    page.reload()
    page.wait_for_selector(".spread")
    assert "reading 2 of 2" in text(page)
    page.go_back()
    page.wait_for_selector("form")


# The scan of the book that stands on the shelf


@pytest.fixture
def its_scan(tmp_path):
    there = tmp_path / "scans" / KNOWN
    (there / "read").mkdir(parents=True)
    for number in range(1, 6):
        shutil.copy(KOTI.folder / "source" / f"page_{number:03d}.json", there / "read")
    (there / "scan.pdf").write_bytes(PDF)
    (there / "row.json").write_text(json.dumps({"row": {"name": "Koti Chennaya", "writer": "Panje Mangesh Rao", "language": "kn"}, "pages": 5, "bytes": len(PDF)}))
    return there


@pytest.mark.parametrize("inside_the_first", [False, True])
def test_the_page_knows_the_scan_of_the_third_book_and_its_press_opens_that_book(browser, its_scan, server, inside_the_first):  # noqa: F811
    page = on_a_laptop(browser, server)
    if inside_the_first:  # this browser has begun the first book: it is that one which `/` would open
        page.goto(server.address)
        page.locator('[data-press="begin"][data-value="eye"]').click()
        wait_for(page, lambda: page.locator(".page [data-line]").count())
        page.wait_for_timeout(300)
    page.goto(f"{server.address}/keeper#{KNOWN}")
    page.wait_for_selector(".spread")
    assert "This is the scan of “Koti Chennaya”." in text(page) and "It stands on the shelf." in text(page) and "Not on the shelf yet" not in text(page)
    page.locator('[data-to="lines"]').click()
    lines = page.locator(".cut .lines li")
    assert lines.count() == 88 and lines.first.locator("span").inner_text().startswith("ಬಹು ಕಾಲದ ಹಿಂದೆ") and page.url.endswith(f"#{KNOWN}")
    assert "They were cut by a table that an AI wrote" in text(page) and "No reader of Kannada has read it." in text(page) and "Put right: 9" in text(page)
    lines.first.locator("button").click()
    wait_for(page, lambda: abs(page.locator("#page-1").bounding_box()["y"]) < 90)
    page.locator(".shelved a").click()
    page.wait_for_selector('[data-press="begin"], [data-press="go_on"]')
    wait_for(page, lambda: called()["en"] in page.locator("#app").inner_text())
    assert page.url == f"{server.address}/", "the sign has gone from the address"
    page.wait_for_timeout(900)
    page.locator('[data-press="begin"][data-value="eye"]').click()
    wait_for(page, lambda: page.locator(f'.page [data-line="{THIRDS_FIRST}"]').count())
    assert page.problems == []
    page.context.close()


def test_a_book_that_is_not_here_opens_the_first_screen_as_it_always_is(browser, server):  # noqa: F811
    for name in ("gitanjali", "no_such_book"):
        page = on_a_laptop(browser, server)
        page.goto(f"{server.address}/#book-{name}")
        page.wait_for_selector('[data-press="begin"]')
        page.wait_for_timeout(600)
        assert "Shyam" in page.locator("#app").inner_text() and page.url == f"{server.address}/" and page.problems == []
        page.context.close()
