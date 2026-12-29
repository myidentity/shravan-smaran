"""Which names of the story stand in what somebody wrote: with certainty, so that nothing is taken for one that is none, and loosely, so that none is missed. Of a letter (`letters.py`) and of what
is said aloud (`aloud.py`) both are asked.
"""

import re

from book.names import JOINERS, LETTERS, load_names, spelling_pattern

ENGLISH = "en"
# In the names file these are also words of every day in some language ("मांग" is a demand): with an ending they are not taken for a name.
ALSO_WORDS = ("office", "community")
# {language: names that are such words in it as they stand there}: "धर्म" is Dharma, and what one believes; "मांग" is Mang, and what somebody asks for. There they are never taken for the name.
EVERYDAY = {"hi": ("Dharma", "Mang")}


def as_a_word(name):
    """The name where it begins a word. In Latin letters it ends there too, or before an 's; an Indian language puts an ending on it."""
    name = JOINERS.sub("", name.strip())
    ends = rf"(?![{LETTERS}])" if name.isascii() else ""
    return rf"(?<![{LETTERS}]){re.escape(name)}{ends}"


def names_of_the_story(text, languages):
    """The names that surely stand in it: Ram is not in "ramble", nor in the Kannada word for comfort. The longest is looked for first."""
    text, found = JOINERS.sub("", text), set()
    for name in sorted(load_names(), key=lambda one: -len(one.spelled[ENGLISH])):
        for language in languages:
            if name.spelled[ENGLISH] in EVERYDAY.get(language, ()):
                continue
            whole = language == ENGLISH or name.kind in ALSO_WORDS
            ends = rf"(?:['’]?s)?(?![{LETTERS}])" if whole else ""
            pattern = re.compile(rf"(?<![{LETTERS}])(?:{spelling_pattern(name, language).pattern}){ends}", re.IGNORECASE)
            text, times = pattern.subn(" ", text)
            if times:
                found.add(name)
    return found


def names_that_may_stand_in(text, languages):
    """Also as a part of a word: a name is not missed because of its ending, nor Ram beside the Ramayana."""
    text = JOINERS.sub("", text)
    return {name for name in load_names() if any(spelling_pattern(name, language).search(text) for language in languages)}
