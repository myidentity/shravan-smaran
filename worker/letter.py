"""A letter: a few lines that somebody of a club wrote to the others, put into another reader's language. What the model that writes is asked, and nothing else.

It is not `into_language.PUT_INTO`, which is for an answer about the story, nor `discussion.texts.INTO_ENGLISH`, which reports what somebody said aloud: asked
in those words, a letter's "I" came back as "he". A letter stays its writer's own.
"""

import re

from book.languages import LANGUAGES
from book.names import LETTERS
from worker.into_language import names_in_it
from worker.of_a_book import from_english
from worker.story_names import ENGLISH, names_of_the_story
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
# Only into Hindi: neither English nor Kannada tells it of whoever writes.
NOT_TOLD = """\
In Hindi the end of a verb tells whether the one who says "I" is a man or a woman. Her message does not tell that, so
yours does not either. Turn the sentence: "मुझे रोना आ गया", not "मैं रोई" and not "मैं रोया"; "बचपन में", not "जब मैं
छोटी थी". Where no other way is natural, write both ends: "कल आऊँगा/आऊँगी".
"""
ONCE_MORE = (
    'There "{said}" tells whether the writer is a man or a woman. Give the same message once more so that nobody can tell: turn the sentence, or write both ends, as in '
    '"आऊँगा/आऊँगी". Give the message and nothing else.'
)
HINDI = "hi"
NOT_HANDED = ("commit sin",)  # rows of the words file: its Kannada word is also what people cry over somebody they pity, and "Oh, poor thing!" came back as "what a sin!"
# And one that is not handed over where the word is another one: it is an aunt, and it is "I cried", or "we", as the last word of a sentence. "I read this and cried." came back as
# "... and became an aunt." A line break or a heart ends a sentence too.
# Whoever vows to finish the book tonight keeps no fast.
ANOTHER_WORD = {
    "ಅತ್ತೆ": re.compile(r"(?:^|[\s.!?।,])ನಾ[ನವ][ುೂ](?=[^\S\n]|,)[^.!?।\n]*(?<=[\s,])ಅತ್ತೆ(?:ವು)?[^\S\n]*(?:$|[^\w \t,\u0c80-\u0cff])"),
    "व्रत": re.compile(r"\b(?:I|we|you|he|she|they|to)\s+(?:\w+ly\s+)?vow(?:ed)?\b", re.IGNORECASE),
}
CARDS_WORDS_FROM = ("kn",)  # out of these languages the words that are made for the cards go along too
# Of these English has one word for what both others tell apart: joined by it, a husband's sister would become a brother's wife.
NOT_JOINED = ("aunt", "sister-in-law")
# Letters as people write them, each with the same in the other language. The Kannada and the Hindi were written by the AI that builds this app and read by no reader.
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
    ("en", "hi"): [
        ("I missed the first ten minutes, sorry!", "मेरे पहले दस मिनट छूट गए, माफ़ करना!"),
        ("My father used to tell us this story.", "मेरे पापा हमें यह कहानी सुनाया करते थे।"),
        ("I was tired today, I will come tomorrow.", "आज थकान थी, कल आऊँगा/आऊँगी।"),
        ("Thanks!", "शुक्रिया!"),
    ],
    ("hi", "en"): [
        ("मेरी छोटी बहन को भी यह कहानी बहुत पसंद है।", "My younger sister likes this story very much too."),
        ("मैं कल नहीं आ पाऊँगी, आप लोग पढ़ लेना।", "I won't be able to come tomorrow, you all go ahead and read."),
        ("ठीक है", "Okay"),
    ],
    ("hi", "kn"): [
        ("मेरे पहले दस मिनट छूट गए, माफ़ करना!", "ಮೊದಲ ಹತ್ತು ನಿಮಿಷ ನನಗೆ ತಪ್ಪಿಹೋಯಿತು, ಕ್ಷಮಿಸಿ!"),
        ("मेरे पापा हमें यह कहानी सुनाया करते थे।", "ನನ್ನ ಅಪ್ಪ ನಮಗೆ ಈ ಕಥೆ ಹೇಳುತ್ತಿದ್ದರು."),
        ("शुक्रिया!", "ಧನ್ಯವಾದ!"),
    ],
    ("kn", "hi"): [
        ("ನನ್ನ ತಂಗಿಗೂ ಈ ಕಥೆ ತುಂಬಾ ಇಷ್ಟ.", "मेरी छोटी बहन को भी यह कहानी बहुत पसंद है।"),
        ("ನಾನು ನಾಳೆ ಬರಲ್ಲ, ನೀವು ಓದಿ.", "कल मेरा आना नहीं होगा, आप लोग पढ़ लीजिए।"),
        ("ಸರಿ", "ठीक है"),
    ],
}
# For which a letter is made: (the language it is in, the reader's). For any other it stands there in its writer's own words, and nothing goes through a third language. A pair comes onto this list
# only when its letters have been measured (`tests/letters_hindi.py`). Between Hindi and Kannada they were, and it does not stand here: from Kannada ten rounds of the tree became seven, and into it
# "have you read it?" became "have I?".
PAIRS = (("en", "kn"), ("kn", "en"), ("en", "hi"), ("hi", "en"))


