"""What Svaram asks of Sarvam's models in a discussion: a check, a writing. Each has its time, and comes to its end even if
nobody waits for it any more."""

import asyncio

from worker.asking import OutOfMoney
from worker.checks import check
from worker.judge import CHECK_SILENT, WRITER_SILENT
from worker.under_way import UnderWay
from worker.writer import write

TOKENS_A_LANGUAGE = 300  # of an answer: forty words, now and then written twice


class Requests:
    def __init__(self, client, purse):
        self._client, self.purse, self._under_way = client, purse, UnderWay()

    def check(self, state, questions):
        """Begins at once; await what it gives back."""
        return asyncio.shield(self._under_way.begin(check(self._client, self.purse, state, questions), CHECK_SILENT))

    def write(self, messages, languages=1, silent=WRITER_SILENT):
        most = TOKENS_A_LANGUAGE * languages
        return asyncio.shield(self._under_way.begin(write(self._client, self.purse, messages, most), silent))

    async def end(self):
        """Wait for everything that is on its way: only then is its true cost known."""
        await asyncio.gather(*self._under_way, return_exceptions=True)

    async def close(self):
        await self._under_way.close()


async def all_of(*asked):
    """What all of these requests gave back. If one failed, all count as failed; that the money is out comes before all."""
    came = await asyncio.gather(*asked, return_exceptions=True)
    problems = [one for one in came if isinstance(one, BaseException)]
    if problems:
        raise next((problem for problem in problems if isinstance(problem, OutOfMoney)), problems[0])
    return came
