"""How a word or a name is looked for in a Hindi text. Two things are other than in Kannada. A case word stands apart ("श्याम ने", "किताब में"), so what is looked for is a whole word, or "राम" would be found in "आराम" and
"मांग" in "मांगना". And one word is written in several ways, each of them right: with the dot below a letter or without it (फ़िल्म, फिल्म), with the moon over a vowel or a dot (माँ, मां), and with a dot for the
sound before the next letter or that letter itself (हिंदी, हिन्दी). The texts of the books have one spelling for each; a person or a model that writes may take any.
"""

import re
import unicodedata

from book.names import BETWEEN, JOINERS, LETTERS, spelling_pattern

HINDI = "hi"
NUKTA = "\u093c"
WITH_NUKTA = {"क": "\u0958", "ख": "\u0959", "ग": "\u095a", "ज": "\u095b", "ड": "\u095c", "ढ": "\u095d", "फ": "\u095e", "य": "\u095f"}  # each as one sign, which some keyboards write
ANY_NASAL = "(?:[\u0901\u0902]|[ङञणनम]\u094d)"
SYLLABLE = re.compile("(?:[^\\s-]\u093c?\u094d)*[^\\s-][\u093c\u0900-\u0903\u093e-\u094c]*")  # between any two of them a compound may be written apart: वटसावित्री, वट सावित्री
OF_MANY = "(?:ों|ओं|यों|जी)?"  # what goes on in the same word behind a name: of several who are called so, or with respect
NOTHING = re.compile(r"(?!)")
BEGINS, ENDS = f"(?<![{LETTERS}])", f"(?![{LETTERS}])"


def freely(words):
    """A pattern, written with the dot below and with ँ or ं, that finds each of its words in every spelling. None of these signs may stand inside [ ] in it."""
    words = unicodedata.normalize("NFC", words)  # which writes each dot below as a sign of its own
    words = re.sub(f"(.){NUKTA}", lambda found: f"(?:{found[1]}{NUKTA}?|{WITH_NUKTA[found[1]]})", words)
    return re.sub("[\u0901\u0902]", ANY_NASAL, words)


def one_spelling(text):
    """The text with each word in one of its spellings: for comparing whole texts, not for showing."""
    text = unicodedata.normalize("NFC", text).replace(NUKTA, "").replace("\u0901", "\u0902")
    return re.sub("[ङञणनम]\u094d(?=[क-भ])", "\u0902", text)


def alone(words):
    """The same, where each stands as a word of its own."""
    return f"{BEGINS}(?:{freely(words)}){ENDS}"


def finds(name, language):
    """By what a name of a book is found in what a person or a model has written. While a text of a book is made its one spelling is asked for: `spelling_pattern`."""
    if language != HINDI:
        return spelling_pattern(name, language)
    if HINDI not in name.spelled:  # of a book that is not in Hindi yet: no text in Hindi can have it from there
        return NOTHING
    return re.compile(side_by_side([name.spelled[HINDI]]))


def side_by_side(names):
    """The pattern of these names, one after the other and nothing between them."""
    syllables = SYLLABLE.findall(unicodedata.normalize("NFC", JOINERS.sub("", " ".join(names))))
    return f"{BEGINS}{BETWEEN.join(map(freely, syllables))}{OF_MANY}{ENDS}"
