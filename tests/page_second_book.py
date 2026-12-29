"""A second book in the stand-in server, as "The books" in `server/MESSAGES.md` says: its night at an address that says the book, her place in each kept for itself, and which one she has open. What is said
of it is no kinder than the real server (`test_server_made_up_second.py`)."""

from types import SimpleNamespace

from aiohttp import web

from book.shelf import load_shelf
from server.nights import stage_of_the_book
from tests.made_night import starts_in
from tests.made_pictures import files_in, table_for
from tests.made_second import LATER_IN_SECOND, SECOND_CALLED, SECOND_FIRST, colours_in

CODES = ("en", "kn", "hi")
FIRST_BOOK, SECOND_BOOK = "shyamchi_aai", "hungry_stones"
PLAIN = {"en": "He heard a step on the empty stair.", "kn": "ಖಾಲಿ ಮೆಟ್ಟಿಲ ಮೇಲೆ ಹೆಜ್ಜೆಯ ಸದ್ದು.", "hi": "सूनी सीढ़ी पर उसे क़दमों की आहट सुनाई दी।"}
AT = f"/book/{SECOND_BOOK}"
ROW = next(book for book in load_shelf().books if book.id == SECOND_BOOK)


CALLED_LATER = {"en": "The long hall", "kn": "ಉದ್ದದ ಕೋಣೆ", "hi": "लंबा दालान"}


def a_night_of_the_second(lines=20, seconds_a_line=1.0, texts=None, seconds=None, number=1, first=SECOND_FIRST, called=SECOND_CALLED):
    """Its first part, in three languages, as `/book/hungry_stones/night/1/<language>.json` gives it; or the later one that is called so, with its number and its first line."""
    texts, last = texts or {}, first + lines - 1
    begins = {code: starts_in(code, lines, seconds_a_line, LATER_IN_SECOND) for code in CODES}
    more = (seconds or begins["en"][-1]) - begins["en"][-1]
    table = table_for(first, last, number)
    pictures = {way: {str(line): f"{AT}/picture/{table['folder']}/{name}.webp" for line, name in table[way]} for way in ("by_ear", "plates")}
    return {
        code: {
            "language": code, "book": SECOND_BOOK, **{what: getattr(ROW, what)[code] for what in ("name", "writer", "says")}, "called": called[code], "first": first, "last": last, "seconds": round(begins[code][-1] + more, 2),
            "sound": f"{AT}/sound/{number}/{code}.m4a", "lines": {str(n): texts.get(code, {}).get(n, PLAIN[code]) for n in range(first, last + 1)},
            "starts": {str(first + k): second for k, second in enumerate(begins[code][:-1])}, "pictures": pictures,
        }
        for code in CODES
    }  # fmt: skip


