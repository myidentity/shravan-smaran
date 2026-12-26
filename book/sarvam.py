"""The one door to Sarvam: where the key comes from, what happens at a 429, how a command ends plainly."""

import sys
import time

import httpx
from pydantic import ValidationError
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError

KEY_NAME = "SARVAM_API_KEY"
OK = 200
TOO_MANY_REQUESTS = 429
SERVER_FAULTS = 500  # from here on Sarvam may have done the work before it failed

# Sarvam's model that turns a text into numbers. The kit has no word for its address.
VECTOR_MODEL = "embeddinggemma-2"
VECTOR_ADDRESS = "https://api.sarvam.ai/v2/embeddings"
NUMBERS = 768  # of one vector; its length is 1

# How long to wait before each new try after a 429.
ONCE_MORE = (0.6,)  # for a live answer: ask once more, then say so
PATIENT = (2, 5, 10)  # for a long run that nobody is waiting on: wait and go on

# The kit would ask again twice by itself; then "asked once more" below would not be true.
NO_RETRIES_BY_THE_KIT = {"max_retries": 0}

NOT_UNDERSTOOD = "Sarvam's answer did not have the shape that was expected, so it is not used."


class Plain(Exception):
    """Something went wrong that the person at the keyboard can be told in one plain sentence."""


class NotBilled(Plain):
    """Sarvam refused the request, or never got it: it did no work, so it costs nothing."""


def client_from_environment(env):
    """Sarvam's client, with the key read from the environment and nowhere else."""
    key = (env.get(KEY_NAME) or "").strip()
    if not key:
        raise Plain(f"No Sarvam key was found: put yours into the environment as {KEY_NAME} and run this again.")
    return SarvamAI(api_subscription_key=key)


def ask(call, sleep=time.sleep, waits=ONCE_MORE):
    """Run one request to Sarvam. After a 429 wait and ask again, once for each of `waits`; other refusals end it."""
    for wait in (*waits, None):
        try:
            return _once(call)
        except ApiError as refusal:
            if refusal.status_code != TOO_MANY_REQUESTS:
                kind = NotBilled if refusal.status_code < SERVER_FAULTS else Plain
                raise kind(_sentence(refusal)) from None
            if wait is None:
                raise NotBilled(_sentence(refusal, times=len(waits) + 1)) from None
        sleep(wait)


def _once(call):
    try:
        return call()
    except httpx.TransportError as problem:
        kind = NotBilled if isinstance(problem, (httpx.ConnectError, httpx.ConnectTimeout)) else Plain
        raise kind(f"Sarvam could not be reached ({type(problem).__name__}).") from None
    except ValidationError:
        raise Plain(NOT_UNDERSTOOD) from None
    except ApiError as refusal:
        if refusal.status_code == OK:  # the kit's way of saying that the body was not JSON
            raise Plain(NOT_UNDERSTOOD) from None
        raise


async def vectors_of(client, key, texts):
    """([the vector of each text], the tokens they were), asked for in one request with `client`, an `httpx.AsyncClient`. Whatever goes wrong is raised as the kit
    raises it, so that `ask`, and `asked` of the worker, know it."""
    answer = await client.post(VECTOR_ADDRESS, headers={"api-subscription-key": key}, json={"model": VECTOR_MODEL, "input": texts})
    try:
        body = answer.json()
    except ValueError:
        body = None
    if answer.status_code != OK:
        raise ApiError(status_code=answer.status_code, body=body)
    try:
        by_place = {row["index"]: [float(number) for number in row["embedding"]] for row in body["data"]}
        vectors, tokens = [by_place[place] for place in range(len(texts))], int(body["usage"]["prompt_tokens"])
    except (KeyError, TypeError, ValueError):
        raise Plain(NOT_UNDERSTOOD) from None
    if any(len(vector) != NUMBERS for vector in vectors):
        raise Plain(NOT_UNDERSTOOD)
    return vectors, tokens


def _sentence(refusal, times=1):
    reason = _reason(refusal.body)
    again = f", asked {times} times" if times > 1 else ""
    return f"Sarvam refused the request (status {refusal.status_code}{again}){reason}"


def _reason(body):
    """Sarvam's own words for the refusal, when its answer holds any. Never the request, never a header."""
    error = body.get("error") if isinstance(body, dict) else None
    message = error.get("message") if isinstance(error, dict) else None
    return f": {message}" if isinstance(message, str) and message else "."


def tell(line=""):
    """Everything a command says about itself goes to stderr; stdout is kept for what it makes."""
    print(line, file=sys.stderr)


def run_plainly(command):
    """Run a command's body; a Plain error ends it with its one sentence and a non-zero exit."""
    try:
        command()
    except Plain as problem:
        tell(str(problem))
        return 1
    return 0
