"""The other languages of a card, put back into English by a machine and held against the English they were made from, so that somebody who does not
read them can look. It is no reader: what it finds nothing in has still been read by nobody.
"""

import asyncio

from book.languages import LANGUAGES
from book.prices import sarvam_105b_cost
from book.sarvam import NO_RETRIES_BY_THE_KIT, Plain
from book.translate import MODEL, NO_THINKING, checked, most_it_can_cost
from worker.asking import asked
from worker.checks import check, yes_or_no
from worker.into_language import SAME, SAYS_THE_SAME, names_in_it
from worker.smaran.given import ENGLISH
from worker.smaran.proved import SILENT
from worker.smaran.written import twice, unless_silent

BACK = (
    "You are given a short text in {language} about a story. Say in English what it means: translate it, do not spell its words in English letters. "
    "Answer with the English and nothing else."
)
NAMES = " The names in it: {names}."
MOST_TOKENS_OUT = 300
# A question that came back. Measured on ten that were right and ten that asked something else: these got 0.14 at most, nine of the right ones 0.32 and more.
ASKS_THE_SAME = 'Two questions about the story. In English: "{english}" In {language}: "{text}" Do both ask the same thing, about the same person?'
SAME_QUESTION = 0.25


async def read_back(card, given, client, purse):
    """[{language, part, text, back, same, found}], one for each text that is not English. `same`: how likely both say the same. `found`: they do
    not, or nothing that can be used came back."""
    rows = []
    for language in card.question:
        for part, text in texts_of(card):
            if language != ENGLISH:
                back = await unless_silent(twice(lambda text=text, language=language: _into_english(text[language], language, client, purse), SILENT))
                words, enough = (ASKS_THE_SAME, SAME_QUESTION) if part == "question" else (SAYS_THE_SAME, SAME)
                same = await _same(words, text[ENGLISH], back, given, client, purse) if back else None
                row = {"language": language, "part": part, "text": text[language], "back": back, "same": same}
                rows.append(row | {"found": same is None or same < enough})
    return rows


def texts_of(card):
    """[(what it is, {language: text})] of everything that a model wrote on a card."""
    return [("question", card.question), ("title", card.title), *(("point", point) for point in card.points)]


def _request_for(text, language):
    names = ", ".join(f"{name.spelled[language]} = {name.spelled[ENGLISH]}" for name in names_in_it(text, language))
    task = BACK.format(language=LANGUAGES[language].name) + (NAMES.format(names=names) if names else "")
    messages = [{"role": "system", "content": task}, {"role": "user", "content": text}]
    return {"model": MODEL, "reasoning_effort": NO_THINKING, "max_tokens": MOST_TOKENS_OUT, "messages": messages}


async def _into_english(text, language, client, purse):
    request = _request_for(text, language)
    with purse.take(MODEL, most_it_can_cost(request)) as entry:
        answer = await asked(lambda: client.chat.completions(**request, request_options=NO_RETRIES_BY_THE_KIT))
        if answer.usage:  # else it stays in the ledger at the most it can have cost
            tokens = answer.usage.prompt_tokens, answer.usage.completion_tokens
            entry.settle(f"{tokens[0]} + {tokens[1]} tokens", sarvam_105b_cost(*tokens))
    if not answer.choices or answer.choices[0].finish_reason == "length":
        raise Plain("The answer did not come whole.")
    return checked(answer.choices[0].message.content, LANGUAGES[ENGLISH])


async def _same(words, english, back, given, client, purse):
    asked_for = words.format(english=english, language=LANGUAGES[ENGLISH].name, text=back)
    looks = await unless_silent(twice(lambda: check(client, purse, given.state, {"same": yes_or_no(asked_for)}), SILENT))
    return round(looks["same"].noul, 3) if looks else None
