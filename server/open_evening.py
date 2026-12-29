"""The open evening as it happens: the page of `/club`, from "Join now" to the night's end. `MESSAGES.md`, "The open evening". When one can be begun, how it is made and
deleted: `evenings.py`; what becomes of it: `evening_moves.py`. Everything that an evening has in common with a club is done by `live.py`: the count, the book, the call, the talk.
"""

import logging
import sqlite3

from server.alone import NotNow
from server.evening_moves import AT_A_TOP, EveningMoves
from server.evenings import NONE_NOW
from server.messages import WITHOUT_ANSWER, is_word
from server.moves import Refused
from server.ways import EVENING, way_of

log = logging.getLogger("server")

AS_IN_A_CLUB = ("at", "pause", "go_on", "stir", "pass", "here", "call_svaram")


class OpenEvening:
    """`live`: the `Live` that this belongs to. `evenings`: a `server.evenings.Evenings`. `addresses`: whence a page comes. `later(seconds, do, club)` makes a
    timer, `ask_livekit(what, club, about)` begins something that takes its time."""

    def __init__(self, live, evenings, addresses, later, ask_livekit):
        self._live, self._store, self._evenings, self._addresses = live, live.store, evenings, addresses
        self._later, self._ask_livekit = later, ask_livekit
        self._moves = EveningMoves(live.moves, evenings)
        self._timers = {}  # an evening whose talk is open: the next look at it
        self._pressed = {}  # the same: when she last pressed something
        self._spent = {}  # the same: when it was first seen that its rupees are used up

    def start(self):
        """The server has just started: nobody has a page open yet."""
        self._evenings.forget_earlier()
        self._live.club_shelf.look()
        for club in self._store.evenings():
            if self._moves.is_open(club.id):
                self._watch(club.id)

    def stop(self):
        for timer in self._timers.values():
            timer.cancel()

    def looked_at(self, in_use):
        """About once a minute. `in_use`: the clubs in which a page is open."""
        self._evenings.forget_earlier(in_use)
        self._live.club_shelf.look()

    def gone(self, person):
        """No page of theirs has been open for a while; they may be somebody of a club. The three do not talk on without her."""
        if way_of(self._store.club(person.club)) == EVENING and person.place == "room" and self._moves.is_open(person.club):
            self._is_over(person.club, "one_left")

    def shown(self, club, people, person, state):
        """What stands in the visitor's `state` beside what a club's says. The three are where the visitor is."""
        you, three = state["you"], [one for one in people if one.played]
        there = [
            {"id": one.id, "name": one.name, "language": one.language, "colour": one.colour, "inviter": False, "place": you["place"],
             "line": you["line"], "played": one.played}
            for one in three
        ] if you and you["place"] != "door" else []  # fmt: skip
        why = "top" if you and you["place"] == "ended" and self._moves.ended_at_a_top(club.id) else None
        return {"people": there, "evening": {"turn": club.turn, "why": why, "finished": self._evenings.has_finished(club.made_by)}}

    # Messages

    def take(self, page, message):
        t, n = message["t"], message.get("n")
        try:
            if t in AS_IN_A_CLUB:
                self._must_be_possible(page, t)
                return self._live.take_in_a_club(page, message)
            if t == "hello":
                self._hello(page, message)
            elif t == "join_now":
                self._join_now(page, message.get("code"))
            elif t == "come_along":
                return page.tell("ok", n=n, link=self._live.club_shelf.come_along(page, message.get("club")))
            elif t in ("ask_clubs", "hear_shelf"):
                answer = self._live.club_shelf.asked(page, message)
                return page.tell(**answer, n=n)
            elif t in ("ended", "enough", "leave"):
                self._must_be_in(page)
                getattr(self, f"_{t}")(page)
            else:
                raise Refused("not in an evening")
            answer = {"t": "ok"}
        except Refused as no:
            answer = {"t": "sorry", **({"why": no.why} if isinstance(no, NotNow) else {})}
        except sqlite3.Error as problem:
            log.error("%s of an evening could not be written: %s", t, type(problem).__name__)
            answer = {"t": "sorry"}
        if t not in WITHOUT_ANSWER:
            page.tell(**answer, n=n)

    def _must_be_in(self, page):
        if page.person is None:
            raise Refused("in no evening")

    def _must_be_possible(self, page, t):
        """In an evening nobody goes from the talk back to the book, and no call is open before the talk is."""
        if t == "go_on" and (page.person is None or self._store.person(page.person).place != "paused"):
            raise Refused("the book does not stand still")
        if t == "pass" and (page.club is None or not self._moves.is_open(page.club)):
            raise Refused("no talk is open")
        if t == "stir" and page.club in self._pressed:
            self._pressed[page.club] = self._live.clock()

    # Whose page it is, and her way in

    def _hello(self, page, message):
        secret, word, fresh = message.get("secret"), message.get("page"), message.get("fresh") is True
        if not is_word(word):
            raise Refused("a hello without a page")
        self._live.let_go(page)
        her = self._store.reader_of(secret) if is_word(secret) else None
        page.word, page.her = word, her and her.id
        visit = her and self._where_she_is(her.id, word, fresh)
        if not visit:
            return self._tell_visit(page)
        if not fresh and visit.page not in (None, word):
            page.tell("replaced")
            raise Refused("a newer page is hers")
        self._live.moves.arrive(visit.id, word, fresh)
        self._is_hers(page, visit.id)

    def _where_she_is(self, her, word, fresh):
        """The visit's row if she is in her evening, or None for the first screen. A page that has only lost its line finds the night's end again too."""
        club = self._evenings.open_of(her)
        if club is None and not fresh:
            club = next((one for one in reversed(self._store.evenings()) if one.made_by == her), None)
            if club is not None and self._evenings.visitor(club.id).page != word:
                return None
        visit = club and self._evenings.visitor(club.id)
        return visit if visit and visit.place != "door" else None

    def _is_hers(self, page, visitor, secret=None):
        """This page is hers from now on, and an older one is told."""
        person = self._store.person(visitor)
        if person.club in self._pressed:
            self._pressed[person.club] = self._live.clock()
        self._live.rest.stirred(person)
        if page.person == visitor:
            return self._live.tell_club(person.club, page)
        self._live.make_theirs(page, person.club, visitor, page.word, secret)

    def _join_now(self, page, code):
        if page.word is None:
            raise Refused("no hello yet")
        club = page.her and self._evenings.open_of(page.her)
        if club:
            visitor = self._evenings.visitor(club.id).id
            self._moves.back_in(visitor, page.word)
            return self._is_hers(page, visitor)
        if page.person is not None:
            raise Refused("this one is over: the first screen comes before the next")
        try:
            page.her, secret, club, visitor = self._evenings.begin(page.her, code, page.word, self._addresses.mark(page.address))
        except NotNow:
            raise NotNow(NONE_NOW) from None  # whichever of the reasons it is
        log.info("evening %s has begun", club)
        self._is_hers(page, visitor, secret)

    def _tell_visit(self, page):
        """The first screen: whether hers is open, and whether one can be begun."""
        her = page.her and self._store.person(page.her)
        is_open = bool(her) and self._evenings.open_of(her.id) is not None
        over = not is_open and not self._evenings.can_begin(her and her.id, self._addresses.mark(page.address))
        offered = self._live.moves.offered
        languages = offered.at_the_shelf_of_clubs()
        page.tell("visit", languages=languages, you=her and {"language": offered.spoken(her.language, languages)}, open=is_open, over=over, **self._live.starting.told(her), shelf=self._live.club_shelf.visited(page, her))

    # From the last line to the end

    def _ended(self, page):
        """The talk opens; or, where a top was reached while the book was read, the evening is over."""
        club = self._store.club(page.club)
        if self._live.minutes.are_over(club.id) or self._live.is_spent(club):
            self._moves.over_without_a_talk(page.person)
            log.info("evening %s is over without a talk", club.id)
            return self._live.tell_club(club.id, page)
        self._moves.talk_opens(page.person)
        self._live.rest.stirred(self._store.person(page.person))
        self._watch(club.id)
        self._live.tell_club(club.id, page)

    def _enough(self, page):
        if not self._moves.is_open(page.club):
            raise Refused("no talk is open")
        self._is_over(page.club, "one_left")

    def _leave(self, page):
        """To the first screen. The talk is over with it; from before the talk the evening stays open."""
        club, person, her, word = page.club, page.person, page.her, page.word
        self._live.let_go(page)  # before anything changes: it is not to be shown the night's end on its way
        page.her, page.word = her, word
        if self._moves.is_open(club):
            self._is_over(club, "one_left")
        elif self._store.person(person).place != "ended":
            self._live.moves.leave(person)
            self._live.tell_club(club)
        self._tell_visit(page)

    def _is_over(self, club, why):
        """By whichever road: once, and then the call is closed."""
        self._forget(club)
        if self._moves.over(club, why):
            log.info("evening %s is over: %s", club, why)
            self._ask_livekit(self._close_the_call, club, None)
        self._live.tell_club(club)

    async def _close_the_call(self, link, _):
        await self._live.calls.close_club_room(link)

    # The clock of an open talk

    def _watch(self, club):
        self._pressed[club] = self._live.clock()
        self._timers[club] = self._later(self._live.times.look_at_store, self._look, club)

    def _forget(self, club):
        for about in (self._pressed, self._spent):
            about.pop(club, None)
        if club in self._timers:
            self._timers.pop(club).cancel()

    def _look(self, club):
        if not self._moves.is_open(club):
            return self._forget(club)
        if why := self._why_it_ends(club):
            return self._is_over(club, why)
        self._timers[club] = self._later(self._live.times.look_at_store, self._look, club)

    def _why_it_ends(self, club):
        """Why the talk ends now, or None. A turn of the three is written down like a word. What Svaram has begun to say when the rupees end is still heard."""
        times, now, talk = self._live.times, self._live.clock(), self._live.moves.discussions.open_of(club)
        if self._live.minutes.are_over(club) or now - talk.opened_at >= times.longest_talk:
            return AT_A_TOP
        if self._live.is_spent(self._store.club(club)) and now - self._spent.setdefault(club, now) >= times.evening_last_words:
            return AT_A_TOP
        life = max(talk.opened_at, talk.heard_at or 0, self._pressed.get(club, 0))
        return "quiet" if now - life >= times.evening_quiet else None
