"""How the worker asks Sarvam: from a purse with a limit, once more after a 429, and with no words in an error."""

import asyncio
import math

import httpx
from pydantic import ValidationError
from sarvamai.core.api_error import ApiError

from book.ledger import Ledger
from book.sarvam import OK, ONCE_MORE, SERVER_FAULTS, TOO_MANY_REQUESTS, NotBilled, Plain

COMMAND = "worker"  # how the worker's requests are called in the ledger


class OutOfMoney(Plain):
    """The ledger refused: the limit is reached, and nothing was sent."""


class NotTaken(NotBilled):
    """Sarvam did not take the request: too many came at once, or it was not reached. Asked later, the same may well be answered."""


def limit_of(given):
    """The rupees of `--limit` as a number. There is no usual one: whoever starts a program that spends says how much."""
    try:
        limit = float(given)
    except (TypeError, ValueError):
        limit = 0.0
    if not 0 < limit < math.inf:
        raise Plain("Say with --limit how many rupees may be spent in all, for example --limit 20.")
    return limit


class Purse(Ledger):
    """The ledger, with a refusal that can be told from a request that failed."""

    def check(self, cost):
        try:
            super().check(cost)
        except Plain as refusal:
            raise OutOfMoney(str(refusal)) from None

    def take(self, product, most):
        return self.hold(COMMAND, product, most)


async def asked(call):
    """One request to Sarvam. After a 429 it is asked once more; any other refusal ends it."""
    for wait in (*ONCE_MORE, None):
        try:
            return await call()
        except ApiError as refusal:
            status = refusal.status_code
            if status != TOO_MANY_REQUESTS:
                sent_back = status is not None and OK < status < SERVER_FAULTS
                raise (NotBilled if sent_back else Plain)(f"Sarvam refused (status {status}).") from None
        except (httpx.ConnectError, httpx.ConnectTimeout):
            raise NotTaken("Sarvam could not be reached.") from None
        except httpx.TransportError as problem:
            raise Plain(f"Sarvam did not answer ({type(problem).__name__}).") from None
        except ValidationError:
            raise Plain("Sarvam's answer did not have the shape that was expected.") from None
        if wait is not None:
            await asyncio.sleep(wait)
    raise NotTaken(f"Sarvam refused {len(ONCE_MORE) + 1} times (status {TOO_MANY_REQUESTS}).")


def size(*texts):
    """A bound on the tokens of these texts, known before sending: one for every byte."""
    return sum(len(text.encode("utf-8")) for text in texts)
