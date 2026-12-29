"""What one page is told: the whole `state` of its club, or the whole `reader` of somebody who reads alone, as in `MESSAGES.md`."""

from server.doors import may_be_found
from server.hour import hour_told
from server.nights import night_for, place_in, told_in_a_club, told_no_further
from server.ours import word_of
from server.ways import EVENING, way_of


def state_for(club, people, person, left_out, languages, ask, stirred, talk, enough, cards, silent_in, spent, now, book):
    """`person`: the number of who reads it, or None. `left_out`: those who have had no page open for long.
    `ask`: the number of the reader's own newest question press. `stirred`: the word of the last press in the room.
    `talk`: what they are told of a discussion. `enough`: the calls have had their most of the day. `cards`: whether they
    have any, and whether one comes today. `silent_in`: the languages in which Svaram puts nobody right by itself.
    `spent`: Svaram's rupees for this club's talks or for the day are used up. `book`: a `book.reading.Night`, with all nights that are here."""
    you = next((somebody for somebody in people if somebody.id == person and somebody.language), None)
    others = [somebody for somebody in people if somebody.id != person]
    in_room = you is not None and you.place == "room"
    at_door = you is None or you.place == "door"
    night = None if you is None or way_of(club) == EVENING else night_for(book, you, people)
    return {
        "t": "state",
        "languages": languages,
        "club": {"name": club.name, "kind": way_of(club), "hour": hour_told(club.hour, now), "inviter": _inviter(people) if you or not may_be_found(club) else None, "door": club.door, "about": club.about, "ours": word_of(club)},
        "you": you and _you(you, ask, her_line(book, way_of(club), night, you)),
        "inside": any(somebody.place == "room" for somebody in others),
        "people": [] if at_door else [_other(o, night, in_room) for o in others if o.place != "door" and not o.own_road and o.id not in left_out],
        "count": _count(club, now) if in_room else None,
        "stirred": stirred if in_room else None,
        "night": night and told_in_a_club(book, night, you),
        **talk,
        "discussion": talk["discussion"] and {**talk["discussion"], "line": min(talk["discussion"]["line"], told_no_further(book, you))},
        "cards": cards,
        "enough": enough,
        "all_here": in_room and all(one.place == "room" for one in people if one.been or one.inviter or one.named),
        "speaks_up": you is not None and you.language not in silent_in,
        "svaram_spent": spent,
    }


def reader_for(person, book, finished, nights, goes_on, books, ask, languages, over, cards, club_light, typed_only=False):
    """`person`: her row with her place in the book she has open (`places.py`), or None while nobody has begun here. `book`: the `id` of that book; `books`: how far she is in each. `finished`: she has finished the night she has open, and has not begun it anew. `nights`: those she may open (`nights.py`); `goes_on`: whether that book does after the last of its nights that are here. `over`: what is used up for today. `cards`: as
    in `state_for`. `club_light`: somebody else of her club has written, and she has not had its page since. `typed_only`: that book is asked in writing only in her language; of any other nothing is said."""
    you = person and {
        "language": person.language,
        "way": person.way,
        "place": person.place,
        "book": book,
        "line": person.line,
        "furthest": person.furthest,
        "finished": finished,
        "ask": ask,
        **({"typed_only": True} if typed_only else {}),
    }
    return {"t": "reader", "languages": languages, "you": you, "books": books, "nights": nights, "goes_on": goes_on, "over": over, "cards": cards, "club_light": club_light}


def without_time(state):
    """The state without what only the clock changes. Two that are the same here show the same on a page."""
    count, talk, hour = state["count"], state["discussion"], state["club"]["hour"]
    return {
        **state,
        "club": {**state["club"], "hour": hour and {**hour, "left_ms": None}},
        "count": count and count["by"],
        "discussion": talk and (talk["number"], talk["line"]),
    }


def _count(club, now):
    if club.count_ends is None:
        return None
    return {"by": club.count_by, "left_ms": milliseconds(club.count_ends - now)}


def milliseconds(seconds):
    return max(0, round(seconds * 1000))


def _inviter(people):
    """None in a club that everybody has left: nobody is told anything of it, but its last timers may still look. None too in one of the app's own, which nobody has started."""
    inviter = next((somebody for somebody in people if somebody.inviter), None)
    return inviter and {"id": inviter.id, "name": inviter.name, "colour": inviter.colour}


def her_line(book, way, night, you):
    """Her place in the night that she is told of; at the door in the one that she has come to, as on the club's page."""
    return you.line if way == EVENING else place_in(book, night or book.of(you.furthest), you)


def _you(you, ask, line):
    return {
        "id": you.id,
        "name": you.name,
        "language": you.language,
        "colour": you.colour,
        "inviter": bool(you.inviter),
        "place": you.place,
        "line": line,
        "ask": ask if you.place == "asking" else None,
        "in_book": bool(you.in_book),
    }


def where(person, night, in_room):
    """{place, line} of somebody else, within the reader's night; None at an open evening. That somebody asks is theirs alone: the others see that their book stands still. Whoever
    is in a later night is told of to who has the book just as somebody who has come to the end of the reader's; to who stands in the room, that they are with the book."""
    place = "paused" if person.place == "asking" else person.place
    if night is None:
        return {"place": place, "line": person.line}
    is_further = person.line > night.last and place != "room" and not in_room
    return {"place": "ended" if is_further else place, "line": max(night.first, min(person.line, night.last))}


def _other(person, night, in_room):
    return {
        "id": person.id,
        "name": person.name,
        "language": person.language,
        "colour": person.colour,
        "inviter": bool(person.inviter),
        **where(person, night, in_room),
    }
