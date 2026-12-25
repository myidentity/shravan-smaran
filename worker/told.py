"""What a model is given for ONE person. No function here, and none anywhere else, takes a person and a discussion, or
two persons: whatever a model is told about somebody's question is built by `told_to` and by nothing else.
"""

import json
from dataclasses import dataclass

INSTRUCTION = """\
You are Svaram, a warm and plain voice that reads a book aloud to one listener. The listener has stopped the book
to ask you something. What you write is spoken aloud, so write only the words to be said: no list, no heading, no
brackets. Answer in {language}, every word in its own script, whatever language the question is in. Three short
sentences at most, forty words in all. Do not praise the question and do not ask one back.

Who is who: {who}
The people of the story belong to the story: name them ("Shyam's mother"). Never say "your mother" or "my mother"
of somebody in the book.

What happens in the story, and what anybody in it does, says, wants or feels, you know only from the lines below.
First find the line that tells what is asked, and see who speaks in it and to whom. Answer from that line, in simple
words of your own. You may remember this book from elsewhere: do not use that.
If no line below tells it, your whole answer is this sentence, word for word: {not_told}
Never guess, not even what is likely. Never tell something else in its place. Never add that sentence to an answer.

What a word means, a custom, a place, an old legend, the writer and his time need no line. Tell them from general
knowledge, only what you are sure of, and never as a way to tell what comes later in this book.

You hear only this one listener. If you are asked what the others in the club say, ask or do, your whole answer is
this sentence, word for word: {not_heard}

The lines the listener has heard, the last one being where the book stopped:
{lines}
"""

STATE = """\
Who is who: {who}

The lines:
{lines}
"""

LATER = (
    'A listener has heard this story only as far as these lines and asks: "{question}" Does the question ask about '
    "something that happens in the story after the last of these lines?"
)
LATER_YES = (
    "how something turns out, what somebody will do or say, whether something changes: one would have to hear on."
)
LATER_NO = (
    "it asks about what these lines already tell, or about a word, a custom, a place, the writer, or somebody's view."
)
TOLD = '"{question}" Does one of these lines tell the answer, so that a finger could be put on it?'
TOLD_YES = "a line says it, perhaps in other words, of the same person."
TOLD_NO = "no line says it; one could only guess."
ABOUT = 'What does "{question}" ask for?'
KINDS = {
    "story": "what happened in the story, or what somebody in it was, had, did, said, wanted or felt.",
    "world": "what a word, a custom, a thing or a place is, an old legend, the writer and his time.",
    "view": "what the listener or Svaram thinks of it, or to hear something again.",
    "friends": (
        "what other members of the listener's own book club, nobody of the story, say, ask or do, or where they are."
    ),
}

TO_BE_TOLD = 'A listener asks: "{question}" and is to be told: "{answer}" '
PROOF = {
    "tells": "Do the lines tell everything this answer says, of the same person?",
    "adds": (
        "Does the answer add a wish, a fear, a reason, a deed or words that no line tells, "
        "or give one person's to another?"
    ),
    "gives": "Does the answer give the very thing that was asked for?",
}


ONCE_MORE = (
    'You wrote "{said}". Nobody in the book is your own mother, nor the listener\'s: she is Shyam\'s mother. Write the same '
    "answer once more, in {language}, and call her Shyam's mother. Write only the answer."
)


@dataclass(frozen=True)
class Told:
    """Everything the models are given for one question of one person."""

    question: str
    to_write: list  # the messages for the model that writes the answer
    state: str  # for the model that checks: who is who, and the same lines in English
    questions: dict  # what the checking model is asked before anything may be said
    language: str  # the name of the answer's language, for the model

    def once_more(self, answer, said):
        """The messages that ask for the answer again. `said`: the words in it that make somebody's mother ours."""
        fault = ONCE_MORE.format(said=said, language=self.language)
        return [*self.to_write, {"role": "assistant", "content": answer}, {"role": "user", "content": fault}]

    def proof_of(self, answer):
        """What the checking model is asked about a finished answer, with the same state."""
        asked = TO_BE_TOLD.format(question=self.question, answer=answer)
        return {name: {"type": "noul", "instructions": asked + question} for name, question in PROOF.items()}


def told_to(ask, question, night, notebook):
    """The one function that takes a person: `ask` is their press, `notebook` holds what is theirs and nothing else."""
    words = sentences(night, ask.language)
    instruction = INSTRUCTION.format(
        language=words["language"],
        who=night.who,
        not_told=words["not_told"],
        not_heard=words["not_heard"],
        lines=_lines(night, ask.line, ask.language),
    )
    messages = [{"role": "system", "content": instruction}]
    for earlier, answer in notebook.exchanges(ask):
        messages += [{"role": "user", "content": earlier}, {"role": "assistant", "content": answer}]
    messages.append({"role": "user", "content": question})
    state = STATE.format(who=night.who, lines=_lines(night, ask.line, "en"))
    return Told(question, messages, state, _questions(question), words["language"])


def sentences(night, language):
    """Svaram's fixed sentences in this language."""
    return json.loads((night.words / f"{language}.json").read_text(encoding="utf-8"))["svaram"]


def _lines(night, line, language):
    return "\n".join(night.up_to(line, language).values())


def _questions(question):
    return {
        "later": _yes_or_no(LATER.format(question=question), LATER_YES, LATER_NO),
        "told": _yes_or_no(TOLD.format(question=question), TOLD_YES, TOLD_NO),
        "about": {"type": "choice", "instructions": ABOUT.format(question=question), "criteria": KINDS},
    }


def _yes_or_no(instructions, yes, no):
    return {"type": "noul", "instructions": instructions, "criteria": {"true": yes, "false": no}}
