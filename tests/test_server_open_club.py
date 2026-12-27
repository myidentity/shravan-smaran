"""Starting a club that anybody may find, through the whole server: nothing of it is written before the guard has let its name and its sentence pass. `MESSAGES.md`, "Starting one that anybody may
find". What the guard itself makes of words: `test_guard.py`."""

import asyncio

import pytest

from tests.guard_stand_ins import MadeGuard
from tests.server_club_shelf import ABOUT, ASHA, NIKHIL, Shelf, running
from worker.guard import NO_ANSWER, NOT, OVER, PASSES

WANTED = {"code": "en", "kind": "letters", "name": "Late readers", "her": ASHA, "friends": [], "hour": None, "open": True, "about": ABOUT}


class Open(Shelf):
    def __init__(self, server):
        super().__init__(server)
        self.guard = self.live.guard = MadeGuard()

    async def starts(self, page=None, **other):
        """The answer to the press."""
        page = page or await self.visit()
        return await page.press("start_club", **{**WANTED, **other})

    def looked_at(self):
        assert all(len(texts) == 1 for texts, _ in self.guard.looks)
        return [texts[0] for texts, _ in self.guard.looks]

    def clubs(self):
        return [(club.name, club.door, club.about) for club in self.store.all("SELECT * FROM clubs WHERE alone = 0 AND name <> 'The well readers' ORDER BY id")]

    def nothing_was_made(self):
        return self.clubs() == [] and self.store.all("SELECT * FROM people WHERE NOT inviter OR name = 'Asha'") == [] and self.store.all("SELECT * FROM addresses") == []

    async def all_looks_are_over(self):
        self.guard.let_go()
        async with asyncio.timeout(3):
            while self.live.errands:
                await asyncio.sleep(0.005)


