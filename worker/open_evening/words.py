"""A turn's English in another language, on the road of a card: written, looked at by code, and held against the English by the checking model."""

from book.sarvam import Plain
from worker.checks import check
from worker.into_language import put_into
from worker.smaran.languages import words_for
from worker.smaran.proved import SILENT
from worker.smaran.read_back import back_in_english
from worker.smaran.written import twice
from worker.writer import write


# What the checking model is told beside the two sentences. With the story's lines before it, it held right translations for wrong ones: nobody there has a
# grandmother, and the book has it another way than one who remembers it wrong (0.08 to 0.45). With this alone right ones got 0.65 to 0.95, and wrong ones 0.03 to
# 0.76: a hand in the place of a leg passed. So each turn is put back into English too, for whoever makes them to read beside the English.
OF_THE_STORY = "Friends talk after a story. Shyam is a boy in it.\n"
OF_THEIR_OWN = "Friends talk after a story. One of them tells of their own life.\n"


async def into_the_others(english, language, night, client, purse, note):
    """The words, sentence for sentence. Raises Plain where they do not come right: then the English must be said more simply."""

    async def writes(messages):
        return await twice(lambda: write(client, purse, messages), SILENT)

    async def checks(state, questions):
        return await twice(lambda: check(client, purse, state, questions), SILENT)

    about = OF_THE_STORY if night.names_somebody(english, "en") else OF_THEIR_OWN
    put = await put_into(english, language, words_for(night, language), about, writes, checks)
    if put is None:
        raise Plain(f"This did not come right into {language}: {english}")
    note(f"{language}: {put}\n    back: {await back_in_english(put, language, night, client, purse)}\n    it was: {english}")
    return put
