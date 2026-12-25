"""The club as it happens: which pages are open, whose they are, and telling each of them after every change.

Everything here runs in one go, without waiting for anybody: a change is written, then put into the line of what each
page is to be sent. A page that is slow to read, or a LiveKit that does not answer, holds nobody up.
"""

import asyncio
import logging
import math
import secrets
import sqlite3
from dataclasses import dataclass

from server.addresses import Addresses
from server.allowance import Allowance
from server.alone import AloneMoves, NotNow
from server.club_page import ClubPage
from server.discussion_live import Talks
from server.evenings import Evenings
from server.her_call import HerCalls
from server.messages import CARD_MOVES, DISCUSSION_MOVES, DOOR_MOVES, MOVES, MOVES_ALONE, WITHOUT_ANSWER, is_word, understood
from server.minutes import Minutes
from server.moves import READING_PLACES, Full, Refused
from server.open_evening import OpenEvening
from server.pages import CLUB, EVENING, OWN, Page, make_theirs
from server.readers import Readers
from server.rest import Rest
from server.rooms import Rooms
from server.settings import club_room
from server.smaran import telling
from server.smaran.cards import NONE
from server.starting import Starting
from server.state import state_for, without_time
from worker.spending import of_a_talk

log = logging.getLogger("server")  # numbers of clubs and people, never a name, a link, a secret or a token

TRY_AGAIN = 1.0  # seconds until a change that could not be written is tried once more
PRESSES = MOVES | DISCUSSION_MOVES


@dataclass(frozen=True)
class Times:
    """All in seconds."""

    count: float = 5.0  # from the press on "Start the story" to the first line
    leaves_room: float = 30.0  # without an open page; a page whose line died needs up to 25 to notice it
    left_out: float = 120.0  # without an open page, while the book is theirs
    heartbeat: float = 10.0  # how often an open connection is tried, and the longest that the server says nothing
    rest: float = 360.0  # without a press, until a call that nobody uses is closed; a page lets it go after 300
    look_again: float = 60.0  # while somebody's open microphone holds it; and how often the minutes of all calls are counted
    longest_talk: float = 3600.0  # without a press, in the club's room, whoever speaks
    longest_question: float = 1800.0  # the same in somebody's own room
    after_microphone: float = 60.0  # the longest that the call of somebody who reads alone stays open without a microphone
    look_at_store: float = 0.5  # how often the server looks whether the worker has written something
    invitation: float = 30.0  # to a discussion
    nobody_came: float = 120.0  # from the ask, until a discussion ends to which nobody else has come
    says_why: float = 120.0  # how long the room is told why its discussion has ended
    evening_quiet: float = 90.0  # in the talk of an open evening, without a word, a press or a turn of the three, until it is over
    evening_last_words: float = 10.0  # its rupees are used up: so long what Svaram has begun to say is still heard


