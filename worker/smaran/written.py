"""The cards as the model writes them: asked for in a shape, and read by code that believes nothing of it."""

import asyncio
import json
import re
from dataclasses import dataclass

from book.languages import LANGUAGES
from book.sarvam import NotBilled, Plain
from worker.asking import OutOfMoney
from worker.of_a_book import of, takes_for_ours
from worker.writer import can_be_spoken, write

MOST_TOKENS_OUT = 2600  # six cards in English, each with a line as it was written
SILENT = 60.0  # seconds after which a request counts as broken off
FEWEST_POINTS, MOST_POINTS = 2, 3
SENTENCE = re.compile(r"\S.*?[.!?।]['\"’”)]*(?=\s|$)|\S.*$")


@dataclass(frozen=True)
class Card:
    """`question`, `title` and each of `points`, a sentence, is {language: text}. `line` and `words` are the quote."""

    question: dict
    title: dict
    points: tuple
    line: int
    words: str

    def texts(self, language):
        return [text[language] for text in (self.question, self.title, *self.points)]


async def cards_for(given, client, purse, left_out=lambda card, why: None):
    """The cards, whole and in their scripts. Raises Plain when they do not come so. `left_out(card, why)` is told of one that is not given."""
    text, cards = await _whole(given, given.to_write, client, purse)
    if said := next(filter(None, (_ours(card, given.book) for card in cards)), None):
        names = " and ".join(LANGUAGES[code].name for code in given.languages)
        fault = of(given.book).once_more.format(said=said, language=names)
        again = [*given.to_write, {"role": "assistant", "content": text}, {"role": "user", "content": fault}]
        _, cards = await _whole(given, again, client, purse)
    for card in cards:
        if said := _ours(card, given.book):
            left_out(card, f'it says "{said}"')
    return [card for card in cards if not _ours(card, given.book)]


async def _whole(given, messages, client, purse):
    """The model's answer, and the cards in it. If a part is missing or the request broke off, it is asked once more."""
    shape = _shape(given.count, given.languages)

    async def ask():
        text = await write(client, purse, messages, MOST_TOKENS_OUT, shape)
        cards = read_cards(text, given)
        if cards is None:
            raise Plain("The cards did not come whole.")
        return text, cards

    return await twice(ask, SILENT)


async def twice(ask, silent):
    """What did not come, or not whole, is asked for once more. A refusal is not: `asked` has tried again already."""
    try:
        return await asyncio.wait_for(ask(), silent)
    except (OutOfMoney, NotBilled):
        raise
    except (Plain, TimeoutError):
        return await asyncio.wait_for(ask(), silent)


async def unless_silent(answer, note=lambda why: None):
    """What it gives, or None if Sarvam was silent or broke off twice. A refusal and the end of the money are raised."""
    try:
        return await answer
    except (OutOfMoney, NotBilled):
        raise
    except (Plain, TimeoutError):
        note("Sarvam gave no answer, twice")
        return None


def _ours(card, book):
    """The words by which a card makes somebody of the book the reader's own, or None."""
    return next((said for code in card.title for text in card.texts(code) if (said := takes_for_ours(text, code, book))), None)


# The shape, and reading it


def _shape(count, languages):
    text = {"type": "string"}
    each = _object({code: text for code in languages})
    card = {
        "question": each,
        "title": each,
        "points": {"type": "array", "minItems": FEWEST_POINTS, "maxItems": MOST_POINTS, "items": each},
        "quote": _object({"line": {"type": "integer"}, "words": text}),
    }
    return _object({"cards": {"type": "array", "minItems": count, "maxItems": count, "items": _object(card)}})


def _object(parts):
    return {"type": "object", "properties": parts, "required": list(parts), "additionalProperties": False}


def read_cards(text, given):
    """All the cards that were asked for, or None if anything of them is missing or not in its script."""
    try:
        cards = [_card(card, given.languages) for card in json.loads(text)["cards"]]
    except (ValueError, KeyError, TypeError, AttributeError):
        return None
    return cards if len(cards) == given.count else None


def _card(card, languages):
    points = tuple(_each(point, languages) for point in card["points"])
    line, words = card["quote"]["line"], card["quote"]["words"]
    if not FEWEST_POINTS <= len(points) <= MOST_POINTS or type(line) is not int:
        raise ValueError("not a card")
    sentences = tuple(one for point in points for one in _sentences(point))
    return Card(_each(card["question"], languages), _each(card["title"], languages), sentences, line, words.strip())


def _sentences(point):
    """The model packs up to three sentences into one point. Each stands by itself here, so that a wrong one takes no other with
    it; where the languages do not have the same number of them, nobody knows which belongs to which, and they stay together."""
    by_language = {code: SENTENCE.findall(text) for code, text in point.items()}
    if len({len(sentences) for sentences in by_language.values()}) != 1:
        return [point]
    return [dict(zip(by_language, together)) for together in zip(*by_language.values())]


def _each(text, languages):
    """One text in each language, on one line."""
    each = {code: " ".join(text[code].split()) for code in languages}
    if not all(can_be_spoken(words, code) for code, words in each.items()):
        raise ValueError("not in its script")
    return each
