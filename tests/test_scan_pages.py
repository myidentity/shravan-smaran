"""How many pages a PDF has, what is said of one that cannot be read, and a page as it is drawn for the screen."""

import pytest
from PIL import Image

from book.scan_pages import NoScan, draw_page, pages_in
from tests.made_scan import a_locked_pdf, a_pdf


@pytest.fixture
def file(tmp_path):
    def written(content):
        (tmp_path / "scan.pdf").write_bytes(content)
        return tmp_path / "scan.pdf"

    return written


@pytest.mark.parametrize("many", [1, 20, 21])
def test_the_pages_are_counted_also_where_they_are_too_many(file, many):
    assert pages_in(file(a_pdf(many)), 20) == many


@pytest.mark.parametrize(("content", "said"), [
    (b"", "no PDF"), (b"a book, typed", "no PDF"), (b"%PDF-1.4\nand nothing more", "no PDF"), (b"PK\x03\x04" + b"\0" * 500, "no PDF"), (a_locked_pdf(), "locked"),
])  # fmt: skip
def test_what_is_no_pdf_and_what_is_locked_is_said_plainly(file, content, said):
    with pytest.raises(NoScan, match=said):
        pages_in(file(content), 20)


def test_a_page_that_cannot_be_opened_is_a_damaged_file(file):
    whole = a_pdf(3)
    broken = whole.replace(b"/Type /Page\n", b"/Type /Pagf\n", 1)
    assert broken != whole
    with pytest.raises(NoScan):
        pages_in(file(broken.replace(b"/MediaBox", b"/MediaBix")[: len(whole) // 2]), 20)


def test_a_page_is_drawn_fourteen_hundred_dots_wide_and_no_page_is_drawn_larger_than_that(file, tmp_path):
    draw_page(file(a_pdf(3)), 2, tmp_path / "pages" / "002.webp")
    with Image.open(tmp_path / "pages" / "002.webp") as picture:
        assert picture.format == "WEBP" and picture.width == 1400 and abs(picture.height - 1400 * 680 / 440) <= 2
        assert abs(picture.convert("L").getpixel((700, 1000)) - 201) <= 3, "the second page and no other"
    long = Image.new("L", (100, 3000), 255)
    long.save(tmp_path / "long.pdf", "PDF", resolution=72)
    draw_page(tmp_path / "long.pdf", 1, tmp_path / "long.webp")
    with Image.open(tmp_path / "long.webp") as picture:
        assert picture.height <= 3001 and picture.width <= 101
    assert [one.name for one in tmp_path.rglob("*.part")] == []
