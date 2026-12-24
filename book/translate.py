"""Put one sentence into another language: a sentence and a language in, the sentence in that language out.

    python -m book.translate --lang kn "Shravan Smaran. Listen, remember."         (sends nothing)
    python -m book.translate --lang kn "Shravan Smaran. Listen, remember." --yes   (sends, and costs)

The sentence comes out alone on stdout; everything else the command says goes to stderr.
"""

import argparse
import os
import sys
import time
import unicodedata

from book.languages import LANGUAGES, foreign_letter, has_own_letter
from book.prices import (
    PRICES_READ_ON,
    SARVAM_105B_RS_PER_MILLION_TOKENS_IN,
    SARVAM_105B_RS_PER_MILLION_TOKENS_OUT,
    rupees,
    sarvam_105b_cost,
)
from book.sarvam import NO_RETRIES_BY_THE_KIT, Plain, ask, client_from_environment, run_plainly, tell

MODEL = "sarvam-105b"
NO_THINKING = None  # Sarvam: `reasoning_effort` set to null switches the model's thinking off
MOST_TOKENS_OUT = 1024

PRICE_LINE = (
    f"Rs {SARVAM_105B_RS_PER_MILLION_TOKENS_IN:.2f} per million tokens in, "
    f"Rs {SARVAM_105B_RS_PER_MILLION_TOKENS_OUT:.2f} per million out, read {PRICES_READ_ON}"
)


def request_for(text, language):
    """What is sent to Sarvam to have `text` put into `language`."""
    task = (
        f"You are a translator. Put the sentence you are given into {language.name}. "
        f"Write every word in the {language.script_name} script, names too: "
        "no word in the letters of any other script. "
        "Answer with the sentence in that language and nothing else."
    )
    return {
        "model": MODEL,
        "reasoning_effort": NO_THINKING,
        "max_tokens": MOST_TOKENS_OUT,
        "messages": [{"role": "system", "content": task}, {"role": "user", "content": text}],
    }


def most_it_can_cost(request):
    """A generous bound, known before sending: one token for every byte sent, and an answer as long as allowed."""
    bytes_in = sum(len(message["content"].encode("utf-8")) for message in request["messages"])
    return sarvam_105b_cost(bytes_in, request["max_tokens"])


def checked(answer, language):
    """The answer, trimmed; refused if it is empty or does not keep to the language's own script."""
    text = (answer or "").strip()
    if not text:
        raise Plain("Sarvam's answer was empty, so it is refused.")
    foreign = foreign_letter(text, language)
    if foreign is not None:
        raise Plain(
            f"Sarvam's answer holds a letter of another script ({unicodedata.name(foreign, 'unnamed')}), "
            f"so it is refused as {language.name}."
        )
    if not has_own_letter(text, language):
        raise Plain(
            f"Sarvam's answer holds no letter of the {language.script_name} script, "
            f"so it is refused as {language.name}."
        )
    return text


def _tell_cost(usage):
    if usage is None:
        tell("The answer reported no token counts, so its cost is not known.")
        return
    cost = sarvam_105b_cost(usage.prompt_tokens, usage.completion_tokens)
    tell(
        f"{usage.prompt_tokens} tokens in, {usage.completion_tokens} tokens out, "
        f"which cost {rupees(cost)} ({PRICE_LINE})."
    )


def _arguments(argv):
    parser = argparse.ArgumentParser(
        prog="python -m book.translate", description="Put one sentence into another language."
    )
    parser.add_argument("text", help="the sentence")
    parser.add_argument("--lang", required=True, choices=list(LANGUAGES), help="the language to put it into")
    parser.add_argument("--yes", action="store_true", help="really send it (this costs); without it nothing is sent")
    return parser.parse_args(argv)


def _translate(args, env, make_client, sleep):
    if not args.text.strip():
        raise Plain("The sentence is empty, so there is nothing to translate.")
    language = LANGUAGES[args.lang]
    request = request_for(args.text, language)
    tell(f"To Sarvam's chat: {request}")
    if not args.yes:
        tell(f"This would cost at most {rupees(most_it_can_cost(request))} ({PRICE_LINE}).")
        tell("Nothing was sent. Add --yes to send it.")
        return
    client = make_client(env)
    answer = ask(lambda: client.chat.completions(**request, request_options=NO_RETRIES_BY_THE_KIT), sleep)
    _tell_cost(answer.usage)
    if not answer.choices:
        raise Plain("Sarvam's answer was empty, so it is refused.")
    choice = answer.choices[0]
    if choice.finish_reason == "length":
        raise Plain(f"Sarvam's answer was cut off at {MOST_TOKENS_OUT} tokens, so it is refused.")
    print(checked(choice.message.content, language))


def main(argv=None, env=None, make_client=client_from_environment, sleep=time.sleep):
    args = _arguments(argv)
    env = os.environ if env is None else env
    return run_plainly(lambda: _translate(args, env, make_client, sleep))


if __name__ == "__main__":
    sys.exit(main())
