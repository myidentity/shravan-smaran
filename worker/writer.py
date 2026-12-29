"""The answer: written by Sarvam's chat model, whole and at once, and looked at before it may be spoken."""

import re
import unicodedata

from book.languages import LANGUAGES, foreign_letter, has_own_letter
from book.prices import conversations_cost
from book.sarvam import NO_RETRIES_BY_THE_KIT, Plain
from worker.asking import asked, size

MODEL = "sarvam-105b-conversations"
NO_THINKING = None  # must be sent: left out, the model thinks first and she waits
# A word that is written with a full stop although the sentence goes on: a title, or an initial (in Kannada a letter with its sign; in Hindi one of these, for "है." and "थी." end a sentence).
SHORTENED = re.compile(r"(?:^|[\s(“\"])(?:डॉ|श्री|श्रीमती|सुश्री|पं|प्रो|स्व|ए|बी|सी|डी|ई|एफ|एफ़|एच|जे|के|एल|एम|एन|ओ|पी|आर|एस|टी|यू|वी|वि|पु|पां|प्र|[क-ह]|Mr|Mrs|Ms|Dr|Prof|St|Sri|Shri|Smt|[A-Z]|e\.g|i\.e|ಡಾ|ಶ್ರೀ|ಶ್ರೀಮತಿ|[ಅ-ಹ][ಾ-ೌ]?)$")
MOST_TOKENS_OUT = 400  # forty words, in a script that takes several tokens a word


class NotWhole(Plain):
    """The model came to the end of its tokens before the end of its answer, or gave none."""


async def write(client, purse, messages, most_out=MOST_TOKENS_OUT, shape=None):
    """The model's answer to these messages, as it came. With `shape`, a JSON Schema, it is JSON of just that shape."""
    most = conversations_cost(size(*(message["content"] for message in messages)), most_out)
    forced = {"response_format": {"type": "json_schema", "json_schema": {"name": "answer", "schema": shape, "strict": True}}}
    with purse.take(MODEL, most) as entry:
        answer = await asked(
            lambda: client.chat.completions(
                model=MODEL,
                messages=messages,
                reasoning_effort=NO_THINKING,
                temperature=0.2,
                max_tokens=most_out,
                request_options=NO_RETRIES_BY_THE_KIT,
                **(forced if shape else {}),
            )
        )
        tokens_in, tokens_out = answer.usage.prompt_tokens, answer.usage.completion_tokens
        entry.settle(f"{tokens_in} + {tokens_out} tokens", conversations_cost(tokens_in, tokens_out))
    if not answer.choices or answer.choices[0].finish_reason == "length":
        raise NotWhole("The answer did not come whole.")
    return (answer.choices[0].message.content or "").strip()


def without_sentence(text, sentence):
    """The text without this sentence, however often it stands there as one of its own, or at the end in any way; empty if there is
    nothing else. The model puts it into answers although it is told not to, and writes ' where we write ’."""
    said = re.escape(sentence.rstrip(".।")).replace("’", "['’]")
    text = re.sub(rf"(?:^|(?<=[.!?।”\"])\s+){said}[.।](?=\s)", "", text)
    return re.sub(rf"(?:\s*{said}[.।]?)+\s*$", "", text).lstrip()


def first_sentence(text):
    """The text up to the first . ! ? or । that ends a sentence: a space follows, no quotation is open, and the word before is no
    title or initial. The whole text if there is only one."""
    for end in re.finditer(r"[.!?।]+(?=\s+\S)", text):
        first = text[: end.end()]
        quotes = first.count("“") - first.count("”") + first.count('"') % 2
        if quotes == 0 and not (end[0] == "." and SHORTENED.search(text[: end.start()])):
            return first
    return text


def can_be_spoken(text, language):
    """Whether the text says something, and says it in the letters of its own language only."""
    language = LANGUAGES[language]
    if not has_own_letter(text, language) or foreign_letter(text, language) is not None:
        return False
    return language.code == "en" or not any(_is_latin(character) for character in text)


def _is_latin(character):
    return character.isalpha() and unicodedata.name(character, "").startswith("LATIN")
