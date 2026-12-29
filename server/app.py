"""The addresses of the server: the page, the sound and the pictures of the book, the sound of an answer, and the web socket."""

import asyncio
import json
import time
from pathlib import Path

from aiohttp import WSCloseCode, WSMsgType, web

from book.shelf import can_be_read, load_shelf, where_from
from server.addresses import AddressOf
from server.book_sound import answered, with_its_word
from server.discussion_moves import ClubMoves
from server.limits import Limits
from server.live import Live, Times
from server.letters_road import paid_by_name
from server.made import word_of, written_into
from server.messages import LONGEST, is_word
from server.offered import Offered
from server.preview import with_preview
from server.said import Said
from server.smaran.cards import Cards
from server.smaran.sound import ADDRESS, CardSound
from server.store import Store
from worker.smaran.own import Own

PAGE = Path(__file__).parent.parent / "page"
HERE = json.dumps({"t": "here"})
CLOSING = 1.0  # seconds a page is given to answer that it is being closed

STORE = web.AppKey("store", Store)
LIVE = web.AppKey("live", Live)
ADDRESS_OF = web.AppKey("address_of", AddressOf)


def create_app(*, night, db_path, calls, written, times=Times(), page=PAGE, clock=time.time, limits=Limits(), behind_a_proxy=False, keeper=None, help_site=""):
    """The whole server. `night`: the first book, as everybody holds it, with the others beside it. `calls`: LiveKit, or a stand-in. `written`: `worker.written.WrittenAnswers`, or a
    stand-in. `page`: the folder of the page's files. `limits`: how much may be used up. `keeper`: a `server.keeper.Keeper`, or None where there is no keeper's page.
    `help_site`: the address of the help, or "" (`server/help_site.py`)."""
    app = web.Application()
    store = app[STORE] = Store(db_path)
    cards = Cards(store, night, clock, Own(store.db, night, limits.only_the_book()), written)
    offered = Offered(night, limits)
    moves = ClubMoves(store, night, clock, times.count, times.invitation, offered)
    road = paid_by_name(getattr(written, "letters", None), store)  # a stand-in for the answers in writing may have none
    live = app[LIVE] = Live(store, moves, cards, calls, clock, times, limits, written, letter_road=road)
    app[ADDRESS_OF] = AddressOf(behind_a_proxy)
    live.made = word_of(Path(page))
    files = _Files(night, store, Path(page), live.made, behind_a_proxy, getattr(written, "shelf", None), offered, help_site)
    app.router.add_get("/", files.alone)
    app.router.add_get("/c/{link}", files.club)
    app.router.add_get("/club", files.no_club_yet)
    app.router.add_get("/evening/{language}.json", files.evening)
    app.router.add_get("/evening-sound/{language}/{number}.m4a", files.turn)
    app.router.add_get("/shelf/{language}.json", files.shelf)
    app.router.add_post("/shelf/heard/{word}", live.alone.shelf.heard)
    app.router.add_get("/night/{language}.json", files.night)
    app.router.add_get("/night/{number}/{language}.json", files.night)
    app.router.add_get("/sound/{language}.m4a", files.sound)
    app.router.add_get("/sound/{number}/{language}.m4a", files.sound)
    app.router.add_get("/picture/{folder}/{name}.webp", files.picture)
    app.router.add_get("/book/{book}/night/{number}/{language}.json", files.night)
    app.router.add_get("/book/{book}/sound/{number}/{language}.m4a", files.sound)
    app.router.add_get("/book/{book}/picture/{folder}/{name}.webp", files.picture)
    for address in ("/said/{word}", "/said/{word}/{side}"):
        app.router.add_get(address, Said(written).answer, allow_head=False)
    app.router.add_get(ADDRESS, CardSound(night).answer)
    app.router.add_get("/ws", _socket)
    app.router.add_static("/page", page)
    if keeper:
        keeper.stands_in(app)
    app.on_response_prepare.append(_headers)
    app.on_startup.append(lambda app: _run(live.start))
    app.on_shutdown.append(lambda app: _run(live.stop))
    app.on_cleanup.append(lambda app: written.close())
    app.on_cleanup.append(lambda app: calls.close())
    app.on_cleanup.append(lambda app: _run(store.close))
    return app


async def _run(what):
    what()


async def _headers(request, response):
    """The club's address is the key to the club: no other site may learn it as the place somebody came from."""
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers.setdefault("Cache-Control", "no-cache")  # the sound of a part says itself how long it may be kept


