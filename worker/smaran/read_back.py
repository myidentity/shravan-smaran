"""The other languages of a card, put back into English by a machine and held against the English they were made from, so that somebody who does not
read them can look. It is no reader: what it finds nothing in has still been read by nobody.
"""

import asyncio

from book.languages import LANGUAGES
from book.prices import sarvam_105b_cost
from book.sarvam import NO_RETRIES_BY_THE_KIT, Plain
from book.translate import MODEL, checked, most_it_can_cost, request_for
from worker.asking import asked
from worker.checks import check, yes_or_no
from worker.into_language import SAME, SAYS_THE_SAME
from worker.smaran.given import ENGLISH
from worker.smaran.proved import SILENT
from worker.smaran.written import twice, unless_silent


async def read_back(card, given, client, purse):
    """[{language, part, text, back, same, found}], one for each text that is not English. `same`: how likely both say the same. `found`: they do
    not, or nothing that can be used came back."""
    rows = []
    for language in card.question:
        for part, text in texts_of(card):
            if language != ENGLISH:
                back = await unless_silent(twice(lambda text=text, language=language: _into_english(text[language], client, purse), SILENT))
                same = await _same(text[ENGLISH], back, given, client, purse) if back else None
                row = {"language": language, "part": part, "text": text[language], "back": back, "same": same}
                rows.append(row | {"found": same is None or same < SAME})
    return rows


def texts_of(card):
    """[(what it is, {language: text})] of everything that a model wrote on a card."""
    return [("question", card.question), ("title", card.title), *(("point", point) for point in card.points)]


async def _into_english(text, client, purse):
    request = request_for(text, LANGUAGES[ENGLISH])
    with purse.take(MODEL, most_it_can_cost(request)) as entry:
        answer = await asked(lambda: client.chat.completions(**request, request_options=NO_RETRIES_BY_THE_KIT))
        if answer.usage:  # else it stays in the ledger at the most it can have cost
            tokens = answer.usage.prompt_tokens, answer.usage.completion_tokens
            entry.settle(f"{tokens[0]} + {tokens[1]} tokens", sarvam_105b_cost(*tokens))
    if not answer.choices or answer.choices[0].finish_reason == "length":
        raise Plain("The answer did not come whole.")
    return checked(answer.choices[0].message.content, LANGUAGES[ENGLISH])


async def _same(english, back, given, client, purse):
    asked_for = SAYS_THE_SAME.format(english=english, language=LANGUAGES[ENGLISH].name, text=back)
    looks = await unless_silent(twice(lambda: check(client, purse, given.state, {"same": yes_or_no(asked_for)}), SILENT))
    return round(looks["same"].noul, 3) if looks else None
