"""What Svaram knows of the book as a book: who wrote it and when, in which language, what this app has of it, and who Svaram is.

It is one short sheet beside each book's text (`about.txt` in its folder), and nothing of it comes from what a model remembers. Nothing stands in it of what
happens in the story after its first part, also where a second is here: it is the same sheet for everybody, however far they have come. What a book and its writer
are called comes from the shelf, which has it for the first book from the page's own words, as Svaram's name is: so that the page and Svaram cannot say two different names. What it
says of the other books comes from the shelf too (`book/other_books.py`).
"""

import copy
import json
import re
from dataclasses import dataclass, field
from functools import lru_cache

from book import other_books
from book.books import FIRST
from book.hindi import HINDI, alone, freely
from book.languages import LANGUAGES
from book.names import stem
from book.shelf import can_be_read, load_shelf

SHEET = "about.txt"
IN_THE_LANGUAGE = "In {language} the book is called “{book}”, its writer “{writer}”, and Svaram “{svaram}”."
HAS = {  # by how many nights are here. To whoever reads, a part of a book is a milestone: not every book has nights
    1: "This app has Milestone One of the book; Milestone Two is not here yet.",
    2: "This app has Milestone One and Milestone Two of the book; Milestone Three is not here yet.",
}
HAS_ALL = {  # the same of a book that does not go on after them (`Book.goes_on`)
    1: "This app has the whole book, in one milestone.",
    2: "This app has the whole book, in two of them: Milestone One and Milestone Two.",
}


@dataclass(frozen=True)
class OfABook:
    """By what one book shows that it is spoken of as a book."""

    names: dict  # {language: its name, its writer's, and those of whoever else stands on its sheet}, none of which stands in its lines
    has_nights: bool  # whether it counts its parts as nights itself. Where it does not, "the second night" is one in the story
    parts: int  # so far the numbers of its milestones go in a question
    both: dict = field(default_factory=dict)  # {language: (a name of it that somebody in the story bears too, the words beside which in one sentence it is the book)}


