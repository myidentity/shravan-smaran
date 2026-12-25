"""Somebody who reads alone, for the server's tests: her store and her moves, with a clock that a test turns by hand."""

from server.alone import AloneMoves
from server.store import Store
from tests.server_club import Clock


class MadeReader:
    """A store in which one person has begun to read alone."""

    def __init__(self, path, night, way="eye", language="en"):
        self.path, self.night, self.clock = path, night, Clock()
        self.store = Store(path)
        self.moves = AloneMoves(self.store, night, self.clock)
        self.id, self.secret = self.begin(way, language)

    def begin(self, way="eye", language="en", page="a-page", mark="a-mark"):
        return self.moves.begin(language, way, page, "2027-01-15", mark)

    @property
    def her(self):
        return self.store.person(self.id)

    @property
    def numbers(self):
        """Her place and her furthest line."""
        return self.her.line, self.her.furthest

    def asks(self):
        rows = self.store.db.execute("SELECT line, stop, way, typed FROM asks WHERE person = ? ORDER BY id", (self.id,))
        return [tuple(row) for row in rows]

    def again(self):
        """The same file, opened by a server that has just been started."""
        self.store.close()
        self.store = Store(self.path)
        self.moves = AloneMoves(self.store, self.night, self.clock)
