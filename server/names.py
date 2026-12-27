"""A name as somebody typed it, made fit to be shown on everybody's page."""

import unicodedata

LONGEST = 40
LONGEST_ABOUT = 80  # letters of what a club is for

# Between two letters these two decide how the letters are drawn, in Kannada and in a joined picture. They stay.
JOINERS = frozenset("\u200c\u200d")

# Letters, marks and symbols by their kind, but nothing of them is seen.
UNSEEN = frozenset("\u034f\u115f\u1160\u17b4\u17b5\u2800\u3164\uffa0") | {
    chr(code) for span in (range(0x180B, 0x1810), range(0xFE00, 0xFE10), range(0xE0100, 0xE01F0)) for code in span
}


def clean_name(typed):
    """The name to keep: on one line, at most 40 characters, and empty if there is nothing in it to see."""
    return _on_one_line(typed, LONGEST)


def clean_about(typed):
    """What a club is for, in one sentence, or None where nothing was said."""
    return (_on_one_line(typed, LONGEST_ABOUT) or None) if isinstance(typed, str) else None


def _on_one_line(typed, longest):
    kept = "".join(character for character in typed if character.isspace() or _can_be_shown(character))
    line = " ".join(kept.split())[:longest].strip()
    return line if any(_is_seen(character) for character in line) else ""


def _can_be_shown(character):
    """Not a control character, half a character, or one that turns the text around it to run backwards."""
    return character in JOINERS or unicodedata.category(character)[0] != "C"


def _is_seen(character):
    return unicodedata.category(character)[0] in "LNMPS" and character not in UNSEEN
