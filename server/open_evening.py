"""The open evening as it happens: the page of `/club`, from "Join now" to the night's end. `MESSAGES.md`, "The open evening". When one can be begun, how it is made and
deleted: `evenings.py`. Everything that an evening has in common with a club is done by `live.py`: the count, the book, the call, the talk.
"""

import logging
import sqlite3

from server.alone import NotNow
from server.messages import WITHOUT_ANSWER, is_word
from server.moves import Refused

log = logging.getLogger("server")


class OpenEvening:
    """`live`: the `Live` that this belongs to. `evenings`: a `server.evenings.Evenings`. `addresses`: whence a page comes."""

    def __init__(self, live, evenings, addresses):
        self._live, self._store, self._evenings, self._addresses = live, live.store, evenings, addresses

    def start(self):
        """The server has just started: nobody has a page open yet."""
        self._evenings.forget_earlier()

    def looked_at(self, in_use):
        """About once a minute. `in_use`: the clubs in which a page is open."""
        self._evenings.forget_earlier(in_use)

    def gone(self, person):
        """No page of theirs has been open for a while; they may be somebody of a club."""

    def shown(self, club, people, person, state):
        """What stands in the visitor's `state` beside what a club's says. The three are where the visitor is."""
        you, three = state["you"], [one for one in people if one.played]
        there = [
            {"id": one.id, "name": one.name, "language": one.language, "colour": one.colour, "inviter": False, "place": you["place"],
             "line": you["line"], "played": one.played}
            for one in three
        ] if you and you["place"] != "door" else []  # fmt: skip
        return {"people": there, "evening": {"turn": club.turn, "why": None}}

    # Messages

    def take(self, page, message):
        t, n = message["t"], message.get("n")
        try:
            if t == "hello":
                self._hello(page, message)
            elif t == "join_now":
                self._join_now(page, message.get("code"))
            else:
                return self._live.take_in_a_club(page, message)
            answer = {"t": "ok"}
        except Refused as no:
            answer = {"t": "sorry", **({"why": no.why} if isinstance(no, NotNow) else {})}
        except sqlite3.Error as problem:
            log.error("%s of an evening could not be written: %s", t, type(problem).__name__)
            answer = {"t": "sorry"}
        if t not in WITHOUT_ANSWER:
            page.tell(**answer, n=n)

    def _hello(self, page, message):
        raise Refused("not yet")

    def _join_now(self, page, code):
        raise Refused("not yet")
