"""An answer that is read: its words, the line of the book under it, and the word at which it can be heard. The same for a typed
question and for one that is asked aloud by somebody who reads.
"""

import logging
import secrets

from worker.judge import ANSWER, NO_CHECK, place_of
from worker.notebook import Answered
from worker.told import sentences

log = logging.getLogger(__name__)

SOUND_BYTES = 32  # of chance in the word of a sound's address: nobody finds one by trying


async def answer_in_writing(judge, night, notebook, ask, question, text):
    """Find the answer to a question that stands in the store, write it down there, and give what the page is told of it. Raises
    OutOfMoney, or what goes wrong with the store."""
    answer = await judge.answer(ask, text, ahead=True)
    line, sound = answer.rests_on, None
    if answer.kind == ANSWER:
        line = None if answer.by_the_sheet else await judge.line_under(ask, text, answer.proved)
        sound = secrets.token_urlsafe(SOUND_BYTES)
    _write(notebook, question, answer.kind, answer.text, line and line.line, sound)
    return as_told(night, ask, notebook.answered(question)) | place_of(answer)


def without_an_answer(night, notebook, ask, question):
    """The fixed sentence for a question that could not be looked up, written down like an answer. If the store is what is wrong, she
    is told all the same, and not left waiting."""
    sentence = sentences(night, ask.language)[NO_CHECK]
    try:
        _write(notebook, question, NO_CHECK, sentence, None, None)
    except Exception as problem:
        log.error("question %s: not even that could be stored: %s", question, type(problem).__name__)
    return as_told(night, ask, Answered(NO_CHECK, sentence))


def as_told(night, ask, answered):
    """What the page is told of an answer that stands in the store. The line's words are the book's own, in her language."""
    book = night.line(ask.language, answered.rests_on)
    return {"kind": answered.kind, "text": answered.text, "book": book, "sound": answered.sound}


def _write(notebook, question, *answer):
    if not notebook.write_answer(question, *answer):
        raise LookupError("the question has an answer already")
