"""The club's page where there are two nights, and the letters after each: every new state of it, and how a page is brought there. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_club_nights_screens <folder> [a part of a name, or =name ...]
"""

import sys
from pathlib import Path

from tests.page_alone_texts import a_book, a_second
from tests.page_club_screens import HERE, TONIGHT, of_the_club, stands
from tests.page_letters_screens import MOTHER, SHY, TREE, WENT, theirs
from tests.page_letters_server import LettersServer
from tests.page_together_screens import YOU, _tap, pictures

FAR = 5  # lines


def on(k, far, night=1, **more):
    """The dot of each is put on her own bar by `_at`."""
    return of_the_club(k, far, **{"night": night, "language": "kn" if k % 2 else "en", **more})


# Three others as somebody is told of them who has finished Night One, stands in Night Two, or has finished it.
SEEN_FROM_ONE = [on(0, "ahead", 2), on(2, "finished"), on(3, "behind")]
SEEN_FROM_TWO = [on(0, "finished"), on(2, "behind"), on(3, "ahead", 2)]
SEEN_FROM_ITS_END = [on(0, "finished"), on(2, "behind"), on(3, "behind", 2)]
ALL_IN_TWO = [on(0, "ahead", 2), on(2, "finished", 2), on(3, "beside", 2)]
STAGES = (("finished", 1), ("behind", 1), ("not_begun", 1), ("ahead", 2), ("finished", 2))
TWELVE = [on(k, *STAGES[k % 5]) for k in (0, *range(2, 12))]


def _at(club, people, number, line):
    """How the server puts them on the bar of night `number`, in which she stands at `line`."""
    night = club.book.numbered(number)
    ends = {"finished": night.last, "not_begun": night.first, "ahead": line + FAR, "behind": line - FAR, "beside": line}
    lines = [night.first if one["night"] < number else night.last if one["night"] > number else ends[one["far"]] for one in people]
    return [{**one, "line": min(max(place, night.first), night.last)} for one, place in zip(people, lines, strict=True)]


def _started(club):
    """It was she who started it: the first of the others has the place that she has else."""
    club.be(club.you["language"], name="Rajesh", inviter=True, line=club.you["line"])
    first, *others = club.page["people"]
    club.page = {**club.page, "people": [{**first, "id": 2, "name": YOU, "colour": 1, "inviter": False, "language": "kn"}, *others]}


def one_read(club, code, people=SEEN_FROM_ONE, *, kind="apart", started=False):
    """She has finished Night One, and Night Two waits."""
    club.read(a_book(), a_second())
    _reads(club, code, people, kind, started, number=1, line=club.book.numbered(1).last, mine="finished", begins=2)


def in_two(club, code, people=SEEN_FROM_TWO, *, kind="apart", started=False):
    club.read(a_book(), a_second())
    _reads(club, code, people, kind, started, number=2, line=club.book.numbered(2).first + 20, mine="begun")


def two_read(club, code, people=SEEN_FROM_ITS_END, *, kind="apart", started=False):
    club.read(a_book(), a_second())
    _reads(club, code, people, kind, started, number=2, line=club.book.numbered(2).last, mine="finished")


def _reads(club, code, people, kind, started, *, number, line, **more):
    stands(club, code, _at(club, people, number, line), night=number, kind=kind, line=line, hour=None if kind == "letters" else TONIGHT, **more)
    if started:
        _started(club)


# Each takes the club and the language, says how things stand, and gives back what is left to do on the page.

# ---- who meets


def may_begin_two(club, code):
    one_read(club, code)


def may_begin_two_who_started_it(club, code):
    one_read(club, code, started=True)


def reads_night_two(club, code):
    in_two(club, code)


def all_read_night_two(club, code):
    in_two(club, code, ALL_IN_TWO)


def has_finished_night_two(club, code):
    two_read(club, code)


def together_in_two(club, code):
    in_two(club, code, [{**SEEN_FROM_TWO[0], **HERE}, *SEEN_FROM_TWO[1:]], kind="together", started=True)


def with_twelve_in_two(club, code):
    in_two(club, code, TWELVE, kind="together", started=True)


