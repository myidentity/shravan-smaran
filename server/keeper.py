"""The gate of the keeper's page. Whoever keeps the app opens `/keeper/<the word>` once, and this browser is given a cookie; from then on `/keeper` is there for it, and the word
stands in no address bar. ONE function answers everything under `/keeper`, for every method. Whoever has neither the word nor the cookie gets from it what an address
gets that does not exist, byte for byte: the page's own files lie apart from `page/` for the same reason. What the page can do stands in `keeper_desk.py`.
"""

import hashlib
import hmac
import secrets
from collections import deque
from pathlib import Path

from aiohttp import web
from sarvamai import AsyncSarvamAI

from book.ledger import LEDGER, Ledger
from book.read_scan import ScanReader
from book.scans import Scans
from server.keeper_desk import Desk, log
from worker.asking import asked

FILES = Path(__file__).parent.parent / "keeper"
ADDRESS, COOKIE = "/keeper", "keeper"
MOST_BROWSERS = 20  # that are let in at one time; the one that came first has to open the word again


class Keeper:
    """`word`: the keeper's, of which only a hash is held. `desk`: a `keeper_desk.Desk`."""

    def __init__(self, word, desk, behind_a_proxy=False):
        self._word, self._desk, self._behind_a_proxy = _hash(word), desk, behind_a_proxy
        self._let_in = deque(maxlen=MOST_BROWSERS)  # the hashes of the cookies; in memory alone, so a restart asks for the word anew

    def stands_in(self, app):
        for address in (ADDRESS, ADDRESS + "/{rest:.*}"):
            app.router.add_route("*", address, self.answer)
        app.on_startup.append(lambda app: self._desk.begin())
        app.on_cleanup.append(lambda app: self._desk.close())

    async def answer(self, request):
        """Everything that is asked under `/keeper`."""
        rest = request.match_info.get("rest", "")
        if request.method == "GET" and hmac.compare_digest(_hash(rest), self._word):
            return self._open()
        if not self._is_let_in(request.cookies.get(COOKIE, "")):
            raise web.HTTPNotFound
        return await self._desk.answer(request, rest)

    def _open(self):
        """`Lax`: with `Strict` a link that is pressed in a message would lead to nothing."""
        cookie = secrets.token_urlsafe(32)
        self._let_in.append(_hash(cookie))
        there = web.Response(status=303, headers={"Location": ADDRESS})
        there.set_cookie(COOKIE, cookie, path=ADDRESS, httponly=True, secure=self._behind_a_proxy, samesite="Lax")
        return there

    def _is_let_in(self, cookie):
        given = _hash(cookie)
        return any([hmac.compare_digest(given, one) for one in self._let_in])


def keepers_page(word, *, key, night, limit, limits, clock, behind_a_proxy, scans=None):
    """The page for the server's program, made inside its loop; None without a word: then there is no such page for anybody. `key`: Sarvam's; `limit`: rupees over everything the
    ledger holds."""
    if word is None:
        return None
    scans = scans or Scans()
    client = AsyncSarvamAI(api_subscription_key=key)
    reader = ScanReader(client, asked, scans, Ledger(LEDGER, limit=limit), limits.rupees_for_scans, clock, log.info)
    return Keeper(word, Desk(scans, reader, night, clock, FILES), behind_a_proxy)


def _hash(text):
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).digest()