class Live:
    def __init__(self, store, moves, cards, calls, clock, times, limits, written):
        self.store, self.moves, self.cards, self.calls, self.clock, self.times = store, moves, cards, calls, clock, times
        self.languages = {"ready": moves.ready, "not_yet": moves.not_yet}
        self.silent_in = limits.only_when_asked()
        self.pages = set()
        self.page_of = {}  # person: their one page
        self.left_out = set()  # people without a page for so long that nobody is shown them
        self.absent = {}  # person: the timers of their absence
        self.gone = set()  # people without a page for so long that they were taken from the room
        self.counts = {}  # club: the timer of its count
        self.errands = set()  # what is being asked of LiveKit
        self.talks = Talks(moves, clock, times, self._later, self.tell_club, self._send_svaram)
        self.rest = Rest(calls, lambda club: store.club(club).link, self.talks, self._since_words, times)
        allowance, rooms = Allowance(store, clock, limits), Rooms(store, clock)
        self.minutes = Minutes(store, calls, clock, times.look_again, allowance, rooms, self._may_be_open)
        self.her_calls = HerCalls(calls, lambda person: store.home_of(person).link, self._since_words, times)
        addresses = Addresses(store, clock)
        self.alone = Readers(
            store=store, moves=AloneMoves(store, moves.night, clock), cards=cards, calls=calls, her_calls=self.her_calls, rooms=rooms,
            allowance=allowance, addresses=addresses, written=written, ask_livekit=self._ask_livekit,
            comes_by=self.comes_by,
        )
        evenings = Evenings(store, moves.night, clock, times.count, cards, allowance, written.a_visit_is_left)
        self.open_evening = OpenEvening(self, evenings, addresses, self._later, self._ask_livekit)
        self.starting, self.club_page = Starting(self, addresses), ClubPage(self)
        self.stirs = {}  # club: a word that changes when somebody in its room stirs
        self.stopped = False

    # The server's own beginning and end

    def start(self):
        """Reads back what the store holds: counts and discussions go on or end, and nobody has a page open yet."""
        for club in self.store.clubs():
            for person in self.store.people(club.id):
                if person.place != "door" and not person.own_road:
                    self._watch_absence(person.id)
                    self.rest.stirred(person)
            self._keep_time(club)
            self.talks.start(club.id)
        self.alone.start()
        self.open_evening.start()
        self.watch = asyncio.get_running_loop().create_task(self._watch_store())
        self.counting = asyncio.get_running_loop().create_task(self.minutes.watch(self._calls_were_looked_at))

    def stop(self):
        """Closes every page and every timer. Nothing changes in the store: a stopped server is nobody's leaving."""
        self.stopped = True
        for timer in [*self.counts.values(), *(timer for timers in self.absent.values() for timer in timers)]:
            timer.cancel()
        for errand in self.errands:
            errand.cancel()
        self.rest.stop()
        self.her_calls.stop()
        self.talks.stop()
        self.open_evening.stop()
        self.watch.cancel()
        self.counting.cancel()
        for page in self.pages:
            page.out.put_nowait(None)

    # Connections

    def opened(self, address=None):
        page = Page(address)
        self.pages.add(page)
        return page

    def closed(self, page):
        self.pages.discard(page)
        self._whoever_it_was_lets_go(page)

    def _whoever_it_was_lets_go(self, page):
        (self.alone.let_go if page.road == OWN else self.let_go)(page)

    def take(self, page, text):
        """One message of a page's."""
        message = understood(text)
        if message is None:
            return
        if message["t"] == "hello" and page.road != (road := _road(message)):
            self._whoever_it_was_lets_go(page)
            page.road = road
        if page.road == EVENING and message["t"] == "start_club":
            return self._start_a_club(page, message)
        {OWN: self.alone.take, EVENING: self.open_evening.take, CLUB: self.take_in_a_club}[page.road](page, message)
        if page.road == OWN and message["t"] in MOVES_ALONE and page.person is not None:
            self._now(self._tell_her_club, page.person)

    def _tell_her_club(self, person):
        """She reads at `/`: how far she has come shows on the page of the club she is in, if she is in one."""
        club = self.store.club(self.store.person(person).club)
        if not club.alone:
            self.tell_club(club.id)

    def _start_a_club(self, page, message):
        try:
            self.starting.start(page, message)
            page.tell("ok", n=message["n"])
        except Refused as no:
            page.tell("sorry", n=message["n"], **({"why": no.why} if isinstance(no, NotNow) else {}))
        except sqlite3.Error as problem:
            log.error("a club could not be written: %s", type(problem).__name__)
            page.tell("sorry", n=message["n"])

    def take_in_a_club(self, page, message):
        """One message of a page whose person is in a club, or in an evening."""
        t, n = message["t"], message.get("n")
        try:
            if t == "hello":
                self._hello(page, message)
            elif t == "pass":
                return self._pass(page, message)
            elif t == "here":
                pass  # the answer is all she wants to know
            elif t == "stir":
                return self._stir(page)
            elif t in CARD_MOVES:
                self._card(page, t, message)
            elif t in PRESSES:
                self._move(page, t, [message.get(name) for name in PRESSES[t]])
            elif t in DOOR_MOVES:
                self._at_the_door(page, t, message)
            else:
                raise Refused("only for whoever reads alone")
            answer, why = "ok", {}
        except Full:
            page.tell("full")
            answer, why = "sorry", {}
        except NotNow as no:
            answer, why = "sorry", {"why": no.why}
        except Refused:
            answer, why = "sorry", {}
        except sqlite3.Error as problem:
            log.error("%s of person %s could not be written: %s", t, page.person, type(problem).__name__)
            answer, why = "sorry", {}
        if n is not None and t not in WITHOUT_ANSWER:
            page.tell(answer, n=n, **why)

    # Whose page it is

    def _hello(self, page, message):
        link, word, fresh = message.get("link"), message.get("page"), message.get("fresh") is True
        if not is_word(link) or not is_word(word):
            raise Refused("a hello without a link or a page")
        self.let_go(page)
        club = self.store.club_of(link)
        if club is None:
            page.tell("no_club")
            raise Refused("no such club")
        person, new_browser = self._who(club, message)
        if person is None:
            page.club, page.word = club.id, word
            return self.tell_club(club.id, page)
        if not fresh and person.page not in (None, word):
            page.tell("replaced")
            raise Refused("a newer page is theirs")
        self.comes_by(CLUB, person.id)
        secret = self.moves.arrive(person.id, word, fresh, new_browser)
        self.cards.look(person.id)
        self.cards.ask_again(person.id, lambda: self._cards_came(person.id))
        if fresh:
            self._stirred(self.store.person(person.id))
        self.make_theirs(page, club.id, person.id, word, secret)

    def _who(self, club, message):
        """The person whose secret this is, and whether their browser still needs a secret of its own."""
        secret, key = message.get("secret"), message.get("inviter")
        known = self.store.person_of(club.id, secret) if is_word(secret) else None
        inviter = self.store.inviter_of(club.id, key) if is_word(key) else None
        if inviter is None:
            return known, False
        return inviter, known is None or known.id != inviter.id

    def comes_by(self, road, person):
        """They have opened a page by this road. They are one person with one page: one of the other road is theirs no more. Its call ends, and who comes
        from the club to their own book is gone from there."""
        before = self.store.person(person)
        older = (self.page_of if road == OWN else self.alone.page_of).pop(person, None)
        if older is not None:
            older.tell("replaced")
            older.free()
        if road == CLUB:
            return self.her_calls.close(person)
        self._end_absence(person)
        if self.store.club(before.club).alone or before.own_road:
            return
        self._later(0.0, self.gone_home, (person, before.club, before.place))

    def is_nobodys(self, before):
        """No browser has this name any more. `before`: the row as it was. Whatever page was theirs, on either road, is nobody's, and no call of theirs is open."""
        for page_of in (self.page_of, self.alone.page_of):
            older = page_of.pop(before.id, None)
            if older is not None:
                older.tell("replaced")
                older.free()
        self._end_absence(before.id)
        self.her_calls.close(before.id)
        self._later(0.0, self.gone_home, (before.id, before.club, before.place))

    def gone_home(self, who):
        """After the change that took them there: the others are told, and no call of the club's is open for them."""
        person, club, place = who
        if place == "room":
            self._ask_livekit(self.calls.put_out, club, person)
        if place in READING_PLACES:
            self._ask_livekit(self.calls.close_own_room, club, person)
        self.moves.has_gone_home(club)
        self.tell_club(club)

    def make_theirs(self, page, club, person, word, secret):
        make_theirs(self.page_of, page, person, word)
        page.club = club
        self._end_absence(person)
        if secret is not None:
            page.tell("who", secret=secret)
        self.tell_club(club, page)
        if self.store.person(person).place == "room":
            self.talks.call_svaram(club)

    def let_go(self, page):
        """The page is closed, or says hello anew: until it does, its person has no page."""
        person = page.person
        page.free()
        if person is not None and self.page_of.get(person) is page:
            del self.page_of[person]
            self._watch_absence(person)

    # Moves

    def _move(self, page, t, what):
        if page.club is None:
            raise Refused("no hello yet")
        if page.person is None:
            if t != "language":
                raise Refused("nobody yet")
            person, secret = self.moves.new_person(self.store.club(page.club), *what, page.word)
            log.info("club %s: person %s is new", page.club, person)
            return self.make_theirs(page, page.club, person, page.word, secret)
        before = self.store.person(page.person)
        if t == "discuss":
            if self.minutes.are_over(page.club):
                raise Refused("the calls have had their most of the day")
            what = (*what, self.have_a_page())
        getattr(self.moves, t)(page.person, *what)
        self.cards.reached(before, page.person)
        if t == "leave":
            telling.forget(page)
        if t == "come_in":
            self.club_page.came_in(page.person)
        after = self.store.person(page.person)
        if before.place != after.place:
            log.info("club %s: person %s: %s", page.club, page.person, after.place)
        if t != "at" or before.line != after.line:
            self._stirred(after)
        if t in ("ask", "go_on"):  # Svaram may have gone home in a long pause
            self._ask_livekit(self.calls.send_worker, page.club, page.person)
        if t == "call_svaram":
            self.talks.call_svaram(page.club)
        if before.place == "room" and after.place != "room":
            self._ask_livekit(self.calls.put_out, page.club, page.person)
        if before.place in READING_PLACES and after.place not in READING_PLACES:
            self._ask_livekit(self.calls.close_own_room, page.club, page.person)
        self.tell_club(page.club, page)

    def _at_the_door(self, page, t, message):
        """Who a browser is, and what only she who started the club can change."""
        if page.club is None:
            raise Refused("no hello yet")
        if t == "be":
            return self.starting.be(page, message)
        if page.person is None:
            raise Refused("nobody yet")
        getattr(self.club_page, t)(page, *[message.get(name) for name in DOOR_MOVES[t]])
        self.tell_club(page.club, page)

    def _card(self, page, t, message):
        telling.press(self.cards, page, t, message)
        self.tell_club(page.club, page)

    def _cards_came(self, person):
        """A question of theirs has been asked again: what came of it shows on their own page alone."""
        page = self.page_of.get(person)
        if page is not None:
            self.cards.look(person)
            telling.tell(self.cards, page)
            self.tell_club(page.club)

    def _stir(self, page):
        """A press that only her page carries out: "Talk", or the answer once more."""
        if page.person is not None:
            self._stirred(self.store.person(page.person))
            self.tell_club(page.club)

    def _stirred(self, person):
        """The call of their place stays open, or may be entered again; in the club's room by everybody who is there."""
        self.rest.stirred(person)
        if person.place == "room":
            self.stirs[person.club] = secrets.token_hex(4)

    def _since_words(self, person):
        """How many seconds ago Svaram heard words of theirs in private."""
        return self.clock() - (self.store.heard_at(person) or -math.inf)

    def _may_be_open(self, club, person):
        """Whether anybody may be in the own room of this person now, or in the club's for None."""
        if person is None and not self.club_page.may_be_open(club):
            return False
        return self.rest.may_be_open(club, person) or self.her_calls.may_be_open(person)

    def _may_call(self, person):
        return self.rest.is_awake(person) and not self.minutes.are_over(person.club)

    def _pass(self, page, message):
        """A pass for the call: for the one who asks, and for the one room of their place."""
        person = None if page.person is None else self.store.person(page.person)
        place = person.place if person else "door"
        room = "club" if place == "room" else "own" if place in READING_PLACES else None
        alone_there = room == "club" and not self.club_page.may_call(person.id)
        if room is None or message.get("room") != room or not self._may_call(person) or alone_there:
            return page.tell("sorry", n=message["n"])
        link = self.store.club(page.club).link
        name, token = self.calls.make_pass(link, person.id, own=room == "own")
        page.tell("pass", n=message["n"], room=room, name=name, url=self.calls.url, token=token)

    # Telling

    def tell_club(self, club, pressed=None):
        """Every page of the club on which something has changed, and in any case the one that pressed. The others
        get nothing when nothing shows: even an empty word would be a sign that somebody has done something."""
        self.talks.follow(club)
        club, people, now = self.store.club(club), self.store.people(club), self.clock()
        enough, spent = self.minutes.are_over(club.id), self.is_spent(club)
        self._keep_time(club)
        here = self.have_a_page()
        for page in [page for page in self.pages if page.club == club.id]:
            ask = self.store.newest_ask(page.person) if page.person else None
            stirred = self.stirs.get(club.id)
            cards = self.cards.summary(page.person) if page.person else NONE
            talk = self.talks.shown(people, page.person, here, enough)
            state = state_for(
                club, people, page.person, self.left_out, self.languages, ask and ask.number, stirred, talk, enough, cards,
                self.silent_in, spent, now,
            )
            if club.kind == "evening":
                state |= self.open_evening.shown(club, people, page.person, state)
            else:
                state |= self._at_its_door(club, people, state["you"], here)
            shows = without_time(state)
            if page is pressed or shows != page.shows:
                page.shows = shows
                page.tell(**state)

    def _at_its_door(self, club, people, you, here):
        """`door` and `page` of `MESSAGES.md`."""
        person = you and next(one for one in people if one.id == you["id"])
        return {
            "door": None if you else self.starting.door(club, people),
            "page": self.club_page.shown(club, people, person, here) if you and you["place"] == "door" else None,
        }

    def is_spent(self, club):
        """Whether Svaram's rupees for the talks of this club, or of this evening, are used up."""
        return self.alone.written.over(of_a_talk(club_room(club.link), club.kind == "evening")) is not None

    async def _watch_store(self):
        """The worker does not call the server: it writes, and what it has written may show on a page."""
        seen = self.store.written_by_others()
        while True:
            await asyncio.sleep(self.times.look_at_store)
            try:
                written = self.store.written_by_others()
                if written != seen:
                    seen = written
                    self._tell_everybody()
            except sqlite3.Error as problem:
                log.error("the store could not be looked at: %s", type(problem).__name__)

    def _calls_were_looked_at(self):
        """About once a minute. A club that has had its most of the day has no call left in which a discussion could go on."""
        for club in self.store.clubs():
            if club.kind != "evening" and self.minutes.are_over(club.id):  # an evening is over as a whole: open_evening.py
                self.moves.end_discussion(club.id, "too_long")
        self.moves.see(self.page_of)
        for person in self.page_of:  # a day may have turned
            self.cards.look(person)
        self._tell_everybody()
        self.alone.looked_at()
        self.open_evening.looked_at({page.club for page in self.pages})

    def _tell_everybody(self):
        for page in self.pages:
            telling.tell(self.cards, page)
        for club in {page.club for page in self.pages if page.club is not None}:
            self.tell_club(club)

    # The count

    def _keep_time(self, club):
        timer = self.counts.pop(club.id, None)
        if timer is not None:
            timer.cancel()
        if club.count_ends is not None and not self.stopped:
            self.counts[club.id] = self._later(club.count_ends - self.clock(), self._count_over, club.id)

    def _count_over(self, club):
        taken = self.moves.end_count(club)
        for person in taken:
            self.rest.stirred(self.store.person(person))
            self._ask_livekit(self.calls.put_out, club, person)
            self._ask_livekit(self.calls.send_worker, club, person)
        if taken:
            log.info("club %s: the count has ended with %s people", club, len(taken))
        self.tell_club(club)

    # People without a page

    def have_a_page(self):
        """Also whoever has lost their line only for a moment."""
        return {*self.page_of, *(self.absent.keys() - self.gone)}

    def _watch_absence(self, person):
        if not self.stopped:
            self.absent[person] = [
                self._later(self.times.leaves_room, self._go_away, person),
                self._later(self.times.left_out, self._leave_out, person),
            ]

    def _end_absence(self, person):
        self.left_out.discard(person)
        self.gone.discard(person)
        for timer in self.absent.pop(person, []):
            timer.cancel()

    def _go_away(self, person):
        before = self.store.person(person)
        if before is None:
            return  # an evening of an earlier day, which is deleted
        self.open_evening.gone(before)
        self.moves.go_away(person)
        self.gone.add(person)
        if before.place == "room":
            self._ask_livekit(self.calls.put_out, before.club, person)
        self.tell_club(before.club)

    def _leave_out(self, person):
        self.left_out.add(person)
        if left := self.store.person(person):
            self.tell_club(left.club)

    # What takes its time

    def _later(self, seconds, do, about):
        return asyncio.get_running_loop().call_later(max(0.0, seconds), self._now, do, about)

    def _now(self, do, about):
        """What a timer does. What cannot be written now is tried again: nobody presses for it a second time."""
        try:
            do(about)
        except sqlite3.Error as problem:
            log.error("%s %s could not be written: %s", do.__name__.strip("_"), about, type(problem).__name__)
            if not self.stopped:
                self._later(TRY_AGAIN, do, about)

    def _send_svaram(self, club, discussion):
        self._ask_livekit(self.calls.send_to_discussion, club, discussion)

    def _ask_livekit(self, what, club, about):
        """`about`: the number of a person, or of a discussion."""
        if what in (self.calls.send_worker, self.calls.send_to_discussion) and self.minutes.are_over(club):
            return  # Svaram would open a room in which nobody may be
        if what == self.calls.send_worker and self.store.club(club).kind == "evening":
            return  # nobody asks alone there, and before its talk no call is open
        errand = asyncio.get_running_loop().create_task(self._errand(what, club, about))
        self.errands.add(errand)
        errand.add_done_callback(self.errands.discard)

    async def _errand(self, what, club, about):
        try:
            await what(self.store.club(club).link, about)
        except Exception as problem:  # whatever it is, the book goes on; only its kind may stand in a log
            log.warning("%s for %s of club %s: %s", what.__name__, about, club, type(problem).__name__)


def _road(message):
    """From which address a hello comes."""
    return OWN if message.get("alone") is True else EVENING if message.get("evening") is True else CLUB
