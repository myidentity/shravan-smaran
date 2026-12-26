"""A card that was proved in English, put into every other language that can be chosen, text by text (`worker/into_language.py`). What does not come
right in one language is in none: a point goes, a question or a title takes its card along.
"""

from dataclasses import replace

from book.languages import LANGUAGES
from worker.checks import check
from worker.into_language import PUT_INTO, SAYS_THE_SAME, put_into
from worker.of_a_book import from_english
from worker.smaran.given import ENGLISH
from worker.smaran.proved import ENOUGH, SILENT, still_answers, that_can_be_read
from worker.smaran.written import twice, unless_silent
from worker.told import sentences
from worker.writer import write

# `PUT_INTO` speaks of an answer. These two are the same but for what is put, and for how it is to be.
QUESTION_INTO = """\
You translate from English into {language}. You get a question about a story; do not answer it, give the same question in
{language}, in plain words as people speak at home. Use {language} words, never an English word written in {script} letters.
Translate the meaning: who does what to whom stays the same. Give the translation and nothing else, no heading and no name
before it.
"""
TITLE_INTO = """\
You translate from English into {language}. You get the title of a small card about a story; give the same title in
{language}, as short as it is, in plain words as people speak at home. Use {language} words, never an English word written in
{script} letters. Translate the meaning: who does what to whom stays the same. Give the translation and nothing else, no
heading, no name before it and no full stop after it.
"""
# `SAYS_THE_SAME` speaks of people who do something. Measured on ten right translations of questions and ten wrong ones (another person asks, another word
# asks): from 0.5 on it let 6 of the right ones stay, these words let 8, and neither a wrong one, which got 0.37 at most.
ASKS_THE_SAME = 'Two questions about the story: "{english}" and "{text}" Do both ask exactly the same, about the same person?'


async def in_every_language(card, given, night, client, purse, note):
    """The card with each of its texts in every language of `night.ready()`, or None. `note(why)` is told what went, and why."""
    into = _Into([code for code in night.ready() if code != ENGLISH], given, night, client, purse, note)
    question = await into.all(card.question, QUESTION_INTO, "its question", ASKS_THE_SAME)
    title = question and await into.all(_without_a_stop(card.title), TITLE_INTO, "its title")
    if not title:
        return None
    points = [await into.all(point, PUT_INTO, "left out, it") for point in card.points]
    stay = that_can_be_read(card, [n for n, point in enumerate(points) if point], note)
    if len(stay) < ENOUGH:
        note("no point is left")
        return None
    whole = replace(card, question=question, title=_without_a_stop(title), points=tuple(points[n] for n in stay))
    if len(stay) < len(points) and not await still_answers(whole, given, client, purse, note):
        return None
    return whole


def words_for(night, language):
    """What an answer in writing is given of the words file, and the words that only a card is given."""
    given = from_english(sentences(night, language), night.book)
    return {**given, "words": [*given["words"], *given.get("on_cards", [])]}


class _Into:
    """Puts one text after the other into these languages."""

    def __init__(self, languages, given, night, client, purse, note):
        self._languages, self._given, self._night = languages, given, night
        self._client, self._purse, self._note = client, purse, note

    async def all(self, text, task, what, same=SAYS_THE_SAME):
        """{language: text}, or None if it failed in one of them."""
        each = {ENGLISH: text[ENGLISH]}
        for language in self._languages:
            put = put_into(text[ENGLISH], language, words_for(self._night, language), self._given.state, self._write, self._check, task, same, self._night.book)
            each[language] = await unless_silent(put, self._note)
            if each[language] is None:
                said = f": {text[ENGLISH]}" if task == PUT_INTO else ""
                self._note(f"{what} did not come right into {LANGUAGES[language].name}{said}")
                return None
        return each

    async def _write(self, messages):
        return await twice(lambda: write(self._client, self._purse, messages), SILENT)

    async def _check(self, state, questions):
        return await twice(lambda: check(self._client, self._purse, state, questions), SILENT)


def _without_a_stop(title):
    return {language: text.rstrip(".।") for language, text in title.items()}
