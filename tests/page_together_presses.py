"""Every press on every screen of the book in a club, in the order in which they stand, with its words: the one list of them for the tests. And what else each
of these screens has to say: the sign of what the voice of the book does, and its words."""

from tests.phone import of_night, words_in

# a press as the page names it, and which of the page's words stand on it, or are read out of it
LEAVE, BACK = ("leave", "label.back"), ("back", "label.back")
ASK, FOR_ME = ("ask", "ask"), ("ask", "ask_for_me")
FOR_ME_IF_THERE_IS_ROOM = ("ask", {"en": "ask_for_me", "kn": "ask"})  # beside another press the longer words have no room in Kannada
HOLD, STOP = ("pause", "label.stop_for_me"), ("pause", "stop")
STOP_AND_TALK, AND_THEN = ("discuss", "stop_and_talk"), ("go_on", "and_then")
NOT_NOW, JOIN = ("not_now", "not_now"), ("join", "join")
ENOUGH, TALK, CARDS = ("enough", "enough_today"), ("come_in", "talk_with_others"), ("cards", "cards.see")
MIC_OFF = ("mic_off", "label.turn_mic_off")

IS_READ = [LEAVE, FOR_ME, HOLD, STOP_AND_TALK]
STANDS = [LEAVE, FOR_ME_IF_THERE_IS_ROOM, STOP_AND_TALK, AND_THEN]
ANSWERED = [BACK, MIC_OFF, ("speak", "ask_more"), AND_THEN]

ON_THE_PANEL = {
    "book_alone": [LEAVE, ASK, STOP],
    "book_two": IS_READ,
    "book_four": IS_READ,
    "book_five": IS_READ,
    "book_twelve": IS_READ,
    "book_long_names_and_guests": IS_READ,
    "book_at_a_long_line": IS_READ,
    "book_nobody_to_talk_with": [LEAVE, FOR_ME, STOP],
    "book_talked_enough": [LEAVE, STOP],
    "book_held_back": [LEAVE, ("listen", "tap_to_listen")],
    "book_no_connection": IS_READ,
    "book_with_an_invitation": [LEAVE, NOT_NOW, JOIN],
    "book_at_a_long_line_with_an_invitation": [LEAVE, NOT_NOW, JOIN],
    "stopped_with_an_invitation": [LEAVE, NOT_NOW, JOIN],
    "stopped_alone": [LEAVE, ASK, AND_THEN],
    "stopped_with_friends": STANDS,
    "stopped_with_eleven": STANDS,
    "stopped_at_a_long_line": STANDS,
    "stopped_talked_enough": [LEAVE, AND_THEN],
    "asking": [BACK, ("done", "done")],
    "asking_not_heard": [BACK, ("done", "done")],
    "asking_phone_asks": [BACK, ("done", "done")],
    "asking_does_not_work": [BACK, ("ask", "again"), AND_THEN],
    "asking_no_microphone": [BACK, ("mic_again", "again"), AND_THEN],
    "thinking": [BACK, MIC_OFF, AND_THEN],
    "answered": ANSWERED,
    "not_yet": [*ANSWERED[:-1], ("go_on", "not_yet.reads_on")],
    "the_end_alone": [LEAVE, ENOUGH],
    "the_end_with_one": [LEAVE, ENOUGH, TALK],
    "the_end_with_friends": [LEAVE, ENOUGH, TALK],
    "the_end_talked_enough": [LEAVE, ENOUGH],
    "the_end_alone_and_cards": [LEAVE, ENOUGH, CARDS],
    "the_end_with_friends_and_cards": [LEAVE, CARDS, ENOUGH, TALK],
    "the_end_talked_enough_and_cards": [LEAVE, ENOUGH, CARDS],
}


OF_A_QUESTION = ("asking", "asking_not_heard", "asking_phone_asks", "thinking", "answered", "not_yet")  # as somebody alone sees them (js/alone/screens/question.js)


def _say(key, code):
    """A club's own words, and where it has none those of somebody alone."""
    words = words_in(code)
    for block in (words["together"], words["alone"], words):
        found = block
        for part in key.split("."):
            found = found.get(part) if isinstance(found, dict) else None
        if found is not None:
            return found
    raise KeyError(key)


def presses_of(name, code):
    """[press, its words] for each press of a screen, in this language."""
    return [[press, _say(key[code] if isinstance(key, dict) else key, code)] for press, key in ON_THE_PANEL[name]]


SAYS = {  # besides what stands on every screen of its kind
    "asking_does_not_work": ["did_not_work"],
    "asking_no_microphone": ["no_mic.refused"],
    "thinking": ["thinking"],
    "answered": ["answers"],
    "not_yet": ["answers"],
}


def words_on(name, code):
    """The sentences that must be there, seen or read out, besides the presses and the name of the club."""
    if name.startswith("asking") or name in OF_A_QUESTION:
        said = [_say(key, code) for key in ["just_you", *SAYS.get(name, [])]]
        return [one for some in said for one in (some if isinstance(some, list) else [some])]
    if name.startswith("the_end"):
        return [*(of_night(sentence, words_in(code)) for sentence in _say("the_end", code)), *([_say("enough", code)] if "enough" in name else [])]
    kept = _say("stopped", code) if name.startswith("stopped") else []
    if "invitation" in name:
        return [*kept, _say("wants_to_talk", code).format(name="Rajesh"), _say("book_waits", code)]
    if "enough" in name:
        return [*kept, _say("enough", code)]
    left = "searching" if "no_connection" in name else "minutes_left"
    return [*kept, _say("part", code), _say(left, code).format(n=5)]


def sign_of(name):
    """What the brush beside Back says: that the book is heard, and "" where it stands still, or where the phone itself asks for the microphone. None where a question is on its way, which has signs of its own."""
    if name in OF_A_QUESTION and name != "asking_phone_asks":
        return None
    return "heard-now" if name.startswith("book_") and name != "book_held_back" else ""