class _Files:
    def __init__(self, night, store, page, made, behind_a_proxy, asking, offered, help_site):
        """`asking`: a `worker.shelf.Asking`, or None where the shelf cannot be asked."""
        self._night, self._store, self._page, self._made, self._behind_a_proxy, self._asking = night, store, page, made, behind_a_proxy, asking
        self._help_site = help_site
        self._offered, self._can_be_read = offered, {code: can_be_read(night, code) for code in night.ready()}

    def _a_page(self, request, name, languages, status=200):
        """A page as it lies there now, with the word of the files it will load, the languages that may be chosen on it, where the help is, and what a messenger shows for it."""
        page = (self._page / name).read_text(encoding="utf-8")
        page = with_preview(written_into(page, self._made, self._offered.told_to_a_page(languages), self._help_site), request.headers.get("Host"), self._behind_a_proxy)
        return web.Response(text=page, content_type="text/html", status=status)

    async def alone(self, request):
        return self._a_page(request, "alone.html", self._offered.alone)

    async def club(self, request):
        """The same page where no club has this link: it says so in the reader's language."""
        link = request.match_info["link"]
        club = self._store.club_of(link) if is_word(link) else None
        languages = self._offered.at_the_shelf_of_clubs() if club is None else self._offered.at(club)
        return self._a_page(request, "together.html", languages, 404 if club is None else 200)

    async def no_club_yet(self, request):
        return self._a_page(request, "club.html", self._offered.at_the_shelf_of_clubs())

    async def evening(self, request):
        """From where the open evening reads, and what the three say in it."""
        language = self._ready(request)
        evening = self._night.for_reader(language).evening()
        if evening is None:
            raise web.HTTPNotFound
        turns = [
            {
                "number": turn.number,
                "who": turn.who,
                "text": turn.said[language],
                "sound": self._night.turn_sound(language, turn.number) and f"/evening-sound/{language}/{turn.number}.m4a",
                "seconds": turn.seconds(language),
            }
            for turn in evening.turns
        ]
        return web.json_response({"from": evening.first, "turns": turns})

    async def turn(self, request):
        number = request.match_info["number"]
        path = self._night.turn_sound(self._ready(request), int(number)) if number.isascii() and number.isdigit() and len(number) < 4 else None
        if path is None:
            raise web.HTTPNotFound
        return web.FileResponse(path, headers={"Content-Type": "audio/mp4"})

    async def shelf(self, request):
        """The books that the app means to read, and which of them it can: the same for everybody."""
        language = self._ready(request)
        told = load_shelf().told(language, self._can_be_read[language])
        return web.json_response({**told, "asks": self._asking is not None and self._asking.is_open()})

    async def night(self, request):
        language, night, of_another = self._ready(request), self._which(request), "book" in request.match_info
        at = f"{_of_the_book(request)}/sound/" + (f"{night.number}/" if of_another or night.number > 1 else "")
        lines, starts = night.lines(language), night.starts(language)
        return web.json_response(
            {
                "language": language,
                "first": night.first,
                "last": night.last,
                "seconds": night.seconds(language),
                "sound": with_its_word(f"{at}{language}.m4a", night.sound(language)),
                "lines": {number: lines[number] for number in starts if number in lines},
                "starts": starts,
                "pictures": _pictures(night, _of_the_book(request)),
                **(_said_of(night, language) if of_another else {}),
            }
        )

    async def sound(self, request):
        return answered(request, self._which(request).sound(self._ready(request)))

    def _which(self, request):
        """The night of this address. The first book's Night One has no number, and none of its own stands beside it."""
        books = self._night.for_reader(request.match_info["language"])
        number, book = request.match_info.get("number", "1"), _book_of(request, books)
        night = book.numbered(int(number)) if number.isascii() and number.isdigit() and len(number) < 4 else None
        if night is None or (book is books and night.number == 1 and "number" in request.match_info):
            raise web.HTTPNotFound
        return night

    async def picture(self, request):
        """`FileResponse` answers a browser that has it already with "not changed". Python before 3.13 does not know the type."""
        path = _book_of(request, self._night).picture(request.match_info["folder"], request.match_info["name"])
        if path is None:
            raise web.HTTPNotFound
        return web.FileResponse(path, headers={"Content-Type": "image/webp"})

    def _ready(self, request):
        language = request.match_info["language"]
        if language not in self._night.ready():
            raise web.HTTPNotFound
        return language


def _book_of(request, books):
    """The book of this address: the first where none is named, and that one has no address with its name."""
    if "book" not in request.match_info:
        return books
    there = next((one for one in books.books[1:] if one.book.key == request.match_info["book"]), None)
    if there is None:
        raise web.HTTPNotFound
    return there


def _said_of(night, language):
    """What the page has in its own words of the first book alone."""
    row = next(book for book in load_shelf().books if book.id == night.book.key)
    return {"book": row.id, "name": row.name[language], "writer": row.writer[language], "says": row.says[language], **where_from(row, language), "called": night.called.get(language)}


def _of_the_book(request):
    """How every address of this request's book begins; the first book's with nothing."""
    book = request.match_info.get("book")
    return f"/book/{book}" if book else ""


def _pictures(night, at):
    """The night's table, with the address of each picture; and of a book that was read from a scan, that they are the printed page."""
    table = night.pictures()
    rows = {"by_ear": table.by_ear, "plates": table.plates}
    told = {way: {line: f"{at}/picture/{table.folder}/{name}.webp" for line, name in there.items()} for way, there in rows.items()}
    return told | ({"printed": True} if night.book.scanned else {})


async def _socket(request):
    live = request.app[LIVE]
    socket = web.WebSocketResponse(heartbeat=live.times.heartbeat, max_msg_size=LONGEST, timeout=CLOSING)
    await socket.prepare(request)
    page = live.opened(request.app[ADDRESS_OF](request))
    page.tell("made", word=live.made)  # of the files that pages are made of: before anything else on every line
    writing = asyncio.create_task(_write(socket, page.out, live.times.heartbeat))
    try:
        async for message in socket:
            if message.type is WSMsgType.TEXT:
                live.take(page, message.data)
    finally:
        live.closed(page)
        writing.cancel()
    return socket


async def _write(socket, out, longest_silence):
    """Sends a page what waits for it, in its order, as fast as that page can take it. When nothing does, a word now and then:
    a page that hears nothing at all knows that its line is dead."""
    try:
        while (text := await _next(out, longest_silence)) is not None:
            await socket.send_str(text)
        await socket.close(code=WSCloseCode.GOING_AWAY)
    except ConnectionError:
        pass  # the page is gone; whoever reads from the socket finds that out


async def _next(out, longest_silence):
    try:
        return await asyncio.wait_for(out.get(), longest_silence)
    except TimeoutError:
        return HERE
