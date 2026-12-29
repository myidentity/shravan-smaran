"""The eight languages of the app, and the check that a text keeps to one language's script."""

import unicodedata
from dataclasses import dataclass

# The Unicode blocks of the Indian scripts, Devanagari to Malayalam, lie side by side.
INDIAN_SCRIPTS = range(0x0900, 0x0D80)

# The danda and the double danda sit in the Devanagari block, but every Indian script ends a sentence with them.
DANDAS = frozenset("\u0964\u0965")

# Two letters of the Bengali block that only Assamese uses.
ASSAMESE = frozenset("\u09f0\u09f1")

DEVANAGARI = range(0x0900, 0x0980)
BENGALI = range(0x0980, 0x0A00)
GUJARATI = range(0x0A80, 0x0B00)
TAMIL = range(0x0B80, 0x0C00)
TELUGU = range(0x0C00, 0x0C80)
KANNADA = range(0x0C80, 0x0D00)
NO_INDIAN_SCRIPT = range(0)


@dataclass(frozen=True)
class Language:
    code: str  # as the app writes it: "kn"
    name: str  # in English: "Kannada"
    sarvam_code: str  # as Sarvam's speech wants it: "kn-IN"
    script_name: str  # as a model is told it: "Kannada"
    script: range  # the Unicode block of its own script; empty for English


LANGUAGES = {
    language.code: language
    for language in (
        Language("mr", "Marathi", "mr-IN", "Devanagari", DEVANAGARI),
        Language("en", "English", "en-IN", "Latin", NO_INDIAN_SCRIPT),
        Language("kn", "Kannada", "kn-IN", "Kannada", KANNADA),
        Language("hi", "Hindi", "hi-IN", "Devanagari", DEVANAGARI),
        Language("ta", "Tamil", "ta-IN", "Tamil", TAMIL),
        Language("te", "Telugu", "te-IN", "Telugu", TELUGU),
        Language("bn", "Bengali", "bn-IN", "Bengali", BENGALI),
        Language("gu", "Gujarati", "gu-IN", "Gujarati", GUJARATI),
    )
}


EVERYWHERE = ("en", "kn")  # everything of the app is here in these two: a book or a part that lacks one of them is here for nobody
BESIDE = ("hi",)  # and these may be offered beside them (`server/limits.py`, `languages`): what lacks one of these is only not here for whoever reads it


def foreign_letter(text, language):
    """The first letter of `text` that belongs to another script than the language's own, or None.

    Latin letters, digits, punctuation and the danda pass in every language.
    For English every letter that is not Latin is foreign.
    """
    for character in text:
        if character in DANDAS or character.isascii() or not _is_letter(character):
            continue
        if character in ASSAMESE:
            return character
        if ord(character) not in language.script and not unicodedata.name(character, "").startswith("LATIN"):
            return character
    return None


def _is_letter(character):
    """Letters, and the vowel signs and other marks that are written on them."""
    return unicodedata.category(character) in ("Lu", "Ll", "Lt", "Lo", "Mn", "Mc") or ord(character) in INDIAN_SCRIPTS


def has_own_letter(text, language):
    """Whether `text` holds at least one letter of the language's own script (for English: a Latin letter)."""
    if language.script:
        return any(ord(character) in language.script for character in text)
    return any(character.isascii() and character.isalpha() for character in text)
