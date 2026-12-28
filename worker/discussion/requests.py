"""What Svaram asks of Sarvam's models in a discussion: a check, a writing. Each has its time, and comes to its end even if
nobody waits for it any more."""

import asyncio
from types import SimpleNamespace

from sarvamai.core.api_error import ApiError

from book.sarvam import TOO_MANY_REQUESTS
from worker.asking import NotTaken, OutOfMoney
from worker.checks import check
from worker.judge import CHECK_SILENT, WRITER_SILENT
from worker.under_way import UnderWay
from worker.writer import write

TOKENS_A_LANGUAGE = 300  # of an answer: forty words, now and then written twice
BESIDE_A_LINE = 1  # request may be under way when a line for another's page begins: Sarvam refuses the sixth at once, and the three checks of a remark begin together
LOOK_AGAIN = 0.05


class Requests:
    def __init__(self, client, purse):
        self._client, self.purse, self._under_way = client, purse, UnderWay()
        self._once = _asked_once(client)

    def check(self, state, questions):
        """Begins at once; await what it gives back."""
        return asyncio.shield(self._under_way.begin(check(self._client, self.purse, state, questions), CHECK_SILENT))

    def write(self, messages, languages=1, silent=WRITER_SILENT):
        most = TOKENS_A_LANGUAGE * languages
        return asyncio.shield(self._under_way.begin(write(self._client, self.purse, messages, most), silent))

    async def line(self, messages, most_out, silent):
        """What somebody said, for the page of another (`worker/aloud.py`): one request and no more, so that whoever asks counts them. It waits until there is room
        for it and for whatever Svaram may have to ask meanwhile; `silent` counts from then on."""
        while len(self._under_way) > BESIDE_A_LINE:
            await asyncio.sleep(LOOK_AGAIN)
        return await asyncio.shield(self._under_way.begin(write(self._once, self.purse, messages, most_out), silent))

    def look(self, state, questions, silent):
        """A check of such a line, the same way."""
        return asyncio.shield(self._under_way.begin(check(self._once, self.purse, state, questions), silent))

    async def end(self):
        """Wait for everything that is on its way: only then is its true cost known."""
        await asyncio.gather(*self._under_way, return_exceptions=True)

    async def close(self):
        await self._under_way.close()


def _asked_once(client):
    """The same client, but after a 429 nothing is asked again behind the caller's back (`worker.asking.asked` does)."""

    def once(send):
        async def request(**with_it):
            try:
                return await send(**with_it)
            except ApiError as refusal:
                if refusal.status_code == TOO_MANY_REQUESTS:
                    raise NotTaken("Sarvam refused: too many at once.") from None
                raise

        return request

    chat, decisions = SimpleNamespace(completions=once(client.chat.completions)), SimpleNamespace(create=once(client.decisions.create))
    return SimpleNamespace(chat=chat, decisions=decisions)


async def all_of(*asked):
    """What all of these requests gave back. If one failed, all count as failed; that the money is out comes before all."""
    came = await asyncio.gather(*asked, return_exceptions=True)
    problems = [one for one in came if isinstance(one, BaseException)]
    if problems:
        raise next((problem for problem in problems if isinstance(problem, OutOfMoney)), problems[0])
    return came
