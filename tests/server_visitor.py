"""One page of `/club` on the real server, for the tests of the open evening."""

from tests.made_evening import FROM
from tests.made_night import LAST
from tests.server_web import Browser, running

THREE = ["Leela", "Arun", "Dev"]


class Visitor(Browser):
    """`state` is the last `visit` or `state` it was told."""

    async def next(self):
        message = await super().next()
        if message["t"] == "visit":
            self.state = message
        return message

    async def hello(self, fresh=True, **what):
        if self.secret:
            what.setdefault("secret", self.secret)
        return await self.press("hello", evening=True, page=self.word, fresh=fresh, **what)

    async def join(self, code="en"):
        """To the count."""
        await self.hello()
        assert (await self.press("join_now", code=code))["t"] == "ok"
        return self

    async def reads(self, code="en"):
        """To the book."""
        await self.join(code)
        await self.until_place("reading")
        return self

    async def talks(self, code="en"):
        """To the talk."""
        await self.reads(code)
        await self.read_to_the_end()
        return self

    async def read_to_the_end(self):
        for line in range(FROM, LAST + 1):
            await self.send(t="at", line=line)
        assert (await self.press("ended"))["t"] == "ok"

    @property
    def place(self):
        return self.state["you"]["place"] if self.state["t"] == "state" else self.state["t"]

    async def now(self):
        """What stands on it after a word of the server's."""
        await self.press("here")
        return self.place


async def visitor(server, like=None, word=None):
    """A new page of `/club`; `like`: the same browser as another page's, with its secret."""
    server.pages += 1
    page = Visitor(await server.http.ws_connect(f"{server.address}/ws"), None, word or f"page-{server.pages}")
    page.secret = like.secret if like else None
    return page


__all__ = ["running"]
