"""What one page is told: the whole `state` of its club, or the whole `reader` of somebody who reads alone, as in `MESSAGES.md`."""

from server.hour import hour_told
from server.ways import way_of


def state_for(club, people, person, left_out, languages, ask, stirred, talk, enough, cards, silent_in, spent, now, last):
    """`person`: the number of who reads it, or None. `left_out`: those who have had no page open for long.
    `ask`: the number of the reader's own newest question press. `stirred`: the word of the last press in the room.
    `talk`: what they are told of a discussion. `enough`: the calls have had their most of the day. `cards`: whether they
    have any, and whether one comes today. `silent_in`: the languages in which Svaram puts nobody right by itself.
    `spent`: Svaram's rupees for this club's talks or for the day are used up. `last`: the last line of the night that a club reads, Night One: who stands further on at home
    stands at it here."""
    you = next((somebody for somebody in people if somebody.id == person and somebody.language), None)
    others = [somebody for somebody in people if somebody.id != person]
    in_room = you is not None and you.place == "room"
    at_door = you is None or you.place == "door"
    return {
        "t": "state",
        "languages": languages,
        "club": {"name": club.name, "kind": way_of(club), "hour": hour_told(club.hour, now), "inviter": _inviter(people)},
        "you": you and _you(you, ask, last),
        "inside": any(somebody.place == "room" for somebody in others),
        "people": [] if at_door else [_other(o, last) for o in others if o.place != "door" and not o.own_road and o.id not in left_out],
        "count": _count(club, now) if in_room else None,
        "stirred": stirred if in_room else None,
        **talk,
        "cards": cards,
        "enough": enough,
        "all_here": in_room and all(one.place == "room" for one in people if one.been or one.inviter or one.named),
        "speaks_up": you is not None and you.language not in silent_in,
        "svaram_spent": spent,
    }


def reader_for(person, finished, nights, ask, languages, over, cards, club_light):
    """`person`: her row, or None while nobody has begun here. `finished`: she has finished the night she has open, and has not begun it anew. `nights`: those she may open (`nights.py`). `over`: what is used up for today. `cards`: as
    in `state_for`. `club_light`: somebody else of her club has written, and she has not had its page since."""
    you = person and {
        "language": person.language,
        "way": person.way,
        "place": person.place,
        "line": person.line,
        "furthest": person.furthest,
        "finished": finished,
        "ask": ask,
    }
    return {"t": "reader", "languages": languages, "you": you, "nights": nights, "over": over, "cards": cards, "club_light": club_light}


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
    """None in a club that everybody has left: nobody is told anything of it, but its last timers may still look."""
    inviter = next((somebody for somebody in people if somebody.inviter), None)
    return inviter and {"id": inviter.id, "name": inviter.name, "colour": inviter.colour}


def _you(you, ask, last):
    return {
        "id": you.id,
        "name": you.name,
        "language": you.language,
        "colour": you.colour,
        "inviter": bool(you.inviter),
        "place": you.place,
        "line": min(you.line, last),
        "ask": ask if you.place == "asking" else None,
        "in_book": bool(you.in_book),
    }


def _other(person, last):
    """That somebody asks is theirs alone: the others see that their book stands still."""
    return {
        "id": person.id,
        "name": person.name,
        "language": person.language,
        "colour": person.colour,
        "inviter": bool(person.inviter),
        "place": "paused" if person.place == "asking" else person.place,
        "line": min(person.line, last),
    }
