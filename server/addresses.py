"""Where a page comes from, and the mark by which that is counted. The address itself is written nowhere, neither into the store nor into
a log: a mark is made of it with a random key, and the key is thrown away when the day turns, so that nobody can find the way back.
"""

import hashlib
import hmac
import ipaddress
import logging
import secrets

from book.day import day_of

log = logging.getLogger("server")

HEADER = "X-Forwarded-For"
A_HOUSE = 64  # bits of an IPv6 address; whoever has these has all that follow
MARK = 16  # letters


class AddressOf:
    """The address that a request comes from. Behind a proxy it is the last one in the header, which the proxy has written itself;
    whatever stands before it, and the whole header where there is no proxy, anybody can write."""

    def __init__(self, behind_a_proxy):
        self._behind_a_proxy, self._said = behind_a_proxy, False

    def __call__(self, request):
        own = _counted(request.remote or "") or "unknown"
        named = request.headers.getall(HEADER, [])
        if self._behind_a_proxy:
            return _counted(",".join(named).rpartition(",")[2].strip()) or own
        if named and not self._said:
            self._said = True
            log.warning("%s comes with a request, but --behind-a-proxy was not given: everybody counts as one address", HEADER)
        return own


def _counted(text):
    """What counts as one address, or None if this is none."""
    try:
        address = ipaddress.ip_address(text)
    except ValueError:
        return None
    if address.version == 4:
        return str(address)
    if address.ipv4_mapped:
        return str(address.ipv4_mapped)
    return str(ipaddress.IPv6Network((int(address), A_HOUSE), strict=False).network_address)


class Addresses:
    """The marks of today. Not to be used inside a change of the store: a new day is a change of its own."""

    def __init__(self, store, clock):
        self._store, self._clock = store, clock
        self._day = self._key = self._asked = None

    def turned(self):
        """Whether a new day has begun since this was last asked. Every mark from before is gone then."""
        self._today()
        before, self._asked = self._asked, self._day
        return before != self._day

    def _today(self):
        day = day_of(self._clock())
        if day == self._day:
            return
        key = self._store.day_key(day)
        if key is None:
            key = secrets.token_bytes(32)
            with self._store.change():
                self._store.begin_day(day, key)
        self._day, self._key = day, key

    def mark(self, address):
        self._today()
        return hmac.new(self._key, address.encode(), hashlib.sha256).hexdigest()[:MARK]
