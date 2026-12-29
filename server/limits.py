"""How much may be used up: every number, and the option that changes it. The server and the worker take the same ones, and
`run.py` hands them on, so that both count by the same. A few things more that both must know stand here too: which languages may be chosen, and where; in which languages
an answer in writing is only the book's own line, which book is asked in writing only in which language, in which Svaram speaks in a talk only when it is asked, and from which language into which
what somebody says aloud in a talk is put onto the others' pages.
"""

from dataclasses import dataclass, fields

from book.books import BOOKS
from book.languages import BESIDE, EVERYWHERE, LANGUAGES
from book.sarvam import Plain

DIRECTIONS = ("kn-en", "en-kn", "en-hi", "kn-hi")  # from which language into which: those that were measured (`tests/aloud.py`) and had no grave fault. From Hindi there is none
# Where somebody may be with a language that is offered beside those of `EVERYWHERE`, once it is offered at all: in a club that writes and on the shelf of clubs, in a club that meets, at the open evening.
CLUBS, TALKS, EVENINGS = PLACES = ("clubs", "talks", "evenings")


@dataclass(frozen=True)
class Limits:
    """Of a day unless it says otherwise; a day begins at five in the morning in India. An address: whoever comes from there."""

    minutes_a_person: float = 20.0
    minutes_an_address: float = 60.0
    minutes_a_club: float = 150.0
    minutes_a_day: float = 300.0
    minutes_a_visit: float = 10.0
    minutes_for_visits: float = 100.0
    calls_a_person: int = 1
    calls_an_address: int = 3
    calls_at_once: int = 8
    rupees_a_person: float = 8.0
    rupees_an_address: float = 20.0
    rupees_a_club: float = 15.0
    rupees_a_day: float = 40.0
    rupees_a_visit: float = 3.0
    rupees_for_visits: float = 15.0
    rupees_for_typing: float = 10.0
    typed_a_person: int = 1
    typed_an_address: int = 3
    typed_in_turn: int = 20
    requests_at_once: int = 5
    people_a_minute: int = 10
    people_a_day: int = 200
    letters_a_person: int = 20
    rupees_for_letters_a_person: float = 1.0
    rupees_for_letters_a_club: float = 3.0
    rupees_for_shelf_a_person: float = 1.0
    rupees_for_shelf_an_address: float = 3.0
    rupees_for_shelf: float = 5.0
    rupees_for_scans: float = 20.0
    only_the_book_in: str = ""
    only_typed_in: str = ""  # a language and a book in which an answer aloud was never measured, or not good enough: nobody reads such an answer before it is said
    only_when_asked_in: str = ""  # a language in which one harmless remark is corrected in the measure (`tests/facts.py`) belongs here
    languages: str = ",".join(EVERYWHERE)
    languages_of_clubs: str = ",".join(EVERYWHERE)
    languages_of_talks: str = ",".join(EVERYWHERE)
    languages_of_evenings: str = ",".join(EVERYWHERE)
    put_across: str = "kn-en,en-kn"  # from Kannada into English too, although that missed its bar (`tests/aloud.py`): a decision

    def offered(self):
        """The languages that somebody who reads alone may choose, where everything is here in them (`book.reading.Night`)."""
        return _codes(self.languages)

    def offered_in(self, place):
        """The same in one of `PLACES`: none that is not offered to whoever reads alone."""
        return tuple(code for code in _codes(getattr(self, f"languages_of_{place}")) if code in self.offered())

    def only_the_book(self):
        """The codes of these languages, and "code:book" where it holds for one book alone."""
        return _codes(self.only_the_book_in)

    def only_typed(self):
        """The books that are asked in writing only, each as "code:book"."""
        return _codes(self.only_typed_in)

    def only_when_asked(self):
        """Codes of languages: in these Svaram puts nobody right by itself."""
        return _codes(self.only_when_asked_in)

    def directions(self):
        """((from, into), ...): what is said aloud in a talk is put into another's language in these, and in no other."""
        return tuple(tuple(one.split("-")) for one in DIRECTIONS if one in _codes(self.put_across))


def _codes(text):
    return tuple(code for code in text.split(",") if code)


def holds_for(codes, language, book):
    """Whether what these codes name holds for the book with this `id` in this language: "hi" says it of every book, "hi:koti_chennaya" of one."""
    return not {language, f"{language}:{book}"}.isdisjoint(codes)