@pytest.fixture
async def shelf(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        yield Open(server)


def told(page):
    return [message["t"] for message in page.told]


@pytest.mark.parametrize("kind", ["together", "apart", "letters"])
async def test_what_has_passed_stands_on_the_shelf_in_one_change_and_she_is_told_as_for_any_club(shelf, kind):
    page = await shelf.visit()
    assert (await shelf.starts(page, kind=kind))["t"] == "ok"
    assert told(page)[-3:] == ["who", "started", "ok"] and shelf.clubs() == [("Late readers", "open", ABOUT)]
    assert await shelf.names() == ["Late readers"]
    assert shelf.looked_at() == ["Late readers", ABOUT], "each by itself: so it can be said which of them cannot stand there"


async def test_the_guard_looks_at_just_the_words_that_will_stand_there(shelf):
    await shelf.starts(name="  Late \n readers\u202e ", about="x" * 81)
    assert tuple(shelf.looked_at()) == ("Late readers", "x" * 80) == shelf.clubs()[0][::2]


async def test_a_sentence_may_be_left_out(shelf):
    for about in (None, "", "  ", 7):
        await shelf.starts(about=about, name=f"Readers {about}")
    assert shelf.looked_at() == ["Readers None", "Readers", "Readers", "Readers 7"] and [about for *_, about in shelf.clubs()] == [None] * 4


@pytest.mark.parametrize("answer, why", [(NOT, "words"), (NO_ANSWER, "wait"), (OVER, "day"), (None, "wait"), ("something else", "wait")])
@pytest.mark.parametrize("of", ["the name", "the sentence", "both"])
async def test_whatever_is_not_a_pass_of_both_makes_nothing_at_all(shelf, answer, why, of):
    shelf.guard.of = {text: answer for text, place in (("Late readers", "the name"), (ABOUT, "the sentence")) if of in (place, "both")}
    page = await shelf.visit()
    said = await shelf.starts(page)
    assert {**said, "which": None} == {"t": "sorry", "n": page.n, "why": why, "which": None}
    assert shelf.nothing_was_made() and await shelf.names() == [] and page.secret is None


@pytest.mark.parametrize("name, about, which", [(NOT, PASSES, "name"), (PASSES, NOT, "about"), (NOT, NOT, "name"), (NOT, NO_ANSWER, "name"), (NO_ANSWER, NOT, "about"), (OVER, NOT, "about")])
async def test_a_no_says_whether_it_is_of_the_name_or_of_the_sentence(shelf, name, about, which):
    shelf.guard.of = {"Late readers": name, ABOUT: about}
    page = await shelf.visit()
    assert await shelf.starts(page) == {"t": "sorry", "n": page.n, "why": "words", "which": which}


@pytest.mark.parametrize("name, about, why", [(NO_ANSWER, PASSES, "wait"), (PASSES, OVER, "day"), (OVER, NO_ANSWER, "day")])
async def test_whatever_else_came_is_said_of_neither(shelf, name, about, why):
    shelf.guard.of = {"Late readers": name, ABOUT: about}
    page = await shelf.visit()
    assert await shelf.starts(page) == {"t": "sorry", "n": page.n, "why": why}


async def test_nor_does_who_starts_it_have_a_name_that_says_where_they_are_to_be_found(shelf):
    page = await shelf.visit()
    assert await shelf.starts(page, her={"name": "98860 12345", "colour": 0}) == {"t": "sorry", "n": page.n, "why": "words", "which": "her"}
    assert shelf.guard.looks == [] and shelf.nothing_was_made()
    assert (await shelf.starts(page, her={"name": "98860 12345", "colour": 0}, open=False))["t"] == "ok", "among people who know each other nothing is said of it"


async def test_without_a_guard_no_club_is_open(shelf):
    shelf.live.guard = None
    page = await shelf.visit()
    assert (await shelf.starts(page))["why"] == "wait" and shelf.nothing_was_made()


async def test_nothing_is_written_while_the_guard_looks(shelf):
    shelf.guard.hold()
    page = await shelf.visit()
    page.n += 1
    await page.send(t="start_club", n=page.n, **WANTED)
    assert (await page.press("here"))["t"] == "ok"
    assert len(shelf.guard.looks) == 2 and shelf.nothing_was_made()
    await shelf.all_looks_are_over()
    assert len(shelf.clubs()) == 1


async def test_a_club_by_invitation_goes_to_no_guard_and_to_no_shelf(shelf):
    assert (await shelf.starts(open=False, friends=[NIKHIL]))["t"] == "ok"
    assert shelf.guard.looks == [] and [door for _, door, _ in shelf.clubs()] == ["invited"] and await shelf.names() == []
    assert shelf.clubs()[0][2] is None, "what it is for is asked of an open club alone"


async def test_no_name_waits_in_it(shelf):
    assert (await shelf.starts(friends=[NIKHIL]))["t"] == "sorry" and shelf.nothing_was_made() and shelf.guard.looks == []


# What is looked at for nothing is not looked at


@pytest.mark.parametrize("other", [{"her": {"name": " ", "colour": 0}}, {"name": "\u200b"}, {"kind": "evening"}, {"code": "mr"}, {"kind": "together", "hour": {"days": 9, "half_hour": 40}}])
async def test_what_cannot_be_started_anyway_goes_to_no_guard(shelf, other):
    assert (await shelf.starts(**other))["t"] == "sorry" and shelf.guard.looks == []


async def test_who_is_in_a_club_already_starts_none_and_pays_for_no_look(shelf):
    shelf.opens("Early readers")
    assert (await shelf.starts(await shelf.visit(shelf.secret)))["why"] == "in_club" and shelf.guard.looks == []


# Twice, and gone


async def test_the_same_press_twice_while_the_guard_looks_makes_one_club(shelf):
    shelf.guard.hold()
    page = await shelf.visit()
    for n in (101, 102):
        await page.send(t="start_club", n=n, **WANTED)
    await page.press("here")
    await shelf.all_looks_are_over()
    await page.press("here")
    links = [message["link"] for message in page.told if message["t"] == "started"]
    assert len(shelf.clubs()) == 1 and len(links) == 2 and links[0] == links[1] and told(page).count("who") == 1
    assert [message["n"] for message in page.told if message["t"] == "ok"][-3:-1] == [101, 102]


async def test_the_press_whose_answer_was_lost_gives_the_same_club_and_needs_no_look(shelf):
    page = await shelf.visit()
    await shelf.starts(page)
    again = await shelf.visit(page.secret)
    assert (await shelf.starts(again))["t"] == "ok" and len(shelf.clubs()) == 1 and len(shelf.guard.looks) == 2


async def test_a_club_by_invitation_of_a_moment_ago_is_not_taken_for_the_open_one(shelf):
    page = await shelf.visit()
    await shelf.starts(page, open=False)
    assert (await shelf.starts(page))["why"] == "in_club" and [door for _, door, _ in shelf.clubs()] == ["invited"]


async def test_when_the_page_has_gone_meanwhile_nothing_is_made(shelf):
    shelf.guard.hold()
    page = await shelf.visit()
    await page.send(t="start_club", n=9, **WANTED)
    await page.press("here")
    await page.socket.close()
    async with asyncio.timeout(3):
        while len(shelf.live.pages) > 0:
            await asyncio.sleep(0.005)
    await shelf.all_looks_are_over()
    assert len(shelf.guard.looks) == 2 and shelf.nothing_was_made()


@pytest.mark.parametrize("on_the_same_line", [True, False])
async def test_when_the_page_has_said_hello_anew_meanwhile_nothing_is_made_of_the_older_press_and_the_next_one_makes_one(shelf, on_the_same_line):
    shelf.guard.hold()
    page = await shelf.visit()
    await page.send(t="start_club", n=9, **WANTED)
    await page.press("here")
    newer = page if on_the_same_line else await shelf.visit()
    if not on_the_same_line:
        newer.word = page.word
    await newer.hello(fresh=False)
    await shelf.all_looks_are_over()
    assert shelf.nothing_was_made()
    assert (await shelf.starts(newer))["t"] == "ok" and len(shelf.clubs()) == 1


# Who pays, and how many


async def test_a_look_is_paid_by_whoever_starts_it_and_by_the_address(shelf):
    await shelf.starts()
    reader = await shelf.server.reader()
    await shelf.starts(await shelf.visit(reader.secret), name="Early readers")
    (_, nobody), _, (_, somebody), _ = shelf.guard.looks
    assert nobody.room is None and nobody.mark and somebody.mark == nobody.mark
    assert somebody.room.endswith(f"-{reader.number}") and somebody.room.startswith("entry-")


async def test_five_looks_a_day_from_one_address_and_on_the_next_day_again(shelf):
    now = shelf.live.clock()
    shelf.live.starting._clock = lambda: now
    shelf.guard.answer = NOT
    page = await shelf.visit()
    assert [(await shelf.starts(page, name=f"Readers {k}"))["why"] for k in range(6)] == ["words"] * 5 + ["day"]
    assert len(set(shelf.looked_at()) - {ABOUT}) == 5
    now += 24 * 60 * 60
    assert (await shelf.starts(page, name="Readers 6"))["why"] == "words"


async def test_the_same_words_are_one_look_however_often_nobody_answers(shelf):
    shelf.guard.answer = NO_ANSWER
    page = await shelf.visit()
    assert [(await shelf.starts(page))["why"] for _ in range(7)] == ["wait"] * 7


async def test_what_the_guard_knows_already_uses_up_none_of_the_five(shelf):
    page = await shelf.visit()
    shelf.guard.answer = NOT
    shelf.guard.known = {(f"Readers {k}",) for k in range(6)} | {(ABOUT,)}
    assert [(await shelf.starts(page, name=f"Readers {k}"))["why"] for k in range(6)] == ["words"] * 6


async def test_a_name_that_it_knows_with_a_sentence_that_it_does_not_is_one_of_the_five(shelf):
    page = await shelf.visit()
    shelf.guard.answer, shelf.guard.known = NOT, {("Late readers",)}
    assert [(await shelf.starts(page, about=f"For {k}"))["why"] for k in range(6)] == ["words"] * 5 + ["day"]