def alone_in_the_room_may_begin(club, code):
    one_read(club, code)
    return lambda page: (_tap(page, "come_in"), page.wait_for_selector(".not-here"))


# ---- who writes


def _write(club, code, night, *who, she=False):
    texts = {0: MOTHER, 1: SHY, 2: SHY, 3: WENT}
    for k in who:
        theirs(club, k, texts.get(k, MOTHER), code, night=night)
    if she:
        club.has(club.you["colour"], TREE[code], code, you=True, name=club.you["name"], night=night)


def they_wait_for_her_words(club, code):
    one_read(club, code, kind="letters")
    _write(club, code, 1, 0, 2)


def they_wait_and_she_started_it(club, code):
    one_read(club, code, kind="letters", started=True)
    _write(club, code, 1, 1, 2)


def she_has_written(club, code):
    one_read(club, code, kind="letters")
    _write(club, code, 1, 0, she=True)


def she_has_written_who_started_it(club, code):
    one_read(club, code, kind="letters", started=True)
    _write(club, code, 1, 1, she=True)


def nobody_waits(club, code):
    """She is the first who has finished Night One."""
    one_read(club, code, [on(0, "behind", 1), on(2, "not_begun", 1)], kind="letters")


def closed_after_two(club, code):
    """Rajesh has finished both. She has written after the one that she has finished."""
    one_read(club, code, [on(0, "finished", 2), *SEEN_FROM_ONE[1:]], kind="letters")
    _write(club, code, 1, 0, 2, she=True)
    _write(club, code, 2, 0)


def closed_after_two_and_they_wait(club, code):
    one_read(club, code, [on(0, "finished", 2), *SEEN_FROM_ONE[1:]], kind="letters")
    _write(club, code, 1, 0)
    _write(club, code, 2, 0)


def reads_two_and_writes(club, code):
    in_two(club, code, kind="letters")
    _write(club, code, 1, 0, she=True)


def reads_two_and_it_is_closed(club, code):
    in_two(club, code, [SEEN_FROM_TWO[0], SEEN_FROM_TWO[1], on(3, "finished", 2)], kind="letters")
    _write(club, code, 1, 0, 3, she=True)
    _write(club, code, 2, 3)


def reads_two_and_nobody_ever_wrote(club, code):
    in_two(club, code, kind="letters", started=True)


def two_read_nobody_has_written(club, code):
    two_read(club, code, kind="letters")
    _write(club, code, 1, 0, 2, she=True)


def two_read_they_have_written(club, code):
    two_read(club, code, [SEEN_FROM_ITS_END[0], on(2, "finished", 2), on(3, "finished", 2)], kind="letters")
    _write(club, code, 1, 0, 2)
    _write(club, code, 2, 2, 3, she=True)


def two_nights_of_twelve(club, code):
    two_read(club, code, TWELVE, kind="letters")
    _write(club, code, 1, 0, *range(2, 12), she=True)
    _write(club, code, 2, 4, 9, she=True)


def two_nights_of_twelve_who_started_it(club, code):
    in_two(club, code, TWELVE, kind="letters", started=True)
    _write(club, code, 1, 1, *range(2, 12), she=True)
    _write(club, code, 2, *range(2, 12))


def two_nights_of_twelve_the_older(club, code):
    """After a move of the finger."""
    two_nights_of_twelve(club, code)
    return lambda page: page.evaluate("() => document.querySelector('.of-nights').scrollTo(1000, 0)")


def the_letters_after_two(club, code):
    two_read_they_have_written(club, code)
    return lambda page: (page.wait_for_timeout(850), page.locator('[data-press=letters][data-value="2"]').click(), page.wait_for_selector(".reading-letters"))


def she_writes_after_two(club, code):
    two_read_nobody_has_written(club, code)
    return lambda page: (_tap(page, "write"), page.wait_for_selector("#letter"), page.wait_for_selector(".read-by:not(:empty)"))


SCREENS = {
    name: value
    for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and value.__code__.co_varnames[:2] == ("club", "code") and not name.startswith("_") and name not in ("one_read", "in_two", "two_read")
}

if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:], SCREENS, LettersServer)
