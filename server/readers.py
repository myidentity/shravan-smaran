"""The open pages of those who read alone, and what each of them is told: `MESSAGES.md`, "Somebody who reads alone". As in `live.py` it is
written first and told afterwards, and nobody is waited for.

What she types passes through here on its way to `worker/written.py`, and the answer on its way back. Both are handed on and kept nowhere.
"""

import logging
import sqlite3

from server.alone import NotNow
from server.limits import holds_for
from server.messages import CARD_MOVES, KEPT, MOVES_ALONE, SHELF_MOVES, WITHOUT_ANSWER, is_word
from server.moves import Refused
from server.nights import told as told_of_nights
from server.pages import OWN, make_theirs
from server.settings import club_room, own_room
from server.shelf import ShelfRoad
from server.smaran import telling
from server.smaran.cards import NONE
from server.state import reader_for
from worker.spending import AtTheShelf
from worker.written import Whose

log = logging.getLogger("server")

LONGEST_TYPED = 300  # letters
ASKS = ("asking", "paused")  # her call may be open in these; in the second for the end of an answer


class Readers:
    """`ask_livekit(what, club, person)` begins something that takes its time. `written`: a `worker.written.WrittenAnswers`. `comes_by(road, person)`: they
    have opened a page of this road, so one of the other road is theirs no more. `club_light(person)`: whether somebody of her club has written since she had its page. `only_typed`: as `Limits.only_typed` gives it."""

    def __init__(self, *, store, moves, cards, calls, her_calls, rooms, allowance, addresses, written, ask_livekit, comes_by, club_light, only_typed):
        self.store, self.moves, self.cards, self.calls, self.her_calls, self.rooms = store, moves, cards, calls, her_calls, rooms
        self.allowance, self.addresses, self.written, self.ask_livekit = allowance, addresses, written, ask_livekit
        self.comes_by, self.club_light, self.only_typed = comes_by, club_light, only_typed
        self.shelf = ShelfRoad(getattr(written, "shelf", None), moves.ready)  # a stand-in for the answers in writing may have none
        self.page_of = {}  # person: their one page

    def start(self):
        """Whoever was asking when the server stopped may be asking still."""
        for person in self.rooms.start():
            if self.store.person(person).place == "asking":
                self.her_calls.open(person)

    def looked_at(self):
        """About once a minute."""
        self._keep_marks()
        with self.store.change():
            for person in self.page_of:
                self.store.set_seen(person, self.moves.clock())
        for person, page in list(self.page_of.items()):
            self.cards.look(person)  # a day may have turned
            telling.tell(self.cards, page)
            self._tell(page)

    # Messages

    def take(self, page, message):
        t, n = message["t"], message.get("n")
        try:
            self._keep_marks()
            answer = self._answer(page, t, message)
        except Refused as no:
            answer = {"t": "sorry", **({"why": no.why} if isinstance(no, NotNow) else {})}
        except sqlite3.Error as problem:
            log.error("%s of person %s could not be written: %s", t, page.person, type(problem).__name__)
            answer = {"t": "sorry"}
        if t not in WITHOUT_ANSWER:
            page.tell(**answer, n=n)

    def _answer(self, page, t, message):
        if t == "hello":
            self._hello(page, message)
        elif t == "begin":
            self._begin(page, *(message.get(name) for name in ("code", "way", "book")))
        elif t == "stir":
            self.her_calls.pressed(page.person)
        elif t in SHELF_MOVES:
            return self._at_the_shelf(page, t, message)
        elif t != "here":
            if page.person is None:
                raise Refused("nobody yet")
            if t == "pass":
                return self._pass(page, message.get("room"))
            if t == KEPT:
                return {"t": KEPT, **self.cards.kept(page.person, message.get("night"), message.get("book"))}
            if t == "typed":
                self._typed(page, message.get("q"), message.get("text"))
            elif t in CARD_MOVES:
                self._card(page, t, message)
            elif t in MOVES_ALONE:
                self._move(page, t, [message.get(name) for name in MOVES_ALONE[t]])
            else:
                raise Refused("only in a club")
        return {"t": "ok"}

    # Whose page it is

    def _hello(self, page, message):
        secret, word, fresh = message.get("secret"), message.get("page"), message.get("fresh") is True
        if not is_word(word):
            raise Refused("a hello without a page")
        self.let_go(page)
        page.word = word
        her = self.store.reader_of(secret) if is_word(secret) else None
        if her is None:
            return self._tell(page, pressed=True)
        if not fresh and her.page not in (None, word):
            page.tell("replaced")
            raise Refused("a newer page is theirs")
        self.comes_by(OWN, her.id)
        self.moves.arrive(her.id, word, fresh, self.addresses.mark(page.address), from_club=message.get("from_club") is True)
        make_theirs(self.page_of, page, her.id, word)
        self.cards.look(her.id)
        self.cards.ask_again(her.id, lambda: self._cards_came(her.id))
        if fresh:
            self._after(her, page)
        else:
            self._tell(page, pressed=True)  # it has connected again by itself: nobody has pressed anything

    def _begin(self, page, code, way, book):
        if page.word is None or page.person is not None:
            raise Refused("no hello yet, or somebody already")
        mark = self.addresses.mark(page.address)
        self.allowance.must_take_somebody_new(mark)
        person, secret = self.moves.begin(code, way, page.word, self.allowance.day(), mark, book)
        self.allowance.somebody_began(mark)
        log.info("person %s is new and reads alone", person)
        make_theirs(self.page_of, page, person, page.word)
        page.tell("who", secret=secret)
        self._tell(page, pressed=True)

    def let_go(self, page):
        """The page is closed, or says hello anew."""
        person = page.person
        page.free()
        if self.page_of.get(person) is page:
            del self.page_of[person]

    # Moves

    def _move(self, page, t, what):
        before = self.moves.her(page.person)
        if t == "ask" and before.place != "door":
            self._must_have_a_call(before, page)
        getattr(self.moves, t)(page.person, *what)
        self.cards.reached(before, page.person)
        if t == "leave":
            telling.forget(page)
        if t == "ask":
            self.her_calls.open(page.person)
            self.rooms.may_open(page.person)
            self.ask_livekit(self.calls.send_worker, self.store.home_of(page.person).id, page.person)
        self._after(before, page, pressed=t not in WITHOUT_ANSWER)

    def _after(self, before, page, pressed=True):
        """What a change of her place brings with it: her call ends, and her page is told."""
        place = self.store.person(before.id).place
        if place not in ASKS:
            self.her_calls.close(before.id)
        elif place != "asking" and before.place == "asking":
            self.her_calls.ends_soon(before.id)
        if pressed:
            self.her_calls.pressed(before.id)
        if place != before.place:
            log.info("person %s: %s", before.id, place)
        self._tell(page, pressed)

    # Her cards

    def _card(self, page, t, message):
        telling.press(self.cards, page, t, message)
        self._tell(page, pressed=True)

    def _cards_came(self, person):
        """A question of hers has been asked again: a card may have come of it."""
        page = self.page_of.get(person)
        if page is not None:
            self.cards.look(person)
            telling.tell(self.cards, page)
            self._tell(page)

    # Asking aloud

    def _must_be_asked_aloud(self, her, page):
        """`her`: her row with her place in the book she has open. One that is asked in writing only is refused as `calls`: her page knows it by `typed_only`, and one from before gives her the field."""
        over = self._over(her, page)
        if over != "all" and self._is_typed_only(her):
            raise NotNow("calls")
        if over:
            raise NotNow(over)

    def _is_typed_only(self, her):
        return holds_for(self.only_typed, her.language, self._open_book(her).book.key)

    def _open_book(self, her):
        return self.moves.places.books_of(her).book_at(her.line)

    def _must_have_a_call(self, her, page):
        self._must_be_asked_aloud(her, page)
        self.allowance.must_have_a_call_for(her.id, self.her_calls.open_now())

    def _pass(self, page, room):
        her = self.moves.her(page.person)
        if room != "own" or her.place != "asking" or not self.her_calls.is_awake(her.id):
            raise Refused("no call is hers now")
        self._must_be_asked_aloud(her, page)
        self.rooms.may_open(her.id)
        name, token = self.calls.make_pass(self.store.home_of(her.id).link, her.id, own=True)
        return {"t": "pass", "room": room, "name": name, "url": self.calls.url, "token": token}

    # Asking in writing. No word of it goes anywhere but to `written`, and none of its errors into a log

    def _typed(self, page, number, text):
        _must_be_typed(text)
        before = self.store.person(page.person)
        whose = self._whose(before, page)
        if self.moves.typed_before(before.id, number) is None and (no := self.written.refuses(before.id, whose)):
            raise NotNow(no)
        ask = self.moves.typed(before.id, number)
        try:
            self.written.take(before.id, ask, text, whose, lambda answer: self._written(before.id, number, answer))
        except Exception as problem:
            log.error("person %s: what they typed was not taken: %s", before.id, type(problem).__name__)
            raise Refused("not taken") from None
        finally:
            self._after(before, page)

    def _written(self, person, number, answer):
        """To the page that is hers now. One that comes later asks with the same number again."""
        page = self.page_of.get(person)
        if page is None:
            return
        page.tell(**answer, q=number)
        try:
            self._tell(page)  # it has cost something
        except sqlite3.Error as problem:
            log.error("person %s is not told what is left: %s", person, type(problem).__name__)

    # Asking the shelf. It is no question about the book: nobody has to be somebody for it, and nothing of it is written

    def _at_the_shelf(self, page, t, message):
        if t == "ask_shelf":
            _must_be_typed(message.get("text"))
        room = page.person and own_room(self.store.home_of(page.person).link, page.person)
        return self.shelf.take(page, message, AtTheShelf(room, self.addresses.mark(page.address)))

    # What is left, and telling

    def _whose(self, her, page):
        club = self.store.club(her.club)
        return Whose(
            own_room(self.store.home_of(her.id).link, her.id), self.addresses.mark(page.address), None if club.alone else club_room(club.link), own=True
        )

    def _over(self, her, page):
        """What is used up for today. The minutes of the calls end only talking."""
        rupees = self.written.over(self._whose(her, page))
        return rupees or ("talk" if self.allowance.minutes_are_over(self.store.home_of(her.id).id) else None)

    def _tell(self, page, pressed=False):
        """All that shows on her page, if she has pressed or if something else shows now."""
        her = page.person and self.moves.her(page.person)
        ask = self.store.newest_ask(her.id) if her and her.place == "asking" else None
        cards = self.cards.summary(her.id) if her else NONE
        finished = her is not None and self.moves.has_finished(her)
        book = her and self._open_book(her)
        nights, books = (told_of_nights(book, her), self.moves.places.stages(her.id)) if her else ([], [])
        reader = reader_for(her, book and book.book.key, finished, nights, book and book.book.goes_on, books, ask and ask.number, self.moves.ready, her and self._over(her, page), cards, her is not None and self.club_light(her.id), her is not None and self._is_typed_only(her))
        if pressed or reader != page.shows:
            page.shows = reader
            page.tell(**reader)

    def tell_light(self, person):
        """The one thing that a page here is told of a club, and only when it has changed: that somebody has written, never who."""
        page = self.page_of.get(person)
        if page is None or page.shows is None or page.shows["club_light"] == (on := self.club_light(person)):
            return
        page.shows = {**page.shows, "club_light": on}
        page.tell("club_light", on=on)

    def _keep_marks(self):
        """On a new day every address has another mark."""
        if self.addresses.turned():
            marks = {person: self.addresses.mark(page.address) for person, page in self.page_of.items()}
            with self.store.change():
                for person, mark in marks.items():
                    self.store.set_mark(person, mark)


def _must_be_typed(text):
    if not isinstance(text, str) or not text.strip() or len(text) > LONGEST_TYPED:
        raise Refused("nothing to ask, or too much")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        raise Refused("half a letter") from None
