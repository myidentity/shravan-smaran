"""What the models are told that make and check a card. They are used word for word; code fills the braces."""

# fmt: off

# The cards themselves. For sarvam-105b-conversations.
CARDS = """\
{opening} What we hear fades in a few days. Make {count} small cards that bring it back: a card asks its question, the
reader tries to remember, and then turns it over.

Who is who: {who}

Each card is about ONE thing in the lines below that is worth keeping: an idea, a turn of the story, what somebody meant
by their words, a custom; not a number or a name for its own sake. No two are about the same thing. {choose}

question: one question that these lines answer, fifteen words at most, that does not give the answer away.
title: the idea of the answer, in two to five words.
point: two or three short sentences that answer the question, twelve words at most in each, each told by the lines. Each
names whom or what it is about; none begins with "It", "This" or "That".
quote: the author's own words on which the card rests: one line, or an unbroken piece of one, copied letter for letter
from the Marathi.

"I" in the lines is Shyam: write "Shyam" and "Shyam's mother", never "I", "you", "my mother" or "your mother". No advice,
no praise, nothing about the reader. Everything comes from the lines below. You may remember this book from elsewhere:
do not use that.

Write question, title and points in each of these languages, the same in each: {languages}. Write rows only, with a tab
between the parts: number of the card, question or title or point, code of the language, the words. For each quote one
row: number of the card, quote, number of the line, the words.

The lines, each with its number, in English and in the author's Marathi:
{lines}

{end}
"""

# A night and a discussion differ in the first line, in {choose} and in the end. No text and no function takes both.
NIGHT = {
    "count": 4,
    "opening": 'A reader has just heard a part of a story to its end.',
    "choose": 'If the reader asked about something in the story, one card is about that.',
    "end": 'What the reader asked on the way, and was told:',
}
TALK = {
    "count": 2,
    "opening": 'A few friends have heard a part of a story and talked about it.',
    "choose": (
        "Each is about something in the story that they talked about, or that Svaram put right. A friend's "
        'memory, life or opinion is never on a card, nor who said what.'
    ),
    "end": 'What was said:',
}

# The check of a card, for sarvam-prism: of each point the first two, of the card the third.
TELLS = (
    'A small card about this story says: "{point}" Do the lines tell this, of the same person or thing?'
)
ADDS = (
    'Does "{point}" add a wish, a fear, a reason, a deed or words that no line tells, or give one person\'s to '
    'another?'
)
ANSWERS = (
    'A card asks: "{question}" and says: "{points}" Does that answer the question?'
)