THE_TWO_IN_HINDI = "कोटि[ -](?:और )?(?:चेन्नय|चेन्नया|चेन्नैया|चेनय्या|चेन्नय्या)"
BOOKS = {
    "shyamchi_aai": OfABook({"en": "Shyamchi|Sane|Guruji|Gokhale|Atre", "kn": "ಶ್ಯಾಮ್?\u200c?ಚಿ|ಸಾನೆ|ಗೋಖಲೆ|ಅತ್ರೆ", "hi": "श्याम ?ची|साने|गोखले|अत्रे"}, has_nights=True, parts=42),
    # One story without parts of its own: more milestones than anybody will ask for.
    "hungry_stones": OfABook(
        {
            "en": "Kshudhita|Khudito|Pashan|Hungry Stones|Tagore|Thakur|Rabindranath|Galpa|Galpaguchchha|Sadhana|Nobel|Shahibaug|Ahmedabad|Sabarmati|Panna Lal|Tapan|Sinha|Lekin|Gulzar",
            "kn": "ಕ್ಷುಧಿತ|ಪಾಷಾಣ|ಟ್ಯಾಗೋರ|ಟಾಗೋರ|ಠಾಕೂರ|ಠಾಕುರ|ರವೀಂದ್ರ|ರಬೀಂದ್ರ|ಗಲ್ಪ|ಸಾಧನಾ|ನೊಬೆಲ|ಅಹಮದಾಬಾದ|ಅಹ್ಮದಾಬಾದ|ಸಾಬರಮತಿ|ಸಬರಮತಿ|ತಪನ್ ಸಿನ್ಹಾ|ಗುಲ್ಜಾರ",
            "hi": "क्षुधित|क्षुधित पाषाण|भूखे पत्थर|भूखे पत्थरों|टैगोर|ठाकुर|ठाकूर|रवींद्रनाथ|रवींद्र|रबींद्रनाथ|गल्प|गल्पगुच्छ|साधना पत्रिका|पत्रिका “?साधना|नोबेल|शाहीबाग|अहमदाबाद|साबरमती|पन्नालाल|तपन सिन्हा|फ़िल्म “?लेकिन|गुलज़ार",
        },
        has_nights=False,
        parts=20,
    ),
    # "Koti" and "Chennaya" are the two brothers it tells of, and the two names together are as the book is called: that is the book only beside a word that nobody says of the two.
    "koti_chennaya": OfABook(
        {
            "en": "Panje|Mangesha?|Kavishishya|Navodaya|Bantwal|Mangalore|Balasahitya|[Gg]arodis?|[Gg]aradis?|Document AI",
            "kn": "ಪಂಜೆ|ಮಂಗೇಶ|ಕವಿಶಿಷ್ಯ|ನವೋದಯ|ಬಂಟ್?ವಾಳ|ಮಂಗಳೂರ|ಬಾಲಸಾಹಿತ್ಯ|ಗರಡಿ",
            "hi": "पंजे|मंगेश|मंगेशराव|कविशिष्य|नवोदय|बंटवाल|मंगलूर|मंगलौर|मंगलुरु|बालसाहित्य|गरडी|गरोडी|गरड़ी"
            f"|{THE_TWO_IN_HINDI} (?:क्या है|के बारे में)",
        },
        has_nights=False,
        parts=20,
        both={
            "en": (
                r"\bKoti[- ]Chennayy?a\b",
                r"\b(?<!in the )(?<!in this )(?:book|story|tale|legend|epic|song)s?\b|\b(?:films?|movies?|wrote|writ(?:er|ten)|author|printed|published|translat\w+|languages?|sings?|sung|shrines?)\b"
                r"|\bwhat(?:['’]s| is) (?=Koti[- ]Chennayy?a\b(?!['’]))|\babout (?=Koti[- ]Chennayy?a\b(?!['’]))",
            ),
            "kn": ("ಕೋಟಿ[ -]ಚೆನ್ನಯ(?:್ಯ)?(?!ರ)", "ಪುಸ್ತಕ(?!ದಲ್ಲಿ)|ಕ[ಥತ]ೆ(?!ಯಲ್ಲಿ)|ಬರೆದ|ಲೇಖಕ|ಸಿನಿಮಾ|ಚಿತ್ರ|ಪ್ರಕಟ|(?<!ಸ)ಮುದ್ರ|ಅನುವಾದ|ಭಾಷೆ|ಹಾಡ|ಕಾವ್ಯ|ಗುಡಿ|ಬಗ್ಗೆ|[ಅಎ]ಂದರೆ"),
            "hi": (
                freely(THE_TWO_IN_HINDI),
                alone("किताब(?! में)|पुस्तक(?! में)|कहानी(?! में)|कथा(?! में)|किसने लिखा|किसने लिखी|लिखी गई|लिखी गयी|लेखक|फ़िल्म|सिनेमा|छपी|छपा|प्रकाशित|अनुवाद|भाषा|गाई|गाया|गीत|काव्य|मंदिर"),
            ),
        },
    ),
}
# Words by which a text shows that it speaks of this very book as a book, or of its writer. None of them stands in the lines of the book.
OF_THIS_BOOK = r"(?i:\b(?:this|the) book\b[^.]*\b(?:wrote|written|published|translated|film)\b|\b(?:the|its|this book[’']s) (?:author|writer)\b)"
OF_THIS_BOOK_IN_KANNADA = "ಈ ಪುಸ್ತಕ[^.]*(?:ಲೇಖಕ|ಬರೆದ|ಪ್ರಕಟ|ಅನುವಾದ|ಚಲನಚಿತ್ರ)"
OF_THIS_BOOK_IN_HINDI = (
    f"{alone('(?:किताब|पुस्तक)(?! में)')}[^.।?!]*{alone('लेखक|लेखिका|लिखा|लिखी|प्रकाशित|छपी|छपा|अनुवाद|फ़िल्म')}|{alone('(?:इसके|इसका|किताब के|किताब का|पुस्तक के|पुस्तक का) (?:लेखक|रचयिता)')}"
)
# And words by which a question asks for it, or for Svaram and this app. Nothing is told for such a question but what stands on the sheet, so one that
# is taken for such by mistake tells nothing too early. {parts}: how it may call what this book is read in.
ASKS_OF_IT = {
    "en": (
        r"(?i:\bwho (?:are|r) you\b|\byour name\b|\babout yourself\b|\bwhat can (?:i|we|you) do (?:here|in this|with this)\b|\bthis app\b"
        r"|\b(?:name|title) of (?:the|this) book\b|\bbook[’']s (?:name|title)\b|\bwho wrote (?:the|this) book\b|\bhow many (?:{parts})\b|\b(?:other (?:{parts})|rest of the book)\b|\bauthor\b|\b(?:been|it) translated\b)"
    ),
    "kn": "(?:ನೀವು|ನೀನು|ನೀವ್) ಯಾರು|ನಿಮ್ಮ ಹೆಸರ|ನಿಮ್ಮ ಬಗ್ಗೆ|ಇಲ್ಲಿ (?:ನಾನು )?ಏನು ಮಾಡಬಹುದು|ಈ (?:ಆ್ಯಪ್|ಆಪ್)|ಪುಸ್ತಕದ ಹೆಸರ|ಎಷ್ಟು (?:{parts})|ಲೇಖಕ",
    "hi": alone(  # "किताब में लिखा है" is said of the story, and "अपने बारे में" of anybody in it
        "(?:आप|तुम|तू) कौन(?![ -]?(?:सा|सी|से))|(?:आपका|तुम्हारा|तेरा) नाम|(?:आपके|तुम्हारे) बारे में|(?:आप|मुझे|हमें) अपने बारे में|अपने बारे में (?:कुछ )?(?:बता|बताइए|बताइये|बताएँ|बताओ)"
        "|यहाँ (?:मैं |हम |आप )?क्या(?:[ -]क्या)? (?:कर|किया|करूँ|करना)|(?:मैं|हम) यहाँ क्या|ऐप|एप|(?:किताब|पुस्तक) का नाम|(?:किताब|पुस्तक) के नाम|कितने (?:{parts})|कितनी (?:{parts})|लेखक|लेखिका"
        "|(?:इसे|इसको|यह|ये|श्याम की माँ) किसने (?:लिखा|लिखी)"
    ),
}
PARTS = {"en": ("milestones", "nights"), "kn": ("ಮೈಲ[ಿು]ಗಲ್ಲ", "ರಾತ್ರಿ"), "hi": (freely("पड़ाव"), "रातें|रात")}  # the second only where the book has nights
# How a night is called by its number: "Milestone Two", as the app says; and "Night Two", "night 2", "the second night", "2nd night", as whoever knows the book may. Of a night that somebody has not begun nothing but the sheet may
# speak, so what names one goes there; whoever has begun it is told of it from the lines.
NUMBERS = {
    2: ("two|second", "ಎರಡನ", "दो|दूसरा|दूसरे|दूसरी"), 3: ("three|third", "ಮೂರನ", "तीन|तीसरा|तीसरे|तीसरी"), 4: ("four|fourth", "ನಾಲ್ಕನ", "चार|चौथा|चौथे|चौथी"),
    5: ("five|fifth", "ಐದನ", "पाँच|पाँचवाँ|पाँचवें|पाँचवीं"), 6: ("six|sixth", "ಆರನ", "छह|छः|छठा|छठे|छठी"),
}  # fmt: skip
STONE = "ಮೈಲ[ಿು]ಗಲ್ಲು?"  # "milestone" in Kannada, in either spelling and with whatever is hung onto it


