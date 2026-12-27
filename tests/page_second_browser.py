"""What the tests of the second book ask of a screen: whose covers stand on it, and whether anything of the other book does."""

from tests.page_alone_browser import everything

# A line of each cover that no other drawing has: the mother's sari on that of the first book, the ground of the second one's boards.
COVERS = {"first": "M22 98C18 76 24 60 34 57", "second": "#6449AE"}
OF_THE_FIRST = ("Shyam", "Guruji", "banyan", "village", "malaria", "ಶ್ಯಾಮ", "ಗುರೂಜಿ", "ಆಲದ", "ಹಳ್ಳಿ", "ಮಲೇರಿಯಾ", "ವ್ರತ")
OF_THE_SECOND_BOOK = ("Hungry", "Stones", "Tagore", "white house", "empty stair", "Karim", "ಕ್ಷುಧಿತ", "ಟ್ಯಾಗೋರ್", "ಬಿಳಿ ಮನೆ", "ಮೆಟ್ಟಿಲ", "ಕರೀಮ್")


def covers(page):
    """Whose covers can be seen."""
    drawn = page.evaluate("document.getElementById('app').innerHTML")
    return [name for name, line in COVERS.items() if line in drawn]


def words_of(page, some):
    """Those of these words that stand anywhere on the screen, or are read out."""
    said = everything(page)
    return [word for word in some if word in said]


def pictures(page):
    """The addresses of the book's pictures that have a place on the screen."""
    return page.evaluate("[...document.querySelectorAll('[data-key]')].map((one) => one.dataset.key.replace('plate ', '')).filter((key) => key.includes('/picture/'))")


def presses(page):
    return page.evaluate("[...document.querySelectorAll('button[data-press]')].map((one) => one.dataset.press).join(' ')")


def holds_nothing_of_the_first(page):
    """No word, no cover, no picture of "Shyam's Mother", and no press to people."""
    assert words_of(page, OF_THE_FIRST) == [] and "first" not in covers(page)
    assert [address for address in pictures(page) if not address.startswith("/book/hungry_stones/")] == []
    assert "to_letters" not in presses(page).split() and page.locator(".with-others").count() == 0


def holds_nothing_of_the_second(page):
    assert words_of(page, OF_THE_SECOND_BOOK) == [] and "second" not in covers(page)
    assert [address for address in pictures(page) if address.startswith("/book/")] == []
