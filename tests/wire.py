"""A wire between a page and the app that a test can cut without a word: nothing passes any more, and neither end is told."""

import asyncio
import threading
from contextlib import contextmanager


class Wire:
    def __init__(self, port):
        self.to, self.port = port, 0
        self._cuts = []  # for each web socket that is open, to the server or to the call: the event that cuts it

    async def _joined(self, reader, writer):
        first = await reader.read(65536)
        far_reader, far_writer = await asyncio.open_connection("127.0.0.1", self.to)
        cut = asyncio.Event()
        if first.startswith((b"GET /ws ", b"GET /made-call ")):
            self._cuts.append(cut)
        far_writer.write(first)
        await asyncio.gather(self._pass_on(reader, far_writer, cut), self._pass_on(far_reader, writer, cut))
        if cut.is_set():
            await self._over.wait()  # else both ends would be closed with this, and that is a word

    @staticmethod
    async def _pass_on(reader, writer, cut):
        try:
            while data := await reader.read(65536):
                if not cut.is_set():
                    writer.write(data)
                    await writer.drain()
        except ConnectionError:
            pass
        if not cut.is_set():
            writer.close()

    def cut(self):
        """Every line that is open now is dead, as when a phone changes its network. New ones are as good as ever."""
        self._loop.call_soon_threadsafe(lambda: [cut.set() for cut in self._cuts])

    async def _run(self, up):
        self._loop, self._over = asyncio.get_running_loop(), asyncio.Event()
        server = await asyncio.start_server(self._joined, "127.0.0.1", 0)
        self.port = server.sockets[0].getsockname()[1]
        up.set()
        await self._over.wait()
        server.close()


@contextmanager
def wire_to(port):
    wire, up = Wire(port), threading.Event()
    thread = threading.Thread(target=lambda: asyncio.run(wire._run(up)), daemon=True)
    thread.start()
    assert up.wait(5)
    try:
        yield wire
    finally:
        wire._loop.call_soon_threadsafe(wire._over.set)
        thread.join(5)
