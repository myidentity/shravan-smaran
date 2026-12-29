"""A name of the story that the ear misheard, put right by code. The model that puts a remark into English often keeps the
misspelling, and an English remark is not written anew at all.
"""

import re

from book.names import load_names

IN_THE_STORY = ("person", "god", "place")  # kinds in the names file
MISHEARD = {"sham": "Shyam", "siam": "Shyam", "shyama": "Shyam", "bhawrao": "Bhaurao"}
SHORT = 4  # letters: a name as short as this has everyday words beside it ("Ram": "ran")
SHORTEST = 3
OF_NO_EVENING = re.compile(r"(?<![\w\u0900-\u097f])शाम(?=\s+(?:ने|की (?:माँ|मां|अम्मा|मम्मी|माता)|के (?:पिता|पिताजी|पापा|बाबूजी))(?![\w\u0900-\u097f]))")
A_WORD = re.compile(r"[A-Za-z]+")
AN_ARTICLE = re.compile(r"\b(?:a|an|the)\s+$", re.IGNORECASE)
A_BEGINNING = re.compile(r"(?:^|[.!?:]\s*|[\"“])$")


def story_names(but=()):
    """The people and places of the book, in English spelling. `but`: without these, which somebody has not met yet (`worker/not_met.py`)."""
    return [name.spelled["en"] for name in load_names() if name.kind in IN_THE_STORY and name not in but]


def everyday_words(lines):
    """Words that the book writes small: they are no misheard names."""
    return frozenset(word for line in lines for word in A_WORD.findall(line) if word.islower())


def put_names_right(text, names, everyday=frozenset(), leave=()):
    """The text with the names of the story spelled as the book spells them. `leave`: the names of the people who talk."""
    stays = {word for name in (*names, *leave) for word in name.split()}

    def right(found):
        word, before = found[0], text[: found.start()]
        if word in stays:
            return word
        if word.lower() in MISHEARD:
            return word if AN_ARTICLE.search(before) else MISHEARD[word.lower()]
        if word.lower() in everyday:
            return word
        near = [name for name in names if _is_near(word, name, before)]
        return near[0] if len(near) == 1 else word

    return A_WORD.sub(right, text)


def sure_names(heard, language):
    """What the ear wrote in Hindi, with "शाम", the evening, as "श्याम" where it can be nothing else: an evening has no mother and does nothing. "शाम को" may be either, and stays."""
    return OF_NO_EVENING.sub("श्याम", heard) if language == "hi" else heard


def _is_near(word, name, before):
    if not _one_letter_off(word.lower(), name.lower()):
        return False
    if len(name) > SHORT:
        return True
    if len(name) <= SHORTEST and len(word) <= len(name):
        return False
    return word[0].isupper() and not A_BEGINNING.search(before)


def _one_letter_off(one, other):
    """One letter changed, left out or put in."""
    if abs(len(one) - len(other)) > 1 or one == other:
        return False
    start = next((place for place, (a, b) in enumerate(zip(one, other)) if a != b), min(len(one), len(other)))
    if len(one) == len(other):
        return one[start + 1 :] == other[start + 1 :]
    longer, shorter = (one, other) if len(one) > len(other) else (other, one)
    return longer[start + 1 :] == shorter[start:]
