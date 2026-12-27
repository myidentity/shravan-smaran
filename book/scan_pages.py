"""The pages of a PDF: how many there are, and each of them drawn. Pdfium draws one page at a time and may not be called from two threads at once, so whoever uses this inside a
server gives it one thread of its own, off the loop."""

import pypdfium2
from pypdfium2 import raw

from book.sarvam import Plain

WIDTH, HEIGHT = 1400, 3000  # dots, at most: a page as large as a wall costs no more than another
QUALITY = 80
LOCKED = raw.FPDF_ERR_PASSWORD


class NoScan(Plain):
    """The file is not one that can be read here."""


def _opened(path):
    try:
        return pypdfium2.PdfDocument(path)
    except pypdfium2.PdfiumError as problem:
        if problem.err_code == LOCKED:
            raise NoScan("This PDF is locked with a password. Bring one that opens without it.") from None
        raise NoScan("This is no PDF, or a damaged one: it cannot be opened.") from None


def pages_in(path, most):
    """How many pages the file has. Of up to `most` each one is looked at: a file may open and hold a page that does not."""
    document = _opened(path)
    try:
        many = len(document)
        if many <= most:
            for number in range(many):
                document[number].close()
    except pypdfium2.PdfiumError:
        raise NoScan("This PDF is damaged: one of its pages cannot be opened.") from None
    finally:
        document.close()
    if not many:
        raise NoScan("This PDF has no page.")
    return many


def draw_page(path, number, into):
    """One page of it as a picture, written whole or not at all."""
    document = _opened(path)
    try:
        page = document[number - 1]
        width, height = page.get_size()
        picture = page.render(scale=min(WIDTH / width, HEIGHT / height)).to_pil().convert("RGB")
    finally:
        document.close()
    into.parent.mkdir(parents=True, exist_ok=True)
    part = into.with_suffix(".part")
    picture.save(part, "WEBP", quality=QUALITY, method=2)  # a page is waited for: the next method makes it no smaller and takes three times as long
    part.replace(into)
