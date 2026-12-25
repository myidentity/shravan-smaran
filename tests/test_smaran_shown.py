"""What a page is told of the cards, in the reader's own language, and the voice of a card under its address."""

import pytest

from server.db import open_db
from server.live import Times
from server.moves import Refused
from server.smaran.cards import Cards, without_time
from server.smaran.sound import file_of
from tests.made_night import LINES
from tests.made_talk import talk_in
from tests.server_club import MadeClub
from tests.server_web import running
from tests.smaran_cards import ENGLISH, KANNADA, card_in, set_in

QUICK = Times(count=0.05, leaves_room=60, left_out=60, look_at_store=0.05)


@pytest.fixture
def made(tmp_path, made_night):
    made = MadeClub(tmp_path / "club.db", made_night)
    made.db = made.store.db
    made.cards = Cards(made.store, made_night, made.clock)
    made.anna, made.bina = (made.moves.new_person(made.club, language, "a-page")[0] for language in ("en", "kn"))
    return made


def test_a_card_is_told_whole_and_the_same_to_each_in_their_language(made):
    discussion = talk_in(made.db, made.club.id, (made.anna, made.bina))
    wanted = made.db.execute("SELECT id FROM card_sets WHERE discussion = ?", (discussion,)).fetchone()["id"]
    _, copies = card_in(made.db, wanted, (made.anna, made.bina))
    for person, language, text in ((made.anna, "en", ENGLISH), (made.bina, "kn", KANNADA)):
        assert made.cards.shown(person) == [
            {
                "number": copies[person],
                "state": "new",
                "in_ms": 0,
                "from": "discussion",
                "line": 5,
                "quote": LINES[language][5],
                "question": text["question"],
                "title": text["title"],
                "points": text["points"].split("\n"),
                "sounds": {"question": None, "idea": None},
            }
        ]


def test_the_cards_of_a_night_say_so_and_all_come_in_their_order(made):
    night = set_in(made.db, made.anna)
    for line in (7, 5, 6):
        card_in(made.db, night, (made.anna,), line=line)
    assert [(card["from"], card["line"]) for card in made.cards.shown(made.anna)] == [("night", 7), ("night", 5), ("night", 6)]


def test_whoever_reads_in_another_language_now_finds_the_card_whole_in_english(made):
    """Never half in one language and half in another, and no card is lost."""
    card_in(made.db, set_in(made.db, made.anna), (made.anna,), texts=(("en", ENGLISH),))
    made.moves.language(made.anna, "kn")
    [card] = made.cards.shown(made.anna)
    assert (card["question"], card["quote"]) == (ENGLISH["question"], LINES["en"][5])


def test_the_clock_alone_makes_no_news(made):
    _, copies = card_in(made.db, set_in(made.db, made.anna), (made.anna,))
    made.cards.got_it(made.anna, copies[made.anna])
    before = made.cards.shown(made.anna)
    for seconds in (1, 2 * 86_400):
        made.clock.now += seconds
        after = made.cards.shown(made.anna)
        assert after != before and without_time(after) == without_time(before)
    made.cards.read_card(made.anna, copies[made.anna], "idea")
    assert without_time(made.cards.shown(made.anna)) != without_time(before)


# "Read it to me"


def sounds(made, person):
    [card] = made.cards.shown(person)
    return card["sounds"]


def test_the_voice_is_wanted_once_for_a_card_a_side_and_a_language(made):
    card, copies = card_in(made.db, set_in(made.db, made.anna), (made.anna, made.bina))
    for _ in range(2):
        made.cards.read_card(made.anna, copies[made.anna], "question")
    assert sounds(made, made.anna) == {"question": "wanted", "idea": None}
    assert sounds(made, made.bina) == {"question": None, "idea": None}, "hers is in another language"
    made.cards.read_card(made.bina, copies[made.bina], "question")
    rows = made.db.execute("SELECT card, side, language, state FROM card_sounds ORDER BY language").fetchall()
    assert [tuple(row) for row in rows] == [(card, "question", "en", "wanted"), (card, "question", "kn", "wanted")]


def test_who_reads_in_the_same_language_finds_the_voice_made(made):
    chitra, _ = made.moves.new_person(made.club, "en", "a-page")
    _, copies = card_in(made.db, set_in(made.db, made.anna), (made.anna, chitra))
    made.cards.read_card(made.anna, copies[made.anna], "idea")
    made.db.execute("UPDATE card_sounds SET state = 'made'")
    word = made.db.execute("SELECT word FROM card_sounds").fetchone()["word"]
    assert sounds(made, chitra) == {"question": None, "idea": f"/card-sound/{word}.m4a"} and len(word) > 40
    made.cards.read_card(chitra, copies[chitra], "idea")
    assert sounds(made, chitra)["idea"].endswith(f"{word}.m4a"), "a voice that is there is not made again"


def test_a_voice_that_failed_is_wanted_again_at_the_next_press(made):
    _, copies = card_in(made.db, set_in(made.db, made.anna), (made.anna,))
    made.cards.read_card(made.anna, copies[made.anna], "idea")
    made.db.execute("UPDATE card_sounds SET state = 'failed'")
    assert sounds(made, made.anna)["idea"] == "failed"
    made.cards.read_card(made.anna, copies[made.anna], "idea")
    assert sounds(made, made.anna)["idea"] == "wanted"


@pytest.mark.parametrize("side", [None, "quote", "", [], 1])
def test_a_card_has_two_sides(made, side):
    _, copies = card_in(made.db, set_in(made.db, made.anna), (made.anna,))
    with pytest.raises(Refused):
        made.cards.read_card(made.anna, copies[made.anna], side)


async def test_the_address_gives_only_what_stands_in_the_table_as_made(tmp_path, made_night):
    async with running(tmp_path, made_night, times=QUICK) as server:
        one = await server.browser()
        await one.hello()
        await one.press("language", code="en")
        db = open_db(server.db_path)
        _, copies = card_in(db, set_in(db, one.id), (one.id,))
        assert (await one.press("cards"))["t"] == "ok"
        assert (await one.press("read_card", card=copies[one.id], side="idea"))["t"] == "ok"
        word = db.execute("SELECT word FROM card_sounds").fetchone()["word"]
        file = file_of(db, word)
        file.parent.mkdir()
        file.write_bytes(b"a sound of twenty by")
        (file.parent / "stray.m4a").write_bytes(b"nobody asked for it")
        assert [await status(server, name) for name in (word, "stray", "x" * 43, "..%2Fclub")] == [404] * 4
        db.execute("UPDATE card_sounds SET state = 'made'")
        address = await sound_of(one)
        async with server.http.get(server.address + address, headers={"Range": "bytes=2-6"}) as answer:
            assert (answer.status, await answer.read(), answer.content_type) == (206, b"sound", "audio/mp4")
        assert await status(server, "stray") == 404


async def status(server, word):
    async with server.http.get(f"{server.address}/card-sound/{word}.m4a") as answer:
        return answer.status


async def sound_of(browser):
    """Waits until the page has been told an address."""
    while True:
        message = await browser.next()
        if message["t"] == "cards" and str(message["cards"][0]["sounds"]["idea"]).startswith("/"):
            return message["cards"][0]["sounds"]["idea"]