@lru_cache
def _speaks_of(key):
    """{language: by which words a text speaks of the book of this key}."""
    names = BOOKS[key].names
    return {
        "en": re.compile(rf"\b(?:{names['en']})\b|{OF_THIS_BOOK}{_the_book_of_the_two(key, 'en')}"),
        "kn": re.compile(f"{names['kn']}|{OF_THIS_BOOK_IN_KANNADA}{_the_book_of_the_two(key, 'kn')}"),
        "hi": re.compile(f"{alone(names['hi'])}|{OF_THIS_BOOK_IN_HINDI}{_the_book_of_the_two(key, 'hi')}"),
    }


def _the_book_of_the_two(key, language):
    """More of such a pattern: the name that is somebody's too, with one of the words that make it the book before it or after it in the same sentence."""
    if language not in BOOKS[key].both:
        return ""
    name, words = BOOKS[key].both[language]
    ends = ".?!।" if language == HINDI else ".?!"
    return f"|(?i:{name}[^{ends}]*?(?:{words})|(?:{words})[^{ends}]*?{name})"


@lru_cache
def _asks_of(key):
    """And by which a question asks for it."""
    count = 2 if BOOKS[key].has_nights else 1
    return [re.compile(words.replace("{parts}", "|".join(reversed(PARTS[language][:count])))) for language, words in ASKS_OF_IT.items()]


