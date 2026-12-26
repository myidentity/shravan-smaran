"""An answer in writing for whoever does not read English. It is written and proved in English, and only what is proved comes here, to be put into
the reader's language. Code looks at the names, and the model that checks looks whether both say the same; an answer that does not is not shown.
"""

import logging
import re

from book.languages import LANGUAGES
from book.names import load_names, spelling_pattern
from book.other_books import without_their_names
from worker.checks import yes_or_no
from worker.whose_mother import calls_her_ours
from worker.writer import can_be_spoken

log = logging.getLogger(__name__)

TRIES = 2
SAME = 0.5

PUT_INTO = """\
You translate from English into {language}. You get an answer about a story; give the same in {language}, in plain words as
people speak at home. Use {language} words, never an English word written in {script} letters. Translate the meaning of
every sentence: who does what to whom stays the same. Give the translation and nothing else, no heading and no name before
it.
"""
SPELLED = "These are written so: {spelled}.\n"
SAYS_THE_SAME = (
    'In English: "{english}" In {language}: "{text}" Do both say the same: the same people, each doing the same, to the same '
    "people, with nothing more and nothing less?"
)


def asked_to_put(english, language, given, task=PUT_INTO):
    """The messages for the model that writes. `given`: what the words file of the language holds for this: some of the book's words,
    and examples. The names that stand in the answer are given as the book spells them. `task`: what is said of a text that is no answer."""
    into = LANGUAGES[language]
    names = [f"{name.spelled['en']} = {name.spelled[language]}" for name in names_in_it(english, "en")]
    spelled = [*names, *(f"{word} = {theirs}" for word, theirs, _ in _words_in(english, given))]
    task = task.format(language=into.name, script=into.script_name) + (SPELLED.format(spelled=", ".join(spelled)) if spelled else "")
    messages = [{"role": "system", "content": task}]
    for one, same in given["examples"]:
        messages += [{"role": "user", "content": one}, {"role": "assistant", "content": same}]
    return [*messages, {"role": "user", "content": english}]


async def put_into(english, language, given, state, write, check, task=PUT_INTO, same=SAYS_THE_SAME):
    """The answer in this language, or None if it did not come right in two tries. `given`, `task`: see `asked_to_put`. `write(messages)` gives
    the model's text; `check(state, questions)` what the checking model says. `state`: who is who, and the lines. `same`: what the
    checking model is asked of the two."""
    for _ in range(TRIES):
        text = await write(asked_to_put(english, language, given, task))
        if fault := _fault_of(text, english, language, given):
            log.info("an answer did not come right into %s: %s", language, fault)
            continue
        asked = same.format(english=english, language=LANGUAGES[language].name, text=text)
        if (await check(state, {"same": yes_or_no(asked)}))["same"].noul >= SAME:
            return text
        log.info("an answer did not come right into %s: it says something else", language)
    return None


def _fault_of(text, english, language, given):
    """What code sees wrong with it, without its words, or None."""
    if not can_be_spoken(text, language):
        return "letters"
    if "\n" in text or (":" in text and ":" not in english):
        return "a heading"
    if calls_her_ours(text, language):
        return "whose mother"
    if set(names_in_it(text, language)) != set(names_in_it(english, "en")):
        return "names"
    if not all(re.search(as_it_stands, text) for _, _, as_it_stands in _words_in(english, given)):
        return "a word of the book"
    return None


def _words_in(english, given):
    """The words of the book in it that a model puts into another one: a banyan became a neem tree."""
    english = english.replace("'", "’")  # as the rows write it
    return [row for row in given["words"] if re.search(rf"\b{row[0]}", english, re.IGNORECASE)]


def names_in_it(text, language):
    """The names of the book in it. The longest is looked for first, so that Bhaurao is no Bhau, and Bhau beside him is one. A writer of the shelf is nobody of the story."""
    found, text = [], without_their_names(text, language)
    for name in sorted(load_names(), key=lambda one: -len(one.spelled[language])):
        pattern = spelling_pattern(name, language)
        if pattern.search(text):
            found.append(name)
            text = pattern.sub(" ", text)
    return found
