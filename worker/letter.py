"""A letter: a few lines that somebody of a club wrote to the others, put into another reader's language. What the model that writes is asked, and nothing else.

It is not `into_language.PUT_INTO`, which is for an answer about the story, nor `discussion.texts.INTO_ENGLISH`, which reports what somebody said aloud: asked
in those words, a letter's "I" came back as "he". A letter stays its writer's own.
"""

import re

from book.languages import LANGUAGES
from worker.into_language import names_in_it

LETTER = """\
You translate a short message from {source} into {target}. A friend wrote it to friends in a book club who know each
other, after they read a story together. Give her own message in {target}, as she herself would write it to them, in
plain words as people write to friends.

It stays hers: "I" stays "I", "my mother" stays "my mother", "we" stays "we", "you" stays "you". Never tell about the
writer as "he" or "she".
All of it and no more: nothing added, nothing left out, nothing put right even where it is wrong about the story,
nothing softened or made more polite. An emoji stays as it is, where it is. A message of one or two words stays as short.
{names}Give the message in {target} and nothing else: no heading, no quotation marks around it, no note, no word of these
instructions.
"""
SPELLED = "These are written so: {spelled}.\n"
FRIENDS = "First names of friends stay as they stand in the message, letter for letter, whatever the language: {friends}.\n"
ENGLISH = "en"
# A row of the words file that is not handed over where the word is another one: it is an aunt, and it is "I cried", or "we", as the last word of a sentence. "I read this and cried." came back as
# "... and became an aunt." A line break or a heart ends a sentence too.
ANOTHER_WORD = {"aunt": re.compile(r"(?:^|[\s.!?।,])ನಾ[ನವ][ುೂ](?=[^\S\n]|,)[^.!?।\n]*(?<=[\s,])ಅತ್ತೆ(?:ವು)?[^\S\n]*(?:$|[^\w \t,\u0c80-\u0cff])")}
# Letters as people write them, each with the same in the other language. The Kannada was written by the AI that builds this app and read by no reader.
EXAMPLES = {
    ("en", "kn"): [
        ("I missed the first ten minutes, sorry!", "ಮೊದಲ ಹತ್ತು ನಿಮಿಷ ನನಗೆ ತಪ್ಪಿಹೋಯಿತು, ಕ್ಷಮಿಸಿ!"),
        ("My father used to tell us this story.", "ನನ್ನ ಅಪ್ಪ ನಮಗೆ ಈ ಕಥೆ ಹೇಳುತ್ತಿದ್ದರು."),
        ("Thanks!", "ಧನ್ಯವಾದ!"),
    ],
    ("kn", "en"): [
        ("ನನ್ನ ತಂಗಿಗೂ ಈ ಕಥೆ ತುಂಬಾ ಇಷ್ಟ.", "My younger sister likes this story very much too."),
        ("ನಾನು ನಾಳೆ ಬರಲ್ಲ, ನೀವು ಓದಿ.", "I won't come tomorrow, you go ahead and read."),
        ("ಸರಿ", "Okay"),
    ],
}


def asked_to_put_a_letter(text, source, target, words, friends=()):
    """The messages for the model that writes. `source`, `target`: the letter's language and the reader's. `words`: the rows of the words file of whichever of
    the two is not English: a word in English, the book's own for it, and how that stands in a text. `friends`: the first names of the club's people, as
    each was typed; one that stands in the letter is to stay as it is."""
    if source == target:
        raise ValueError("a letter is put into another language than its own")
    names = [f"{name.spelled[source]} = {name.spelled[target]}" for name in names_in_it(text, source)]
    spelled = [*names, *words_in_it(text, source, words)]
    theirs = [friend for friend in friends if friend in text]
    told = (SPELLED.format(spelled=", ".join(spelled)) if spelled else "") + (FRIENDS.format(friends=", ".join(theirs)) if theirs else "")
    task = LETTER.format(source=LANGUAGES[source].name, target=LANGUAGES[target].name, names=told)
    messages = [{"role": "system", "content": task}]
    for one, same in EXAMPLES.get((source, target), []):
        messages += [{"role": "user", "content": one}, {"role": "assistant", "content": same}]
    return [*messages, {"role": "user", "content": text}]


def words_in_it(text, source, words):
    """The book's words that stand in the letter, each with the other language's: a banyan became a neem tree, and a vow an oath. What somebody says aloud is looked through in the same way (`aloud.py`)."""
    if source == ENGLISH:
        return [f"{english} = {theirs}" for english, theirs, _ in words if re.search(rf"\b{english}", text, re.IGNORECASE)]
    return [f"{theirs} = {english}" for english, theirs, as_it_stands in words if re.search(as_it_stands, text) and not _is_another(english, text)]


def _is_another(english, text):
    return english in ANOTHER_WORD and ANOTHER_WORD[english].search(text) is not None
