"""An answer in writing for whoever does not read English. It is written and proved in English, and only what is proved comes here, to be put into
the reader's language. Code looks at the names, and the model that checks looks whether both say the same; an answer that does not is not shown.
"""

import logging

from book.languages import LANGUAGES
from book.names import load_names, spelling_pattern
from worker.checks import yes_or_no
from worker.whose_mother import calls_her_ours
from worker.writer import can_be_spoken

log = logging.getLogger(__name__)

TRIES = 2
SAME = 0.5

PUT_INTO = """\
Below stands, in English, the answer to a reader's question about a book. Put it into {language}, in plain words as people
speak, every word in the {script} script, names too. The answer is right as it stands: add nothing and leave nothing out.
Whoever does something in the English does the same in {language}, to the same person; "his", "her" and "their" stay with
the same person. Write the {language} only.
{names}
The answer: {answer}
"""
NAMES = "\nThese names are spelled so: {spelled}\n"
SAYS_THE_SAME = (
    'In English: "{english}" In {language}: "{text}" Do both say the same: the same people, each doing the same, to the same '
    "people, with nothing more and nothing less?"
)


def asked_to_put(english, language):
    """The messages for the model that writes. The names that stand in the answer are given as the book spells them."""
    into, names = LANGUAGES[language], _names_in(english, "en")
    spelled = ", ".join(f"{name.spelled['en']}: {name.spelled[language]}" for name in names)
    told = NAMES.format(spelled=spelled) if names else ""
    text = PUT_INTO.format(language=into.name, script=into.script_name, names=told, answer=english)
    return [{"role": "user", "content": text}]


async def put_into(english, language, state, write, check):
    """The answer in this language, or None if it did not come right in two tries. `write(messages)` gives the model's text;
    `check(state, questions)` what the checking model says. `state`: who is who, and the lines."""
    for _ in range(TRIES):
        text = await write(asked_to_put(english, language))
        if fault := _fault_of(text, english, language):
            log.info("an answer did not come right into %s: %s", language, fault)
            continue
        asked = SAYS_THE_SAME.format(english=english, language=LANGUAGES[language].name, text=text)
        if (await check(state, {"same": yes_or_no(asked)}))["same"].noul >= SAME:
            return text
        log.info("an answer did not come right into %s: it says something else", language)
    return None


def _fault_of(text, english, language):
    """What code sees wrong with it, without its words, or None."""
    if not can_be_spoken(text, language):
        return "letters"
    if calls_her_ours(text, language):
        return "whose mother"
    if set(_names_in(text, language)) != set(_names_in(english, "en")):
        return "names"
    return None


def _names_in(text, language):
    """The names of the book in it. One that is the beginning of another (Bhau, Bhaurao) counts only where it stands for itself."""
    found = [name for name in load_names() if spelling_pattern(name, language).search(text)]
    return [name for name in found if not any(_begins(name, other, language) for other in found)]


def _begins(name, other, language):
    one, two = name.spelled[language], other.spelled[language]
    return name is not other and len(one) < len(two) and two.startswith(one)