@lru_cache
def _of_a_part_after(key, number):
    """(how an answer names one, how a question does, how either does in Kannada, and in Hindi). "At night two men came" names none, nor does "ರಾತ್ರಿ 2 ಗಂಟೆ" or "रात 2 बजे", two o'clock at night."""
    later = range(number + 1, BOOKS[key].parts + 1)
    figures = "|".join(map(str, later))
    english, kannada, hindi = ("|".join(NUMBERS[one][k] for one in later if one in NUMBERS) for k in (0, 1, 2))
    nights = BOOKS[key].has_nights
    either = rf"\bmilestone (?:{english}|{figures})\b|\b(?:{english}|(?:{figures})(?:st|nd|rd|th)) {'(?:night|milestone)' if nights else 'milestone'}\b"
    by_its_place = rf"{STONE} (?:{figures})(?!\d)|(?:(?:{kannada})(?:ೇ|ೆಯ?)|(?:{figures})ನೇ) {f'(?:ರಾತ್ರಿ|{STONE})' if nights else STONE}"
    in_hindi = re.compile(_in_hindi(hindi, figures, nights))
    if not nights:
        return re.compile(either, re.IGNORECASE), re.compile(either, re.IGNORECASE), re.compile(by_its_place), in_hindi
    return (
        re.compile(rf"\bNight (?i:{english}|{figures})\b|(?i:{either})"),
        re.compile(rf"(?<!\bat )\bnight (?:{english}|{figures})\b|{either}", re.IGNORECASE),
        re.compile(rf"ರಾತ್ರಿ (?:{figures})(?!\d| ?ಗಂಟೆ)|{by_its_place}"),
        in_hindi,
    )


def _in_hindi(words, figures, nights):
    """"पड़ाव दो", "पड़ाव 2", "दूसरा पड़ाव", "2वाँ पड़ाव"; and where the book has nights "दूसरी रात", but not "दो रात", which is how long somebody stayed, nor "रात दो बजे"."""
    counted = "|".join(word for word in words.split("|") if word[-1] in "ाेींँ")
    parts = "पड़ाव|रात" if nights else "पड़ाव"
    behind = alone(f"(?:{counted}|(?:{figures})(?:रा|रे|री|था|थे|थी|वाँ|वें|वीं|ठा|ठे|ठी)) (?:{parts})") if words else alone(f"(?:{figures})(?:वाँ|वें|वीं) (?:{parts})")
    return f"{alone(f'पड़ाव (?:{words}|{figures})' if words else f'पड़ाव (?:{figures})')}|{behind}"


