"""A letter: a few lines that somebody of a club wrote to the others, put into another reader's language. What the model that writes is asked, and nothing else.

It is not `into_language.PUT_INTO`, which is for an answer about the story, nor `discussion.texts.INTO_ENGLISH`, which reports what somebody said aloud: asked
in those words, a letter's "I" came back as "he". A letter stays its writer's own.
"""

import re

from book.languages import LANGUAGES
from worker.into_language import names_in_it
from worker.of_a_book import from_english
from worker.told import sentences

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
NOT_HANDED = ("commit sin",)  # rows of the words file: its Kannada word is also what people cry over somebody they pity, and "Oh, poor thing!" came back as "what a sin!"
# And one that is not handed over where the word is another one: it is an aunt, and it is "I cried", or "we", as the last word of a sentence. "I read this and cried." came back as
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
# For which a letter is made: (the language it is in, the reader's). For any other it stands there in its writer's own words, and nothing goes through a third language. A pair comes onto this list
# only when its letters have been measured.
PAIRS = (("en", "kn"), ("kn", "en"))


def is_put(source, target):
    """Whether a letter in the one language is put into the other."""
    return (source, target) in PAIRS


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
    for one, same in EXAMPLES[source, target]:
        messages += [{"role": "user", "content": one}, {"role": "assistant", "content": same}]
    return [*messages, {"role": "user", "content": text}]


def words_given(night, source, target):
    """The rows of the words file that may go along with a letter, and with what is said aloud (`aloud.py`), into the other language. Into an Indian language only the names of things, the banyan, the vow: of
    those that are made for the cards "ashamed" came back in its bare form in the middle of a sentence, and "I fed the cat" as "I suckled the cat". From it the others too, but for `NOT_HANDED`: without them
    who was ashamed came back as shy. The file stands between English and one other language; between two others it has nothing to say."""
    if ENGLISH not in (source, target):
        return []
    rows = from_english(sentences(night, target if source == ENGLISH else source), night.book)
    given = [*rows["words"], *(rows.get("on_cards", []) if target == ENGLISH else [])]
    return [row for row in given if row[0] not in NOT_HANDED]


def words_in_it(text, source, words):
    """The book's words that stand in the letter, each with the other language's: a banyan became a neem tree, and a vow an oath. What somebody says aloud is looked through in the same way (`aloud.py`)."""
    if source == ENGLISH:
        return [f"{english} = {theirs}" for english, theirs, _ in words if re.search(rf"\b{english}", text, re.IGNORECASE)]
    return [f"{theirs} = {english}" for english, theirs, as_it_stands in words if re.search(as_it_stands, text) and not _is_another(english, text)]


def _is_another(english, text):
    return english in ANOTHER_WORD and ANOTHER_WORD[english].search(text) is not None
