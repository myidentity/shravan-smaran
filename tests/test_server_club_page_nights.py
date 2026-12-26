"""The club's page and the two nights: how far each of the club is, in which night, and nothing of Night Two for whoever has not finished Night One. Lines are written out: Night
One is read from 4 to 13, Night Two from 14 to 21; in the real book from 252 to 354, and from 355 to 463."""

import json

import pytest

from tests.both_nights import the_book_of
from tests.made_night import CALLED, night_in
from tests.server_club_page import INVITER, at_the_door


async def stands_at(club, name, furthest, line=None):
    page = await club.somebody(name)
    club.store.set_numbers(page.id, line or furthest, furthest)
    return page


@pytest.mark.parametrize(
    ("furthest", "night", "mine", "begins"),
    [(3, 1, "not_begun", 1), (4, 1, "begun", None), (12, 1, "begun", None), (13, 1, "finished", 2), (14, 2, "begun", None), (20, 2, "begun", None), (21, 2, "finished", None)],
)
async def test_the_reader_stands_in_the_night_of_her_furthest_line(tmp_path, made_night, furthest, night, mine, begins):
    async with at_the_door(tmp_path, made_night) as club:
        told = await club.told(await stands_at(club, "Meera", furthest))
        assert (told["night"], told["mine"], told["begins"]) == (night, mine, begins)


async def test_it_goes_by_the_furthest_line_and_not_by_the_one_she_hears_once_more(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        told = await club.told(await stands_at(club, "Meera", 17, line=6))
        assert (told["night"], told["mine"], told["begins"]) == (2, "begun", None)


@pytest.mark.parametrize(
    ("reader", "theirs"),
    [
        (4, ("finished", 1, 13)), (12, ("finished", 1, 13)), (13, ("ahead", 2, 13)), (14, ("ahead", 2, 17)), (16, ("beside", 2, 17)), (20, ("behind", 2, 17)), (21, ("behind", 2, 17)),
    ],
)  # fmt: skip
async def test_somebody_in_night_two_as_each_reader_is_told_of_them(tmp_path, made_night, reader, theirs):
    async with at_the_door(tmp_path, made_night) as club:
        her = await stands_at(club, "Meera", reader)
        await stands_at(club, "Ravi", 17)
        ravi = (await club.others(her))["Ravi"]
        assert (ravi["far"], ravi["night"], ravi["line"]) == theirs


@pytest.mark.parametrize(("ravi", "theirs"), [(3, ("not_begun", 1, 14)), (9, ("behind", 1, 14)), (13, ("finished", 1, 14)), (14, ("behind", 2, 14)), (21, ("finished", 2, 21))])
async def test_the_others_as_somebody_in_night_two_is_told_of_them(tmp_path, made_night, ravi, theirs):
    """Whether they have finished is said of THEIR night; the dot is on the bar of the reader's."""
    async with at_the_door(tmp_path, made_night) as club:
        her = await stands_at(club, "Meera", 17)
        await stands_at(club, "Ravi", ravi)
        told = (await club.others(her))["Ravi"]
        assert (told["far"], told["night"], told["line"]) == theirs


async def test_the_first_line_of_night_two_is_not_beside_the_last_of_night_one(tmp_path, made_night):
    """One line is no distance, but a beginning is."""
    async with at_the_door(tmp_path, made_night) as club:
        her = await stands_at(club, "Meera", 13)
        await stands_at(club, "Ravi", 14)
        assert (await club.others(her))["Ravi"]["far"] == "ahead"


@pytest.mark.parametrize("reader", [3, 4, 9, 12])
async def test_who_has_not_finished_night_one_is_told_the_same_whether_a_friend_has_finished_it_begun_the_next_or_finished_that(tmp_path, made_night, reader):
    async with at_the_door(tmp_path, made_night) as club:
        her, ravi = await stands_at(club, "Meera", reader), await stands_at(club, "Ravi", 13)
        before = await club.told(her)
        for furthest in (14, 17, 21):
            told_before = len(her.told)
            club.store.set_numbers(ravi.id, furthest, furthest)
            club.live.tell_club(1)
            assert await her.heard_since(told_before) == [], "not even an empty word: that would be a sign that he goes on"
            assert await club.told(her) == before and her.state["page"]["night"] == 1
        said = json.dumps(her.told, ensure_ascii=False)
        assert not [name for name in CALLED.values() if name in said] and '"night": 2' not in said


async def test_a_friend_who_reads_night_two_at_home_right_now_is_no_news_for_who_is_inside_one(tmp_path, made_night):
    """Through the real way: "Begin", and lines before her eyes."""
    async with at_the_door(tmp_path, made_night) as club:
        her, after_one, ravi = await stands_at(club, "Meera", 8), await stands_at(club, "Asha", 13), await stands_at(club, "Ravi", 13)
        await club.told(her)
        before = len(her.told)
        own = await club.server.alone()
        await own.hello(secret=ravi.secret)
        assert (await own.press("go_on", way="eye", night=2))["t"] == "ok"
        await own.view(14, 18)
        await own.press("here")
        await after_one.until(lambda state: any(one["name"] == "Ravi" and one["night"] == 2 for one in state["page"]["people"]))
        assert await her.heard_since(before) == []


@pytest.mark.parametrize(("furthest", "mine"), [(3, "not_begun"), (8, "begun"), (13, "finished"), (17, "finished")])
async def test_with_one_night_here_there_is_no_other(tmp_path, furthest, mine):
    """Also for whoever has read further while the other one was here."""
    async with at_the_door(tmp_path, night_in(tmp_path / "book", nights=1)) as club:
        her = await stands_at(club, "Meera", furthest)
        for name, line in (("Ravi", 17), ("Asha", 13)):
            await stands_at(club, name, line)
        told = await club.told(her)
        assert (told["night"], told["mine"]) == (1, mine) and told["begins"] != 2
        assert [(one["far"], one["night"], one["line"]) for one in told["people"] if one["name"] != INVITER] == [("finished", 1, 13)] * 2


@pytest.mark.parametrize(
    ("reader", "night", "begins", "theirs"),
    [(300, 1, None, ("finished", 1, 354)), (353, 1, None, ("finished", 1, 354)), (354, 1, 2, ("ahead", 2, 354)), (355, 2, None, ("ahead", 2, 400)), (463, 2, None, ("behind", 2, 400))],
)
async def test_in_the_real_book_night_one_ends_at_354(tmp_path, reader, night, begins, theirs):
    async with at_the_door(tmp_path, the_book_of(2, tmp_path)) as club:
        her = await stands_at(club, "Meera", reader)
        await stands_at(club, "Ravi", 400)
        told = await club.told(her)
        ravi = next(one for one in told["people"] if one["name"] == "Ravi")
        assert (told["night"], told["begins"]) == (night, begins) and (ravi["far"], ravi["night"], ravi["line"]) == theirs