class About:
    """`folder`: where the sheet stands; `words`: the page's words, one file a language. As it is made it is that of the first book with one night: see `about_at`."""

    def __init__(self, folder, words):
        self._sheet = (folder / SHEET).read_text(encoding="utf-8").strip()
        self._words = words
        self._here = self._begun = 1
        self._readable = ()
        self._key, self._goes_on = FIRST.key, FIRST.goes_on

    def of_the_book(self, key, goes_on=True):
        """The same for the book of this key, whose sheet it is. `goes_on`: as `book/books.py` has it."""
        other = copy.copy(self)
        other._key, other._goes_on = key, goes_on
        return other

    def with_nights(self, here, begun, readable=()):
        """The same where so many nights are here, for somebody who has begun so many of them. `readable`: the ids of the books of the shelf that can be read here; without
        any the sheet says nothing of the shelf."""
        other = copy.copy(self)
        other._here, other._begun, other._readable = here, begun, readable
        return other

    def for_questions(self, *questions):
        """The same for these questions of one pause: where none of them asks for the shelf, nothing of it is told. With nineteen other books before the lines of the story, a question about the
        story was answered from a line that tells something else."""
        return self if any(self.is_of_the_shelf(question) for question in questions) else self.with_nights(self._here, self._begun)

    @property
    def others(self):
        """What stands of the other books in the sentence that says of what the sheet tells."""
        return other_books.AND_OTHERS if self._readable else ""

    def names(self, language):
        """What the page calls the book, its writer and Svaram in this language."""
        words = self._said(language)
        names = words["alone"] if self._key == FIRST.key else other_books.called(self._key, language)
        return {"book": names["book"], "writer": names["writer"], "svaram": words["together"]["svaram"]}

    def _said(self, language):
        return json.loads((self._words / f"{language}.json").read_text(encoding="utf-8"))

    def text(self, languages=()):
        """The sheet, with the names as they are written in each of these languages."""
        others = [code for code in languages if code != "en"]
        names = [IN_THE_LANGUAGE.format(language=LANGUAGES[code].name, **self.names(code)) for code in others]
        shelf = [other_books.told(self._readable, self._key), *(other_books.written_in(code, self._key) for code in others)] if self._readable else []
        return "\n".join([self._sheet.format(**self.names("en"), has=(HAS if self._goes_on else HAS_ALL)[self._here]), *names, *shelf])

    def is_spoken_of(self, text, language):
        """Whether a text says something of the book as a book, of its writer, of a book of the shelf, or of a night that has not been begun. Then it has to stand on the sheet."""
        in_english, _, in_kannada, in_hindi = _of_a_part_after(self._key, self._begun)
        speaks = _speaks_of(self._key)
        ways = {"en": (speaks["en"], in_english), "kn": (speaks["kn"], in_kannada), "hi": (speaks["hi"], in_hindi)}
        return any(words.search(text) for words in ways.get(language, ())) or other_books.names_one(text, self._key)

    def is_asked_of(self, question):
        """The same of a question, in whichever language and letters it was asked."""
        return any(words.search(question) for words in (*_speaks_of(self._key).values(), *_asks_of(self._key), *_of_a_part_after(self._key, self._begun))) or self.is_of_the_shelf(question)

    def is_of_the_shelf(self, question):
        """Whether it asks for other books, or names one of them."""
        return other_books.asks_for_books(question, self._key)

    def promises(self, question, text):
        """Whether this answer says of a book that is not here that it can be read here, or that it comes."""
        named = [name for book in load_shelf().books if book.id in self._readable for name in book.name.values()]
        return other_books.promises(question, text, named, self._key)

    def is_wrong_about_the_shelf(self, question, text):
        """That, or that a book which is here cannot be read here. The model that checks has let both by."""
        return self.promises(question, text) or other_books.denies(question, text, self._readable, self._key)

    def instead(self, question, language):
        """What is true of the one book that is not here which this question names, in the app's own words, for where no answer of a model holds. None where it names none, or several."""
        named = [book for book in other_books.named_in(question, self._key) if book.id not in self._readable]
        return self._said(language)["svaram"]["on_the_shelf"].format(book=named[0].name[language]) if len(named) == 1 else None

    def beside(self, question, language=None):
        """What stands behind the whole instruction for this question, or nothing. `language`: the one to answer in, by its name; where it is one alone."""
        if not self.is_of_the_shelf(question):
            return ""
        return other_books.ASKED + (other_books.ANSWER_IN.format(language=language) if language else "")

    def spelled(self, language):
        """[(a word in English, the same in this language, how it is found there)]: for whoever puts such an answer into the language. "Milestone Three" stands there as a whole: by the word
        alone a model took it for a name, and wrote the English in other letters four times of six. And the book is said to be one, or "read Shyam’s Mother" becomes "read what she said"."""
        english, theirs, said, in_english = self.names("en"), self.names(language), self._said(language), self._said("en")
        named = [[english[one], theirs[one], _with_any_ending(theirs[one])] for one in ("writer", "svaram")]
        book = [english["book"], f"“{theirs['book']}” {said['cards']['tab_book']}", _with_any_ending(theirs["book"])]
        milestones = [[one, its, stem(its.split()[0], language)] for one, its in zip(in_english["alone"]["nights"], said["alone"]["nights"])]
        return [*named, book, *milestones, *other_books.spelled(language, self._key)]


def _with_any_ending(name):
    """How a name of a book or of a writer is found: its last word, without the sign that falls away before an ending."""
    if any("\u0900" <= letter <= "\u097f" for letter in name):
        return freely(name.removesuffix("\u094d"))  # the whole of it: one writer of two names is not two
    return name.split()[-1].removesuffix("\u0ccd")


def about_at(night, line):
    """What is known of the book as a book where somebody stands at this line. The sheet goes by the nights that are here, and is the same for everybody; what a question
    or an answer may say of a night beside it goes by the line. The first book can always be read, and so can the one that somebody has open, whatever else is here. `night`: the book, as `book/reading.py` has it."""
    book = night.book_at(line)
    return book.about.of_the_book(book.book.key, book.book.goes_on).with_nights(len(book.nights), night.of(line).number, {night.book.key, book.book.key, *can_be_read(night)})
