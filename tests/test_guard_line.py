"""The guard beside the questions in writing (`worker/written.py`): one line of requests for both, and it ends with the server."""

import asyncio

from server.limits import Limits
from tests.guard_stand_ins import Prism, saw
from tests.worker_stand_ins import ANNA, club_in, play, press, purse_in
from worker.guard import PASSES
from worker.spending import AtTheShelf
from worker.written import Whose, WrittenAnswers


class Both(Prism):
    """Answers a question about the book as `Sarvam` does, and a look of the guard as `Prism` does."""

    async def _check(self, **request):
        return await (super()._check if "insult" in request["questions"] else super(Prism, self)._check)(**request)


def answers_in(folder, night, sarvam):
    return WrittenAnswers(db_path=folder / "club.db", night=night, client=sarvam, purse=purse_in(folder), limits=Limits(typed_a_person=20), clock=lambda: 1_798_000_000.0)


def test_questions_and_looks_together_never_have_more_than_five_requests_under_way(tmp_path, made_night):
    async def walk():
        db, sarvam, told = club_in(tmp_path), Both(), []
        db.execute("UPDATE clubs SET alone = 1")
        answers = answers_in(tmp_path, made_night, sarvam)
        for k in range(6):
            answers.take(ANNA, press(db, ANNA, typed=k + 1, way="eye"), "Where is the key?", Whose("entry-x-own-1", "a-mark"), told.append)
        came = await asyncio.gather(*(answers.guard.look((f"Letter {k}",), AtTheShelf(None, f"mark-{k}")) for k in range(6)))
        await asyncio.sleep(20)
        await answers.close()
        assert came == [PASSES] * 6 and len(told) == 6 and sarvam.most_at_once == 5 and sarvam.too_many == 0

    play(walk())


def test_when_the_server_ends_so_does_a_look(tmp_path, made_night):
    async def walk():
        club_in(tmp_path)
        answers = answers_in(tmp_path, made_night, Both([(10.0, saw())]))
        await answers.guard.look(("A letter",), AtTheShelf(None, "a-mark"))
        await answers.close()
        assert not answers.guard._under_way

    play(walk())
