"""Asking the model that checks: yes-or-no questions and choices about a text, one request for all of them."""

from book.prices import prism_cost
from book.sarvam import NO_RETRIES_BY_THE_KIT
from worker.asking import asked, size

MODEL = "sarvam-prism"
MOST_CHOICES = 255  # of one question


async def check(client, purse, state, questions):
    """`state` is the text, `questions` {name: what is asked of it}. Gives back {name: its answer}: `.noul` for a yes or no,
    `.probabilities` for a choice."""
    most = prism_cost(size(state) + sum(size(repr(question)) for question in questions.values()))
    with purse.take(MODEL, most) as entry:
        decision = await asked(
            lambda: client.decisions.create(
                model=MODEL, state=state, questions=questions, request_options=NO_RETRIES_BY_THE_KIT
            )
        )
        tokens = decision.usage.input_tokens
        entry.settle(f"{tokens} tokens", prism_cost(tokens))
    return decision.answers


def yes_or_no(instructions, yes=None, no=None):
    """One question. `yes` and `no` say what counts as which, where that is not plain."""
    question = {"type": "noul", "instructions": instructions}
    return question | {"criteria": {"true": yes, "false": no}} if yes or no else question
