"""Every screen of the club's page and of the talk of those who read apart, and how a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_club_screens <folder> [a part of a name, or =name ...]
"""

import sys
from pathlib import Path

from tests.page_alone_screens import TEXTS
from tests.page_cards_server import NIGHT
from tests.page_server import FIRST
from tests.page_together_browser import NAMES, friend, friends
from tests.page_together_screens import CLUB, LONG_NAME, LONGEST_CLUB, TALK, YOU, _dark, _tap, pictures
from tests.phone import words_in

HOUR = {"meeting": False, "days": 2, "weekday": 6, "of_day": 20, "minute": 0, "left_ms": 169_200_000}
TONIGHT = {**HOUR, "days": 0, "weekday": 4, "left_ms": 5_400_000}
NOW = {**HOUR, "days": 0, "weekday": 4, "meeting": True, "left_ms": 9_000_000}
HERE, WAITS = {"here": True}, {"in": False}
LINE_OF = {"finished": 29, "not_begun": 0, "ahead": 24, "behind": 14, "beside": 20}


def of_the_club(k, far="ahead", name=None, **more):
    """The one who has the figure number k, as `state.page` tells of them."""
    return {
        "id": k + 1, "name": NAMES[k] if name is None else name, "colour": k, "inviter": k == 0, "in": True, "here": False, "far": far, "night": 1, "line": FIRST + LINE_OF[far], **more,
    }  # fmt: skip


FOUR = [of_the_club(0, "finished"), of_the_club(2, "ahead"), of_the_club(3, "not_begun")]
STAGES = ("finished", "not_begun", "ahead", "behind", "beside")
TWELVE = [of_the_club(k, STAGES[k % 5]) for k in (0, *range(2, 12))]


def stands(club, code, people=FOUR, *, mine="begun", hour=HOUR, kind="together", started=False, night=1, begins=None, line=FIRST + 20):
    """At the club's page. `night`, `begins`: the one she is in, and the one she may begin."""
    club.be(code, name="Rajesh" if started else YOU, inviter=started, line=line)
    club.name, club.kind, club.hour = CLUB[code], kind, hour
    if started:
        people = [of_the_club(1, "finished"), *people[1:]]
    club.page = {"people": list(people), "mine": mine, "night": night, "begins": begins}


# Each takes the club and the language, says how things stand, and gives back what is left to do on the page.


def together(club, code):
    stands(club, code, [of_the_club(0, "finished"), of_the_club(2, "behind"), of_the_club(3, "beside")])


def who_started_it(club, code):
    stands(club, code, [*FOUR[:2], of_the_club(3, "not_begun", **WAITS)], started=True)


def together_and_cards(club, code):
    together(club.hold(*NIGHT), code)


def meera_cannot_get_in(club, code):
    who_started_it(club, code)
    return lambda page: _tap(page, "who")


def no_day(club, code):
    stands(club, code, hour=None)


def no_day_who_started_it(club, code):
    stands(club, code, hour=None, started=True)


def meeting_now(club, code):
    stands(club, code, [of_the_club(0, "finished", **HERE), of_the_club(2, **HERE), FOUR[2]], hour=NOW)


def alone_in_it(club, code):
    """Nobody else was ever asked."""
    stands(club, code, [], started=True)
    club.page = {**club.page, "people": [], "mine": "not_begun"}


def with_twelve(club, code):
    stands(club, code, TWELVE)


def with_twelve_who_started_it(club, code):
    stands(club, code, TWELVE, started=True)


def long_names(club, code):
    stands(club, code, [of_the_club(0, name=LONG_NAME), of_the_club(2, "behind", name=""), of_the_club(3, "beside", name=LONG_NAME)], started=False)
    club.name = LONGEST_CLUB[code]


def finished(club, code):
    stands(club, code, mine="finished")


def no_connection(club, code):
    stands(club, code)
    return lambda page: _dark(club, page)


def next_hour(club, code):
    stands(club, code, hour=None, started=True)
    return lambda page: _tap(page, "when")


def letter(club, code):
    stands(club, code, started=True)
    return lambda page: (page.evaluate("() => Object.defineProperty(navigator, 'share', { value: undefined })"), _tap(page, "invite"), page.wait_for_selector(".to-copy"))


def letter_not_copied(club, code):
    go = letter(club, code)
    return lambda page: (page.evaluate("() => Object.defineProperty(navigator, 'clipboard', { value: undefined })"), go(page), _tap(page, "copy"),
                         page.wait_for_selector(".notice:not(:empty)"))  # fmt: skip


