"""The screens of a club that has come to Night Two: the room that is in it, or in Night One for somebody's sake, the count, the book, its end. As `page_together_screens.py`.

    PICTURES=1 python -m tests.page_together_night_screens <folder> [a part of a name, or =name ...]
"""

import sys
from pathlib import Path

from tests.page_cards_server import NIGHT, NIGHT_TWO
from tests.page_together_browser import TogetherServer, friend, friends
from tests.page_together_screens import TALK, YOU, _dark, _tap, pictures

ME = 2
A_LITTLE = 3  # lines


def _ends(club):
    """(Night One's last line, Night Two's first, Night Two's last)"""
    one, two = club.book.nights
    return one.last, two.first, two.last


def _room(club, code, many, *, new=False, far=None):
    """So many in the room, who have finished Night One; `new`: but for the one who came last. `far`: how far they have come."""
    club.be(code, "room", YOU).people = friends(many - 1)
    everybody = [ME, *(one["id"] for one in club.people)]
    club.has_reached(far or _ends(club)[0], *(everybody[:-1] if new else everybody))


# ---- the room is in Night Two


def next_two(club, code):
    _room(club, code, 2)


def next_alone(club, code):
    _room(club, code, 1)


def next_four(club, code):
    _room(club, code, 4)
    club.all_here = True


def next_eight(club, code):
    _room(club, code, 8)


def next_twelve(club, code):
    _room(club, code, 12)
    club.all_here = True


def next_twelve_talked_enough(club, code):
    next_twelve(club, code)
    club.enough = True


def next_in_the_middle(club, code):
    """After "Stop and talk" in Night Two."""
    _room(club, code, 2, far=_ends(club)[1] + A_LITTLE)
    club.you |= {"line": _ends(club)[1] + A_LITTLE, "in_book": True}
    club.may_discuss = True


def next_no_connection(club, code):
    next_four(club, code)
    return lambda page: _dark(club, page)


# ---- and in Night One, because somebody has not finished it


def waits_two(club, code):
    _room(club, code, 2, new=True)


def waits_four(club, code):
    _room(club, code, 4, new=True)
    club.all_here = True


def waits_eight(club, code):
    _room(club, code, 8, new=True)


def waits_nine(club, code):
    _room(club, code, 9, new=True)


def waits_twelve(club, code):
    _room(club, code, 12, new=True)
    club.all_here = True


def waits_twelve_after_a_talk(club, code):
    waits_twelve(club, code)
    club.over, club.may_discuss = "too_long", True


def waits_four_after_a_talk(club, code):
    waits_four(club, code)
    club.over, club.may_discuss = "too_long", True


def waits_twelve_talked_enough(club, code):
    waits_twelve(club, code)
    club.enough = True


def waits_twelve_does_not_work(club, code):
    waits_twelve(club, code)
    club.refused.add("start")
    return lambda page: (_tap(page, "start"), page.wait_for_selector(".notice:not(:empty)"))


def waits_two_and_who_is_new(club, code):
    """The one for whose sake it is: nothing is said to them."""
    club.be(code, "room", YOU).people = friends(1)
    club.has_reached(_ends(club)[0], 1)


# ---- the count


def next_counting_two(club, code):
    next_two(club, code)
    club.count = {"by": 1, "left_ms": 2900}


def next_counting_twelve(club, code):
    next_twelve(club, code)
    club.count = {"by": ME, "left_ms": 2900}


def waits_counting_two(club, code):
    waits_two(club, code)
    club.count = {"by": 1, "left_ms": 2900}


def waits_counting_twelve(club, code):
    waits_twelve(club, code)
    club.count = {"by": ME, "left_ms": 2900}


# ---- the book


def _reads(club, code, *others, away=A_LITTLE, place="reading"):
    """This reader so many lines into Night Two, and the others wherever they are."""
    last, first, _ = _ends(club)
    club.be(code, "paused", YOU, line=first + away).people = list(others)
    club.has_reached(last, ME, *(one["id"] for one in others))
    club.may_discuss = bool(others)
    return (lambda page: (_tap(page, "go_on"), page.wait_for_timeout(200))) if place == "reading" else None


def _all_over(club):
    """Rajesh is further on in Night Two, Nikhil at its end, Meera still in Night One."""
    last, first, end = _ends(club)
    return [friend(0, "reading", first + 9), friend(2, "ended", end), friend(3, "reading", last - 8)]


def book_in_two(club, code):
    return _reads(club, code, *_all_over(club))


def book_in_two_alone(club, code):
    return _reads(club, code)


def stopped_in_two(club, code):
    _reads(club, code, *_all_over(club))


def book_in_two_with_an_invitation(club, code):
    go = book_in_two(club, code)
    talk = {**TALK, "line": _ends(club)[1] + 9}
    return lambda page: (go(page), club.tell_state(discussion=talk), page.wait_for_selector('button[data-press="join"]'))


def book_in_one_beside_two(club, code):
    """This reader is in Night One, and the others are in Night Two."""
    _, first, end = _ends(club)
    club.be(code, "paused", YOU, line=club.book.nights[0].first + 20).people = [friend(0, "reading", first + 9), friend(2, "ended", end)]
    club.may_discuss = True
    return lambda page: (_tap(page, "go_on"), page.wait_for_timeout(200))


# ---- its end


def the_end_of_two(club, code):
    end = _ends(club)[2]
    club.be(code, "ended", YOU, line=end).people = friends(3, "ended", end)
    club.hold(*NIGHT, due=1).hold(*NIGHT_TWO, new=True)


def the_end_of_two_alone(club, code):
    club.be(code, "ended", YOU, line=_ends(club)[2])


SCREENS = {
    name: value
    for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and value.__code__.co_varnames[:2] == ("club", "code") and not name.startswith("_")
}

if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:], SCREENS, TogetherServer)
