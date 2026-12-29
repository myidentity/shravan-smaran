"""What code can see is wrong with one translated line. It cannot see a wrong meaning: the second read is for that."""

import re
import unicodedata
from difflib import SequenceMatcher

from book.books import book_of
from book.languages import LANGUAGES, foreign_letter, has_own_letter
from book.names import JOINERS, LETTERS, spelled_wrong, spelling_pattern

DEVANAGARI_START = 0x0900
WORD = re.compile(f"[{LETTERS}]+")

# How alike the Marathi and a translation may be, letter by letter, before it counts as Marathi only spelled anew.
# Kannada, Tamil and Telugu share few words with Marathi; Hindi, Gujarati and Bengali share whole phrases.
MOST_ALIKE = {"kn": 0.65, "ta": 0.65, "te": 0.65, "hi": 0.9, "gu": 0.9, "bn": 0.9}

# Everyday Marathi words that are no words of Hindi, Gujarati or Bengali.
EVERYDAY_MARATHI = frozenset(
    "आहे आहेत आहोत आणि म्हणाली म्हणाला म्हणजे म्हणून माझ्या माझी माझे तुझ्या तुझा मला तुला त्याला त्यांना "
    "नव्हते नव्हता नव्हती असे असते करीत पाहिजे".split()
)

# Lines whose words are the same in both languages, so that they look only re-spelled and are not: (language, line).
REALLY_SO = frozenset({("kn", 1), ("te", 1), ("kn", 216), ("te", 216), ("hi", 445)})  # 445 is a verse in Hindi, as the book has it

SHORT_VOWELS = str.maketrans("ऎऒॆॊ", "एओेो")
AS_TAMIL_WRITES = str.maketrans("खगघछजझठडढथदधफबभशषणळऴऱ", "कककचचचटटटतततपपपससनललर")


def in_devanagari(text, language):
    """Each letter moved to its place in Devanagari: the Indian scripts are laid out alike."""
    script = LANGUAGES[language].script
    moved = "".join(
        chr(ord(letter) - script.start + DEVANAGARI_START) if ord(letter) in script else letter
        for letter in JOINERS.sub("", text)
    )
    return moved.translate(SHORT_VOWELS)


def _likeness(one, other):
    return SequenceMatcher(None, one, other, autojunk=False).ratio()


def looks_respelled(text, marathi, language, names=(), original="mr"):
    """Whether `text` is only the author's line in other letters. Words that are names are left out of the measure."""
    in_text = [w for w in WORD.findall(text) if not any(spelling_pattern(n, language).search(w) for n in names)]
    in_marathi = [w for w in WORD.findall(marathi) if not any(w.startswith(form) for n in names for form in n.stands_as)]
    ours, theirs = in_devanagari("".join(in_text), language), in_devanagari("".join(in_marathi), original)
    if language == "ta":
        ours, theirs = ours.translate(AS_TAMIL_WRITES), theirs.translate(AS_TAMIL_WRITES)
    return bool(ours and theirs) and _likeness(ours, theirs) >= MOST_ALIKE[language]


def everyday_marathi_word(text, language):
    for word in WORD.findall(in_devanagari(text, language)):
        if word in EVERYDAY_MARATHI:
            return word
    return None


VOWEL_SIGNS = "[%s-%s]"  # the vowel signs of a script, AA to AU: the same places in every Indian script's block
FIRST_SIGN, LAST_SIGN = 0x3E, 0x4C


def two_vowel_signs(text, language):
    """Whether a letter carries two vowel signs, which is no letter in any script. Two that Unicode writes as one are one."""
    script = LANGUAGES[language].script
    if not script:
        return False
    sign = VOWEL_SIGNS % (chr(script.start + FIRST_SIGN), chr(script.start + LAST_SIGN))
    return re.search(sign * 2, unicodedata.normalize("NFC", text)) is not None


def fault_in(number, text, language, marathi, names):
    """What is wrong with the translation of one line, as a sentence the model can be told, or None. `marathi`: the lines as they were written, which in
    another book is not Marathi; the line's number says in which."""
    tongue, original = LANGUAGES[language], book_of(number).original
    if not text.strip():
        return "the line was empty"
    foreign = foreign_letter(text, tongue)
    if foreign is None and language != "en":
        foreign = next((letter for letter in text if letter.isascii() and letter.isalpha()), None)
    if foreign is not None:
        return f"it held a letter of another script ({foreign}); write every word in the {tongue.script_name} script"
    if not has_own_letter(text, tongue):
        return f"it held no word in the {tongue.script_name} script"
    if two_vowel_signs(text, language):
        return "a letter in it carried two vowel signs"
    wrong = spelled_wrong(number, text, language, marathi, names)
    if wrong is not None:
        return f"the name {wrong.spelled[original]} must stand in it, written {wrong.spelled[language]}"
    if language != "en" and (language, number) not in REALLY_SO:
        here = [name for name in names if any(form in marathi[number] for form in name.stands_as)]
        word = everyday_marathi_word(text, language) if language in ("hi", "gu", "bn") else None
        if word is not None or looks_respelled(text, marathi[number], language, here, original):
            return f"it was {LANGUAGES[original].name} in {tongue.script_name} letters, not {tongue.name}; translate it into {tongue.name}"
    return None
