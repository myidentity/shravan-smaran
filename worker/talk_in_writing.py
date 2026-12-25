"""One press on "Ask a question" by somebody who reads the text herself: one question, whose answer is written and not said. So
nothing of Svaram's own voice can come back through her microphone, and the ear closes when the question is complete.
"""

from worker.in_writing import answer_in_writing
from worker.talk import LISTENING, Talk


class _NoVoice:
    """In the place of Svaram's voice: it never was saying anything."""

    def was_saying(self, moment):
        return ""


class TalkInWriting(Talk):
    def __init__(self, ask, open_ear, judge, night, notebook, tell):
        super().__init__(ask, open_ear, judge, _NoVoice(), notebook, tell)
        self._night = night

    def again(self, question):
        """Its sound has an address of its own."""

    def _think(self, question, text):
        super()._think(question, text)
        self._close_ear()

    async def _answer(self, question, text):
        told = await answer_in_writing(self._judge, self._night, self._notebook, self.ask, question, text)
        self._words, self._question, self._phase = [], None, LISTENING
        self._tell("answer", q=question, **told)
