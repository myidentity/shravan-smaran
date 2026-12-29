"""The clubs of the app's own on the shelf of clubs, so that whoever comes first finds one: `python -m server.club --ours` makes them, once. In each everybody writes; none meets, for a club that
meets needs an hour, and nobody of the app could keep it. Nobody is in one of them: no starter, no made-up reader, no letter. And what can be asked of the shelf with a press: each brings one of them.
"""

from typing import NamedTuple

from server.doors import OURS as BY_US


class Own(NamedTuple):
    word: str  # by which the page finds its name and its sentence in the language that is read there (`page/words`, `clubs.ours`)
    name: str  # in the store: by it the command knows that the club is there already
    about: str
    languages: tuple  # in which it is meant to be read, until somebody reads there
    asked: dict | None = None  # {language: the example that brings it}
    of_every_language: bool = False  # it is for each that is let into clubs, also for one that came after it was made


# The Kannada and the Hindi were read by no reader of either.
OURS = (
    Own("slow", "Slow readers", "No hurry. A few lines to each other when a milestone is reached.", ("en",), {"en": "Somebody to write to, without a fixed hour", "kn": "ಪತ್ರ ಬರೆಯಲು ಜೊತೆ ಬೇಕು, ನಿಗದಿತ ಸಮಯ ಬೇಡ", "hi": "कोई चाहिए जिसे चिट्ठी लिखें, बिना तय समय के"}),
    Own("kannada", "ಕನ್ನಡ ಓದುಗರು", "ಕನ್ನಡದಲ್ಲಿ ಓದುತ್ತೇವೆ, ಕನ್ನಡದಲ್ಲೇ ಬರೆಯುತ್ತೇವೆ.", ("kn",), {"en": "I read in Kannada", "kn": "ನಾನು ಕನ್ನಡದಲ್ಲಿ ಓದುತ್ತೇನೆ", "hi": "मुझे कन्नड़ में पढ़ना है"}),
    Own("mothers", "Mothers and children", "For whoever thinks of their own mother while reading.", ("en",)),
    Own(
        "each", "Each in their own language", "Write in yours, all read it in theirs. ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲೇ ಬರೆಯಿರಿ.", ("en", "kn"),
        {"en": "We do not read in the same language", "kn": "ನಾವು ಓದುವುದು ಒಂದೇ ಭಾಷೆಯಲ್ಲಿ ಅಲ್ಲ", "hi": "हम सब एक ही भाषा में नहीं पढ़ते"}, of_every_language=True,
    ),  # fmt: skip
)


def own_of(club):
    """The row of `OURS` that this club of the app's own was made from, or None for whatever somebody started."""
    return next((own for own in OURS if own.name == club.name), None) if club.door == BY_US else None


def word_of(club):
    """Which of the app's own this is, or None for whatever somebody started: that keeps the name it was given, in every language."""
    own = own_of(club)
    return own and own.word