def is_put(source, target):
    """Whether a letter in the one language is put into the other."""
    return (source, target) in PAIRS


def asked_to_put_a_letter(text, source, target, words, friends=()):
    """The messages for the model that writes. `source`, `target`: the letter's language and the reader's. `words`: the rows of the words file of whichever of
    the two is not English: a word in English, the book's own for it, and how that stands in a text. `friends`: the first names of the club's people, as
    each was typed; one that stands in the letter is to stay as it is."""
    if source == target:
        raise ValueError("a letter is put into another language than its own")
    names = [f"{name.spelled[source]} = {name.spelled[target]}" for name in _names_in(text, source, target)]
    spelled = [*names, *words_in_it(text, source, words)]
    theirs = [friend for friend in friends if friend in text]
    told = (SPELLED.format(spelled=", ".join(spelled)) if spelled else "") + (FRIENDS.format(friends=", ".join(theirs)) if theirs else "")
    task = LETTER.format(source=LANGUAGES[source].name, target=LANGUAGES[target].name, names=(NOT_TOLD if target == HINDI else "") + told)
    messages = [{"role": "system", "content": task}]
    for one, same in EXAMPLES[source, target]:
        messages += [{"role": "user", "content": one}, {"role": "assistant", "content": same}]
    return [*messages, {"role": "user", "content": text}]


def once_more(asked, came, said):
    """The same messages again, after a letter in Hindi that tells by the words `said` whether its writer is a man or a woman."""
    return [*asked, {"role": "assistant", "content": came}, {"role": "user", "content": ONCE_MORE.format(said=said)}]


def _names_in(text, source, target):
    """The names of the story that stand in it. Beside Hindi only those that surely do: "आराम" is no Ram, and what somebody asks for no Mang. Between the first two languages it is as it was measured."""
    if HINDI not in (source, target):
        return names_in_it(text, source)
    return sorted(names_of_the_story(text, (source,)), key=lambda name: -len(name.spelled[source]))


def words_given(night, source, target):
    """The rows of the words file that may go along with a letter, and with what is said aloud (`aloud.py`), into the other language. Into an Indian language only the names of things, the banyan, the vow: of
    those that are made for the cards "ashamed" came back in its bare form in the middle of a sentence, and "I fed the cat" as "I suckled the cat". From it the others too, but for `NOT_HANDED`: without them
    who was ashamed came back as shy; that is Kannada's need. Each file stands between English and one other language: between two others the rows of both are joined by their English (`_joined`)."""
    if ENGLISH not in (source, target):
        if (source, target) not in EXAMPLES:
            return []
        return _joined(_rows(night, source)["words"], _rows(night, target)["words"])
    rows = _rows(night, target if source == ENGLISH else source)
    given = [*rows["words"], *(rows.get("on_cards", []) if source in CARDS_WORDS_FROM else [])]
    return [row for row in given if row[0] not in NOT_HANDED]


def _rows(night, language):
    return from_english(sentences(night, language), night.book)


def _joined(ours, theirs):
    """Rows of the same shape, in which the word of the language that is asked for stands in the place of the English one. A thing of the book has one word in each file, so the English that both stand
    beside joins them; `NOT_JOINED` does not. Nothing of the letter itself goes through English."""
    in_theirs = {english: word for english, word, _ in theirs if english not in NOT_JOINED}
    joined = {(in_theirs[english], word): [in_theirs[english], word, as_it_stands] for english, word, as_it_stands in ours if english in in_theirs}
    return list(joined.values())


def words_in_it(text, source, words):
    """The book's words that stand in the letter, each with the other language's: a banyan became a neem tree, and a vow an oath. What somebody says aloud is looked through in the same way (`aloud.py`)."""
    if source == ENGLISH:
        return [f"{english} = {theirs}" for english, theirs, _ in words if re.search(rf"\b{english}", text, re.IGNORECASE) and not _is_another(theirs, text)]
    begins = rf"(?<![{LETTERS}])" if source == HINDI else ""  # "थकावट" is no "वट"
    return [f"{theirs} = {english}" for english, theirs, as_it_stands in words if re.search(f"{begins}(?:{as_it_stands})", text) and not _is_another(theirs, text)]


def _is_another(theirs, text):
    """`theirs`: the book's word, which is another one in this text."""
    return theirs in ANOTHER_WORD and ANOTHER_WORD[theirs].search(text) is not None
