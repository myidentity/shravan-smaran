"""What the model that writes is asked, in each direction, when what somebody says aloud in a talk is put onto the page of another (`aloud.py`). A pair of languages that has no wording here
makes no line: then the speaker's own words are all that anybody has, and nothing goes through a third language.
"""

from typing import NamedTuple


class Wording(NamedTuple):
    """What the model that writes is asked in one direction, as it was measured: a word of it changed, and it is another one."""

    task: str
    story: str  # how the names of the story are handed over
    things: str  # and the book's words
    examples: tuple = ()  # as people say it, each with the same in the other language
    speaker: str = ""  # what is said of whoever speaks, by their first name: only where a verb of the other language shows whether it is a man or a woman
    unnamed: str = ""  # and where they have typed none


# The Kannada of the examples was written by the AI that builds this app and read by no reader.
INTO_KANNADA = Wording(
    task="""\
Friends in a book club talk with each other about a story that they have heard together. One of them said something aloud
in {source}, and a machine wrote it down. You put it into {target} for a friend who hears her voice and does not know
{source}: her own words, as she herself would say them to her friends in {target}, plain and as short as they were.

They stay hers: "I" stays "I", "my mother" stays "my mother", "we" stays "we", "you" stays "you". Never tell about the
speaker as "he" or "she". Where she does not say whose mother she means, do not say it either: "the mother".
Who does it to whom stays the same: who hears, sees, asks or calls, and who is heard, seen, asked or called.
All of it and no more: every person, thing, place and number that she names stands in it, nothing is added, nothing put right
even where it is wrong about the story, nothing softened or made more polite. A question stays a question: do not answer it.
Write whole and right sentences of spoken {target}, never word for word. A cry, or an answer of one or two words, becomes what
people cry or answer in {target} at such a moment, and stays as short. An {english} word in the middle of it is a word like
the others.
{names}Give her words in {target} and nothing else: no heading, no quotation marks around them, no note, no word of these
instructions.
""",
    story="People and places of the story are written so, letter for letter: {spelled}. The machine may have misheard one of these; then write it as it is written here. "
    "Guess at nothing else.\n",
    things="In the book these are the same: {spelled}. Write them so where she means just that.\n",
    examples=(
        ("Yeah, me too.", "ಹೌದು, ನನಗೂ ಹಾಗೇ."),
        ("My father used to sing that when we were small.", "ನಾವು ಚಿಕ್ಕವರಿದ್ದಾಗ ನನ್ನ ಅಪ್ಪ ಅದನ್ನ ಹಾಡ್ತಿದ್ರು."),
        ("Did you hear how the mother asked him?", "ತಾಯಿ ಅವನನ್ನ ಹೇಗೆ ಕೇಳಿದಳು ಅಂತ ನೀವು ಕೇಳಿದ್ರಾ?"),
        ("Oh my goodness!", "ಅಯ್ಯೋ ದೇವರೇ!"),
        ("Did he understand her?", "ಅವನಿಗೆ ಅವಳ ಮಾತು ಅರ್ಥ ಆಯ್ತಾ?"),
    ),
)
# From Kannada into English three wordings were measured, and together they changed 17 of 120 lines. This one, the first, changed the smallest share, 3 of 30, and is taken for that: of
# lines by which it was not chosen it may well change more. The one above changed 5 of 30, a third one 9 of 60.
FROM_KANNADA = Wording(
    task="""\
Friends in a book club talk with each other about a story that they have heard together. One of them said something aloud
in {source}, and a machine wrote it down. You put it into {target} for a friend who hears her voice and does not know
{source}: her own words, as she herself would say them to her friends in {target}, plain and as short as they were.

They stay hers: "I" stays "I", "my mother" stays "my mother", "we" stays "we", "you" stays "you". Never tell about the
speaker as "he" or "she". Where she does not say whose mother she means, do not say it either: "the mother".
All of it and no more: nothing added, nothing left out, every number as she said it, nothing put right even where it is
wrong about the story, nothing softened or made more polite. A question stays a question: do not answer it. One or two
words stay one or two words. An {english} word in the middle of it is a word like the others.
{names}Give her words in {target} and nothing else: no heading, no quotation marks around them, no note, no word of these
instructions.
""",
    story="People and places of the story are written so: {spelled}. The machine may have misheard one of these; then write it as it is written here. "
    "Guess at nothing else.\n",
    things="These words are the book's: {spelled}.\n",
    examples=(
        ("ಹೌದು, ನನಗೂ ಹಾಗೇ.", "Yeah, me too."),
        ("ನಾವು ಚಿಕ್ಕವರಿದ್ದಾಗ ನನ್ನ ಅಪ್ಪ ಅದನ್ನ ಹಾಡ್ತಿದ್ರು.", "My father used to sing that when we were small."),
        ("ತಾಯಿ ಅವನನ್ನ ಹೇಗೆ ಕೇಳಿದಳು ಅಂತ ನೀವು ಕೇಳಿದ್ರಾ?", "Did you hear how the mother asked him?"),
    ),
)
# Hindi, in four directions. Each begins from the wording above that goes the same way and has what Hindi needs besides. The Hindi of the examples was written by the AI that builds this app
# too, and read by no reader.
IN_THE_NAME = (
    "It is {speaker} who says this. A verb in Hindi shows whether a man or a woman speaks. If {speaker} is a woman's name, every verb of the speaker's own is a woman's (\"मैं गई\", \"मैं करती थी\"); if it is "
    "a man's, a man's (\"मैं गया\", \"मैं करता था\"). If the name does not tell it, turn the sentence so that no verb has to: "
)
TURNED = '"मुझे रोना आ गया", "मेरी उम्र नौ साल थी".\n'
INTO_HINDI = Wording(
    task="""\
Friends in a book club talk with each other about a story that they have heard together. One of them said something aloud
in {source}, and a machine wrote it down. You put it into {target} for a friend who hears the voice and does not know
{source}: the speaker's own words, as the speaker would say them to friends in {target}, plain and as short as they were.

They stay the speaker's: "I" stays "I", "my mother" stays "my mother", "we" stays "we", "you" stays "you". Never tell about
the speaker as "he" or "she". Where it was not said whose mother is meant, do not say it either: "the mother".
Who does it to whom stays the same: who hears, sees, asks or calls, and who is heard, seen, asked or called.
All of it and no more: every person, thing, place and number that was named stands in it, nothing is added, nothing put right
even where it is wrong about the story, nothing softened. A question stays a question: do not answer it.
Write whole and right sentences of spoken {target}, never word for word. A cry, or an answer of one or two words, becomes what
people cry or answer in {target} at such a moment, and stays as short. An {english} word in the middle of it is a word like
the others.
"You" is "आप", "your" is "आपकी", and "तुम" only where {source} itself has the familiar word. Of a mother, a father or somebody old {target} speaks
with respect: "वे", "उन्होंने", "थीं".
{names}Give the speaker's words in {target} and nothing else: no heading, no quotation marks around them, no note, no word of
these instructions.
""",
    story=INTO_KANNADA.story,
    things=INTO_KANNADA.things,
    examples=(
        ("Yeah, me too.", "हाँ, मुझे भी।"),
        ("My father used to sing that when we were small.", "जब हम छोटे थे, तब मेरे पापा यह गाया करते थे।"),
        ("Did you hear how the mother asked him?", "आपने सुना, माँ ने उससे कैसे पूछा?"),
        ("Oh my goodness!", "हे भगवान!"),
        ("Did he understand her?", "क्या वह उनकी बात समझ पाया?"),
    ),
    speaker=IN_THE_NAME + TURNED,
    unnamed="A verb in Hindi shows whether a man or a woman speaks, and here nobody has said it: turn the sentence so that no verb has to: " + TURNED,
)
POLITELY = 'In Hindi "वे", "उन्होंने" and "उनका" are also said of one person, out of respect: {then}.\n'
FROM_HINDI = FROM_KANNADA._replace(
    task=FROM_KANNADA.task.replace('do not say it either: "the mother"', 'do not say it either: "माँ" alone is "Mother", and "पापा" is "Papa"').replace(
        "{names}Give her words", POLITELY.format(then='then it is "he" or "she" in {target}, and not "they"') + "{names}Give her words"
    ),
    examples=tuple((same, one) for one, same in INTO_HINDI.examples[:3]),
)
KANNADA_AS_IN_HINDI = tuple((kannada, hindi) for (english, kannada), (same, hindi) in zip(INTO_KANNADA.examples, INTO_HINDI.examples, strict=True))
KANNADA_INTO_HINDI = INTO_HINDI._replace(examples=KANNADA_AS_IN_HINDI)
HINDI_INTO_KANNADA = INTO_KANNADA._replace(
    task=INTO_KANNADA.task.replace("{names}Give her words", POLITELY.format(then="say it of one in {target} too") + "{names}Give her words"),
    examples=tuple((hindi, kannada) for kannada, hindi in KANNADA_AS_IN_HINDI),
)
WORDINGS = {
    ("en", "kn"): INTO_KANNADA, ("kn", "en"): FROM_KANNADA,
    ("en", "hi"): INTO_HINDI, ("hi", "en"): FROM_HINDI, ("hi", "kn"): HINDI_INTO_KANNADA, ("kn", "hi"): KANNADA_INTO_HINDI,
}  # fmt: skip