WHAT = {
    "minutes_a_person": "minutes in calls that one person who reads alone may use up in a day, Svaram counted",
    "minutes_an_address": "the same for everybody who reads alone and comes from one address",
    "minutes_a_club": "the same for one club",
    "minutes_a_day": "minutes of calls that everybody together may use up in a day, clubs too, everybody in a call and Svaram counted",
    "minutes_a_visit": "minutes in calls that one visit to the open evening may use up, Svaram counted",
    "minutes_for_visits": "the same for all visits of a day together",
    "calls_a_person": "calls that one person who reads alone may have open at one moment",
    "calls_an_address": "the same for one address",
    "calls_at_once": "the same for everybody who reads alone",
    "rupees_a_person": "rupees at Sarvam that the asking of one person who reads alone may cost in a day",
    "rupees_an_address": "the same for one address",
    "rupees_a_club": "the same for all that one club asks and says together",
    "rupees_a_day": "rupees at Sarvam that all asking together may cost in a day, what clubs ask and talk about too, and what is asked again for a card",
    "rupees_a_visit": "rupees at Sarvam that one visit to the open evening may cost",
    "rupees_for_visits": "the same for all visits of a day together",
    "rupees_for_typing": "how many of these, the last ones, are kept for asking in writing",
    "typed_a_person": "how often one person may ask in writing before the first answer is there",
    "typed_an_address": "the same for one address",
    "typed_in_turn": "how many who ask in writing may stand in line for their turn",
    "requests_at_once": "requests to Sarvam that all asking in writing may have under way (it refuses the sixth)",
    "people_a_minute": "people who may begin to read alone from one address in a minute",
    "people_a_day": "the same in a day",
    "letters_a_person": "letters that one person of a club may send in a day, those taken back counted",
    "rupees_for_letters_a_person": "rupees at Sarvam for putting letters into other languages, for one person in a day; used up, a letter is read in its writer's own words",
    "rupees_for_letters_a_club": "the same for one club",
    "rupees_for_shelf_a_person": "rupees at Sarvam that asking the shelf for a book may cost for one person in a day; whoever is nobody yet counts as one person with all such from their address",
    "rupees_for_shelf_an_address": "the same for one address",
    "rupees_for_shelf": "the same for everybody; it is a part of the rupees of the day, and stops before those that are kept for asking in writing",
    "rupees_for_scans": "rupees at Sarvam that reading scans may cost in a day, on the keeper's page alone; they are no part of the rupees of the day",
    "only_the_book_in": "languages, like kn or kn,mr, in which an answer in writing is the book's own line and nothing that a model wrote; of one book alone: hi:koti_chennaya",
    "only_typed_in": "books that are asked in writing only, each in one language: hi:koti_chennaya, and several with a comma between them. There nobody can ask aloud, and nothing is answered aloud",
    "only_when_asked_in": "languages in which Svaram puts nobody right by itself in a talk: what is said in them is written down and not checked",
    "languages": "languages that may be chosen: en,kn or en,kn,hi. One that is offered beside en and kn is there only where every file of it is, and takes nothing from the others",
    "languages_of_clubs": "the same in a club that writes, and on the shelf of clubs; none that --languages does not have",
    "languages_of_talks": "the same in a club that meets",
    "languages_of_evenings": "the same at the open evening",
    "put_across": "from which language into which what somebody says aloud in a talk is put, for the pages of those who read that one; empty: it is put onto nobody's page",
}


def add_limits(parser):
    """One option for each number."""
    for field in fields(Limits):
        kind = type(field.default)
        parser.add_argument(_option(field.name), type=kind, default=field.default, help=f"{WHAT[field.name]} ({field.default or 'none'})")


def limits_of(args):
    limits = Limits(**{field.name: getattr(args, field.name) for field in fields(Limits)})
    if wrong := next((one for one in _codes(limits.put_across) if one not in DIRECTIONS), None):
        raise Plain(f"--put-across takes {', '.join(DIRECTIONS)}, with a comma between them, or nothing: “{wrong}” is none of these.")
    if wrong := next((one for one in _codes(limits.only_the_book_in) if ":" in one and not _is_of_a_book(one)), None):
        raise Plain(f"--only-the-book-in takes a language, or a language and one of the books {', '.join(BOOKS)}, like hi:koti_chennaya: “{wrong}” is neither.")
    if wrong := next((one for one in _codes(limits.only_typed_in) if not _is_of_a_book(one)), None):
        raise Plain(f"--only-typed-in takes a language and one of the books {', '.join(BOOKS)}, like hi:koti_chennaya: “{wrong}” is none of these.")
    for name in ("languages", *(f"languages_of_{place}" for place in PLACES)):
        codes = _codes(getattr(limits, name))
        if len(set(codes)) != len(codes) or not set(EVERYWHERE) <= set(codes) <= {*EVERYWHERE, *BESIDE}:
            raise Plain(f"{_option(name)} takes {' and '.join(EVERYWHERE)}, always both, and beside them {' or '.join(BESIDE)}, with a comma between them.")
    return limits


def _is_of_a_book(one):
    code, _, book = one.partition(":")
    return code in LANGUAGES and book in BOOKS


def as_options(limits):
    """The same numbers as the options of another program of the app."""
    return [text for field in fields(Limits) for text in (_option(field.name), str(getattr(limits, field.name)))]


def _option(name):
    return "--" + name.replace("_", "-")