class HasBooks:
    """For the stand-in of `/`. `self.you` holds her place in the book she has open, with its `book`; `self.elsewhere` her place in every other one that she has begun."""

    def _begin_books(self):
        self.elsewhere = {}  # id: {line, furthest, finished}
        self.second_nights = None  # what its address gives, by the language; None: the second book is not here
        self.second_later = None  # the same of its second night; None: it has one
        self.of_the_second_asked = []  # the language, each time a page has fetched its night

    # Steering

    def read_second(self, night, sound, later=None):
        """The second book is here, with this night (`a_night_of_the_second`), or not: None. `sound(seconds)` makes one. `later`: its second night, where that is here too."""
        self.second_nights, self.second_later = night, later
        if night is None:
            return
        colours_in(self.folder / "second" / "pictures")
        files_in(self.folder / "second" / "pictures", 2)
        for number, parts in enumerate(filter(None, (night, later)), 1):
            for code, part in parts.items():
                (self.folder / f"second-{number}-{code}.wav").write_bytes(sound(part["starts"][str(part["last"])] + 1))

    def been(self, book, line, furthest=None, finished=False):
        """Her place in a book that is not open now."""
        self.elsewhere[book] = {"line": line, "furthest": line if furthest is None else furthest, "finished": finished}
        return self

    # What there is

    def books_here(self):
        """{id: the book}, the first one first."""
        second = self.second_nights and SimpleNamespace(nights=tuple(SecondNight(parts, number) for number, parts in enumerate(self._parts(), 1)))
        return {FIRST_BOOK: self.book} | ({SECOND_BOOK: _with_its_ways(second)} if second else {})

    def _parts(self):
        return [parts for parts in (self.second_nights, self.second_later) if parts]

    @property
    def open_book(self):
        return self.books_here()[self.you["book"]]

    def _stages(self):
        """`reader.books`."""
        if not self.you:
            return []
        reached = {book: place["furthest"] for book, place in self.elsewhere.items()} | {self.you["book"]: self.you["furthest"]}
        return [{"id": name, "stage": stage_of_the_book(book, reached.get(name, book.nights[0].first - 1))} for name, book in self.books_here().items()]

    def _reached(self, book):
        return self.you["furthest"] if self.you["book"] == book else self.elsewhere.get(book, {"furthest": 0})["furthest"]

    # The moves

    def _open(self, book):
        """Says whether it is here. Her place in the one she leaves is kept."""
        there = self.books_here().get(book) if isinstance(book, str) else None
        if there is None:
            return False
        if book != self.you["book"]:
            first = there.nights[0].first
            place = self.elsewhere.pop(book, {"line": first, "furthest": first - 1, "finished": False})
            self.elsewhere[self.you["book"]] = {name: self.you[name] for name in place}
            self.you = {**self.you, "book": book, **place}
        return True

    def _on_open_book(self, message):
        return bool(self.you) and self.you["place"] == "door" and self._open(message.get("book"))

    # Serving

    def _book_addresses(self, app):
        app.router.add_get("/book/{book}/night/{number}/{language}.json", self._night_of_the_second)
        app.router.add_get("/book/{book}/sound/{number}/{language}.m4a", self._sound_of_the_second)
        app.router.add_get("/book/{book}/picture/{folder}/{name}.webp", self._picture_of_the_second)

    def _is_the_second(self, request):
        """Gives which of its nights is asked for."""
        number = request.match_info.get("number", "1")
        parts = dict(enumerate(self._parts(), 1)).get(int(number) if number.isdecimal() else 0)
        if parts is None or request.match_info["book"] != SECOND_BOOK or request.match_info.get("language", "en") not in parts:
            raise web.HTTPNotFound
        return parts

    async def _night_of_the_second(self, request):
        parts = self._is_the_second(request)
        self.of_the_second_asked.append(request.match_info["language"])
        return web.json_response(parts[request.match_info["language"]])

    async def _sound_of_the_second(self, request):
        self._is_the_second(request)
        return web.FileResponse(self.folder / f"second-{request.match_info['number']}-{request.match_info['language']}.wav")

    async def _picture_of_the_second(self, request):
        self._is_the_second(request)
        file = self.folder / "second" / "pictures" / request.match_info["folder"] / f"{request.match_info['name']}.webp"
        if not file.exists():
            raise web.HTTPNotFound
        return web.FileResponse(file, headers={"Content-Type": "image/webp", "Cache-Control": "no-cache"})


class SecondNight:
    """For `server/nights.py`, as `page_server.OneNight`."""

    def __init__(self, parts, number=1):
        self.number = number
        self.parts, self.first, self.last = parts, parts["en"]["first"], parts["en"]["last"]
        self.called = {code: part["called"] for code, part in parts.items()}

    def minutes(self, language, line=None):
        part = self.parts[language]
        return max(1, int((part["seconds"] - (0 if line is None else part["starts"].get(str(line), 0))) / 60 + 0.5))


def _with_its_ways(book):
    """The two that a book is asked."""
    nights = book.nights
    book.of = lambda line: next((night for night in reversed(nights) if line >= night.first), nights[0])
    book.numbered = lambda number: next((night for night in nights if night.number == number and type(number) is int), None)
    return book
