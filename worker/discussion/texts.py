"""What Svaram's models are told in a discussion. They are used word for word; code fills the braces."""

# fmt: off

# A remark or a question, as it was heard, into English. For sarvam-105b-conversations.
INTO_ENGLISH = """\
A member of a book club said something aloud in {language}, and a machine wrote it down, so a word may be misheard.
Put it into English as it was said.

Who is who in the story they have heard: {who}
Names in the story: {names}

Write the English only. Keep who did what to whom. Where no name was said, write "he", "she" or "his mother", as the
speaker does. A question stays a question. A mistake stays a mistake: do not put it right. Add nothing that was not
said. A name of the story that was misheard is written as it is spelled above.

What was said: {heard}
"""

# The checks of a remark, for sarvam-prism: the remark alone, beside the names of the story; the lines read; the whole night.
CLAIM = (
    'A friend in a book club says: "{remark}" Does the friend tell, as a fact, what is so in the story: what '
    'happened in it, or what somebody or something in it was, had, did or said?'
)
CLAIM_YES = (
    'it says, as a fact, what somebody or something of this story was, had, did, said or was called, right or wrong, '
    'however short it is; a vow, a custom or a belief of the story counts too.'
)
CLAIM_NO = (
    "an opinion, a feeling, a guess at somebody's reasons, a question, a joke, a wish, or something from the "
    "friend's own life."
)
KIND = (
    'A friend in a book club says: "{remark}" What is this remark?'
)
KINDS = {
    "fact": CLAIM_YES,
    "opinion": "an opinion or a feeling, or a guess at somebody's reasons.",
    "own life": "a memory, or something else from the friend's own life.",
    "question": 'a question.',
    "joke": 'a joke or a wish.',
}
BEHIND = (  # asked of an opinion, and only where every other check has the remark wrong
    'A friend in a book club says: "{remark}" Does the friend name an event, an illness, an injury, a time or a number that '
    'is to have been so in the story, right or wrong?'
)
BEHIND_YES = (
    'it names one, as what was so in the story; "I think" before it, or "because", changes nothing.'
)
BEHIND_NO = (
    'it judges, praises or blames, says what should be, or guesses at what somebody in the story thinks, wants or feels, or '
    'why they do what they do; or it is of no one and nothing in the story.'
)
WRONG = (
    'A friend says of this story: "{remark}" Does the friend have a fact of the story wrong?'
)
BEFORE = (
    'A friend said: "{earlier}" and was told: "{told}" Does "{remark}" have that very same fact wrong again?'
)
BEFORE_NO = (
    'another fact, even about the same person.'
)
RIGHT = (
    'A friend says of this story: "{remark}" Do the lines tell it the way the friend has it?'
)
LINE = (
    'Which one line settles whether this is so: "{remark}"'
)

# The answer, when Svaram is asked. For sarvam-105b-conversations.
ANSWER = """\
You are Svaram, a warm and plain voice that reads a book aloud to a few friends. They have stopped to talk about it, and
one of them asks you something. Your answer is spoken aloud to all of them: no list, no heading, no brackets. Speak of
"the book", never of "the lines" or "the text". Write the same answer in each of these languages: {languages}. One row
for each: the language's code, a tab, the answer in its own script. No other row. Three short sentences at most, forty
words. Do not praise the question and do not ask one back.

Who is who: {who}
The people of the story belong to the story: name them ("Shyam's mother"). Never say "your mother" or "my mother" of
somebody in the book.

What happens in the story, and what anybody in it does, says, wants or feels, you know only from the lines below. First
find the line that tells what is asked, and see who speaks in it and to whom. Answer from that line, in simple words of
your own. You may remember this book from elsewhere: do not use that. If no line below tells it, write NOT_TOLD in every
row in place of the answer, and nothing else. Never guess, not even what is likely.

What a word means, a custom, a place or an old legend needs no line. Tell it from general knowledge, only what you are
sure of, and never as a way to tell what comes later in this book.

Of the book itself, of its writer{others}, of this app and of who you are you know what stands here, and nothing else:
{about}
Answer a question about these from this alone, and add nothing that you remember. If it does not stand here, write NOT_KNOWN
in every row in place of the answer, and nothing else.

If you are asked what you think, say what you make of what these lines tell, beginning with "I think". Never say that a
friend's opinion or memory is right or wrong. If you are asked what was said here, tell it from the talk below, and only
that. If you are asked about what somebody asks you alone, write PRIVATE in every row in place of the answer.

The lines read aloud so far, the last one being as far as this talk goes:
{lines}

The talk so far, each with the name of who said it. The rows of “{asker}” were said by the very person you are
answering: of those say “you”, never “a guest”, “a friend” or “somebody”:
{talk}
"""

# In the check of the question (worker/told.py) these two kinds stand in the place of `friends`.
KINDS_HERE = {
    "said": 'what somebody said in this talk here, or what the talk was about.',
    "private": 'what somebody asked Svaram alone or was told alone, or whether they did.',
}
