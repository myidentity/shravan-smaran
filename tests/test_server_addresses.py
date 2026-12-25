"""An address is counted by a mark that nobody can trace back to it, and that is thrown away when the day turns."""

import logging
from datetime import datetime

import pytest
from aiohttp.test_utils import make_mocked_request

from book.day import INDIA
from server.addresses import Addresses, AddressOf
from server.store import Store
from tests.server_club import Clock

PROXY = "127.0.0.1"


def asked(of, remote=PROXY, *forwarded):
    headers = [("X-Forwarded-For", value) for value in forwarded]
    return of(make_mocked_request("GET", "/ws", headers=headers).clone(remote=remote))


def test_without_a_proxy_the_connections_own_address_counts_whatever_the_header_says():
    assert asked(AddressOf(False), "203.0.113.5", "198.51.100.7") == "203.0.113.5"


def test_behind_a_proxy_the_last_value_counts_which_only_the_proxy_can_have_written():
    of = AddressOf(True)
    assert asked(of, PROXY, "198.51.100.7") == "198.51.100.7"
    assert asked(of, PROXY, "10.0.0.1, 203.0.113.5,198.51.100.7 ") == "198.51.100.7"
    assert asked(of, PROXY, "10.0.0.1", "198.51.100.7") == "198.51.100.7", "a header that came twice"


@pytest.mark.parametrize("header", [(), ("",), ("unknown",), ("198.51.100.7, a letter to my mother",)])
def test_a_proxy_that_names_no_address_leaves_the_connections_own(header):
    assert asked(AddressOf(True), PROXY, *header) == PROXY


def test_of_ipv6_the_first_half_counts_for_a_house_has_all_the_rest():
    of = AddressOf(True)
    house = {asked(of, PROXY, one) for one in ("2001:db8:1:2::1", "2001:db8:1:2:aaaa:bbbb:cccc:dddd")}
    assert len(house) == 1 and asked(of, PROXY, "2001:db8:1:3::1") not in house
    assert asked(of, PROXY, "::ffff:198.51.100.7") == "198.51.100.7"


def test_a_header_that_is_not_believed_is_said_once_and_without_any_address(caplog):
    caplog.set_level(logging.DEBUG)
    of = AddressOf(False)
    for _ in range(3):
        asked(of, "203.0.113.5", "198.51.100.7")
    assert len(caplog.records) == 1 and "--behind-a-proxy" in caplog.text
    assert "203.0" not in caplog.text and "198.51" not in caplog.text
    asked(AddressOf(True), PROXY, "198.51.100.7")
    asked(AddressOf(False), "203.0.113.5")
    assert len(caplog.records) == 1


@pytest.fixture
def store(tmp_path):
    return Store(tmp_path / "club.db")


def at(*moment):
    return Clock(datetime(*moment, tzinfo=INDIA).timestamp())


def test_the_same_address_has_the_same_mark_all_day_also_after_a_new_start(store):
    clock = at(2026, 12, 25, 5, 0)
    mark = Addresses(store, clock).mark("198.51.100.7")
    clock.now = at(2026, 12, 26, 4, 59).now
    again = Addresses(store, clock)
    assert again.mark("198.51.100.7") == mark != again.mark("198.51.100.8")


def test_at_five_in_india_the_key_and_everything_marked_by_it_are_gone(store, made_night):
    clock = at(2026, 12, 26, 4, 59)
    addresses = Addresses(store, clock)
    mark = addresses.mark("198.51.100.7")
    day, key = store.db.execute("SELECT day, key FROM day_key").fetchone()
    person = store.add_reader("en", "ear", "reading", made_night.first, "a-page", clock())
    store.set_seen(person, clock())
    store.set_mark(person, mark)
    store.add_new_person(day, mark)
    assert addresses.turned() is True and addresses.turned() is False, "at the start every page is marked"
    clock.now += 60
    assert addresses.turned() is True and addresses.turned() is False
    assert addresses.mark("198.51.100.7") != mark and store.mark_of(person) is None
    assert [tuple(row) for row in store.db.execute("SELECT day FROM day_key")] == [("2026-12-26",)]
    assert store.day_key("2026-12-26") != key and store.day_key(day) is None
    assert store.db.execute("SELECT count(*) FROM addresses").fetchone()[0] == 0


def test_no_address_stands_in_the_store(store, tmp_path):
    clock = at(2026, 12, 25, 12, 0)
    addresses = Addresses(store, clock)
    store.add_new_person("2026-12-25", addresses.mark("198.51.100.7"))
    kept = b"".join(path.read_bytes() for path in tmp_path.iterdir())
    assert b"198.51" not in kept and addresses.mark("198.51.100.7").encode() in kept