def apart(club, code):
    stands(club, code, hour=TONIGHT, kind="apart")


def apart_who_started_it(club, code):
    stands(club, code, hour=TONIGHT, kind="apart", started=True)


def apart_not_begun(club, code):
    stands(club, code, [of_the_club(k, "not_begun") for k in (0, 2, 3)], hour=TONIGHT, kind="apart", mine="not_begun")


def apart_not_begun_who_started_it(club, code):
    stands(club, code, hour=TONIGHT, kind="apart", started=True, mine="not_begun")


def apart_finished(club, code):
    stands(club, code, hour=TONIGHT, kind="apart", mine="finished")


# ---- the room of those who read apart, and their talk


def _in_the_room(club, code, *others, page=apart, **more):
    """By the press on the club's page, as people come there."""
    page(club, code)
    for name, value in more.items():
        setattr(club, name, value)
    return lambda page: (_tap(page, "come_in"), club.tell_state(people=list(others)))


def apart_alone(club, code):
    go = _in_the_room(club, code)
    return lambda page: (go(page), page.wait_for_selector(".not-here"))


def apart_alone_after_a_talk(club, code):
    go = _in_the_room(club, code, friend(0))
    return lambda page: (go(page), page.wait_for_selector(".gather"), club.tell_state(people=[], over="one_left"), page.wait_for_selector(".not-here"))


def apart_alone_again(club, code):
    go = apart_alone_after_a_talk(club, code)
    return lambda page: (go(page), club.tell_state(over=None))


def apart_alone_not_begun(club, code):
    go = _in_the_room(club, code, page=apart_not_begun)
    return lambda page: (go(page), page.wait_for_selector(".not-here"))


def apart_after_a_talk_not_begun(club, code):
    go = _in_the_room(club, code, friend(0), friend(2), page=apart_not_begun, may_discuss=True, over="quiet")
    return lambda page: (go(page), page.wait_for_selector(".gather"))


def apart_before_anybody_has_begun(club, code):
    go = _in_the_room(club, code, friend(0), page=apart_not_begun)
    return lambda page: (go(page), page.wait_for_selector(".gather"))


def apart_after_a_talk(club, code):
    go = _in_the_room(club, code, friend(0), friend(2), may_discuss=True, over="quiet")
    return lambda page: (go(page), page.wait_for_selector(".gather"))


def apart_talked_enough(club, code):
    go = _in_the_room(club, code, friend(0), friend(2), enough=True)
    return lambda page: (go(page), page.wait_for_selector(".gather"))


def _talk(club, code, *then, many=4):
    go = _in_the_room(club, code, *friends(many - 1), discussion={**TALK, "invited_ms": 0})

    def on(page):
        go(page)
        page.wait_for_selector(".talk")
        page.wait_for_function("window.call?.room")
        page.evaluate("ids => ids.forEach((id) => call.join(`p-${id}`))", [one["id"] for one in club.people])
        page.evaluate("call.join('svaram')")
        for what in then:
            what(page)

    return on


def _says(kind, sentences, **more):
    return lambda page: page.evaluate("message => call.svaram(message)", {
        "t": "says", "discussion": TALK["number"], "q": 7, "kind": kind, "text": " ".join(sentences), "sentences": sentences, **more,
    })  # fmt: skip


def apart_talk(club, code):
    return _talk(club, code, lambda page: (_tap(page, "talk"), page.wait_for_selector('button[data-press="stop_talking"]'),
                                           page.evaluate("call.join('p-3', true); call.speak('p-3')")))  # fmt: skip


def apart_talk_of_two(club, code):
    return _talk(club, code, many=2)


def apart_talk_of_twelve(club, code):
    return _talk(club, code, many=12)


def apart_talk_not_that_far(club, code):
    return _talk(club, code, _says("held", [words_in(code)["svaram"]["not_that_far"]]))


def apart_talk_fact(club, code):
    return _talk(club, code, _says("fact", [words_in(code)["svaram"]["this_way"]], line=FIRST + 1, quote=TEXTS[code][1], person=3))


def apart_talk_asking(club, code):
    return _talk(club, code, lambda page: _tap(page, "ask_svaram"))


def apart_talk_no_svaram(club, code):
    return _talk(club, code, lambda page: page.evaluate("number => call.svaram({ t: 'cannot', discussion: number })", TALK["number"]))


def apart_talk_no_connection(club, code):
    return _talk(club, code, lambda page: _dark(club, page))


SCREENS = {
    name: value
    for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and value.__code__.co_varnames[:2] == ("club", "code") and name != "stands" and not name.startswith("_")
}


if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:], SCREENS)
