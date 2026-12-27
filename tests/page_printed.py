"""The second book in the stand-in server as if it had been read from a scan: its row says where it comes from, and its pictures are the printed page. The words are the third book's own."""

from book.shelf import load_shelf

COMES_FROM = next(book for book in load_shelf().books if book.id == "koti_chennaya").comes_from


def printed(server):
    """To be called when the book is there (`page_second_screens.made_up`)."""
    for code, part in server.second_nights.items():
        part |= {"comes_from": COMES_FROM[code], "pictures": {**part["pictures"], "printed": True}}
    return server
