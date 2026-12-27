"""Letters through the server: who is told what of them, and when; and that nobody is told a word who may not be."""

import json

import pytest

from tests.made_night import LAST
from tests.server_letters import ASHA, MEERA, NIKHIL, last_told, told_next, told_until, words, writing
from tests.server_visitor import visitor

WORDS = "I would have been too shy as well. Zibbledorf!"


def nights(page):
    return page.state["page"]["nights"]


def all_told(page, since=0):
    return json.dumps(page.told[since:], ensure_ascii=False)


def gives_nothing_away(page, letter, since=0):
    """Nothing that this page was told holds a word of the letter, its number, its length or its time."""
    told = all_told(page, since)
    assert "Zibbledorf" not in told and str(letter.number) not in told and str(int(letter.sent_at)) not in told
    assert "letters" not in [message["t"] for message in page.told[since:]]
    assert not {"words", "number", "length", "sent_at", "count"} & set(json.dumps(nights(page) if page.state.get("page") else []).split('"'))


# Who has finished


async def test_they_are_told_whole_the_oldest_first_and_the_answer_comes_before(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        assert (await club.writes(asha, "One.\nTwo ❤️"))["t"] == "ok" and (await club.writes(meera, "Three."))["t"] == "ok"
        told = await club.opens(meera)
        first, second = club.rows("letters")
        assert [message["t"] for message in meera.told[-2:]] == ["ok", "letters"]
        assert told == {
            "t": "letters", "night": 1, "today": {"left": 19},
            "readers": [{"name": ASHA, "colour": 0, "language": "en"}, {"name": NIKHIL, "colour": 3, "language": "kn"}],
            "letters": [
                {"number": first.number, "name": ASHA, "colour": 0, "you": False, "words": "One.\nTwo ❤️", "written": "en", "own": None, "comes": False},
                {"number": second.number, "name": MEERA, "colour": 1, "you": True, "words": "Three.", "written": "en", "own": None, "comes": False},
            ],
        }  # fmt: skip


async def test_every_page_that_has_them_open_is_told_when_one_is_sent_and_no_other(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three(nikhil="en")
        for page in (asha, meera):
            await club.opens(page)
        await club.writes(asha, WORDS)
        assert words(await told_next(asha)) == words(await told_next(meera)) == [WORDS]
        await nikhil.until(lambda state: state["page"]["nights"])
        assert last_told(nikhil) is None and "Zibbledorf" not in all_told(nikhil)


async def test_after_letters_shut_and_after_leaving_the_page_nothing_more_is_told(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        await club.opens(meera)
        await meera.send(t="letters_shut")
        since = len(meera.told)
        await club.writes(asha, WORDS)
        assert "letters" not in [message["t"] for message in await meera.heard_since(since)]


async def test_who_reads_what_is_said_as_it_is_now(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha = await club.started()
        club.finishes(asha)
        assert (await club.opens(asha))["readers"] == [], "a name that waits is no reader"
        await club.comes(MEERA, "kn")
        assert (await told_next(asha))["readers"] == [{"name": MEERA, "colour": 1, "language": "kn"}]


# The wall


async def test_who_has_not_finished_is_told_who_has_written_and_nothing_else(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        club.store.write("UPDATE people SET furthest = ? WHERE id = ?", LAST - 1, meera.id)
        await club.writes(asha, WORDS)
        letter = club.rows("letters")[0]
        for t, what in (("letters", {"night": 1}), ("send_letter", {"night": 1, "typed": 4, "words": "Me too"})):
            assert (await meera.press(t, **what)) == {"t": "sorry", "n": meera.n, "why": "not_finished"}
        assert (await meera.press("take_back", letter=letter.number)) == {"t": "sorry", "n": meera.n}
        await club.writes(asha, WORDS)
        await meera.heard_since(0)
        assert nights(meera) == [{"night": 1, "open": False, "new": True, "you": False, "wrote": [{"name": ASHA, "colour": 0}]}]
        gives_nothing_away(meera, letter)


async def test_from_the_beginning_closes_nothing(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        await club.writes(asha, WORDS)
        own = await club.own_book(meera)
        assert (await own.press("restart", way="eye"))["t"] == "ok"
        back = await club.server.browser(like=meera)
        await back.hello()
        assert nights(back)[0]["open"] and words(await club.opens(back)) == [WORDS]


async def test_a_guest_at_the_door_is_told_nothing_of_letters(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, *_ = await club.three()
        guest = await club.server.browser()
        await guest.hello()
        await club.writes(asha, WORDS)
        letter = club.rows("letters")[0]
        for t, what in (("letters", {"night": 1}), ("send_letter", {"night": 1, "typed": 4, "words": "Me"}), ("take_back", {"letter": letter.number})):
            assert (await guest.press(t, **what)) == {"t": "sorry", "n": guest.n}
        await guest.send(t="letters_shut")
        await guest.heard_since(0)
        assert guest.state["page"] is None and '"nights"' not in all_told(guest)
        gives_nothing_away(guest, letter)


async def test_nor_is_somebody_of_another_club_who_has_finished(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, *_ = await club.three()
        await club.writes(asha, WORDS)
        letter, first = club.rows("letters")[0], club.server.link
        ravi = await club.started(name="Another club", her={"name": "Ravi", "colour": 0})
        club.finishes(ravi)
        assert (await club.opens(ravi))["letters"] == [] and nights(ravi) == []
        assert (await ravi.press("take_back", letter=letter.number))["t"] == "sorry"
        club.server.link = first
        await club.writes(asha, WORDS)
        await ravi.heard_since(0)
        assert "Zibbledorf" not in all_told(ravi) and str(letter.number) not in all_told(ravi) and not last_told(ravi)["letters"]
        assert club.row(letter.number).words == WORDS


async def test_a_club_of_another_way_has_no_letters(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        her = await club.started(kind="apart")
        club.finishes(her)
        for t, what in (("letters", {"night": 1}), ("send_letter", {"night": 1, "typed": 4, "words": "Me"})):
            assert (await her.press(t, **what)) == {"t": "sorry", "n": her.n}
        assert set(her.state["page"]) == {"people", "mine", "night", "begins", "doors"} and "language" not in her.state["page"]["people"][0]


async def test_who_goes_to_another_club_with_them_open_is_told_no_more(tmp_path, made_night):
    """The store says it, at each telling: her page still shows them."""
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        await club.opens(meera)
        elsewhere = club.store.start_club("Elsewhere", "letters", None, club.clock())[0]
        club.store.write("UPDATE people SET club = ? WHERE id = ?", elsewhere, meera.id)
        since = len(meera.told)
        club.live.letters.kept.send(asha.id, club.club.id, 1, 5, WORDS)
        club.live.letters.tell_open(club.club.id)
        assert [message["t"] for message in await meera.heard_since(since) if message["t"] == "letters"] == [], "not even that there is none"


async def test_a_freed_name_reads_no_more_and_what_it_wrote_is_the_clubs_and_nobodys(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three(nikhil="en")
        await club.writes(meera, "Mine. Quonk!")
        for page in (asha, meera):
            await club.opens(page)
        since, number = len(meera.told), club.rows("letters")[0].number
        assert (await asha.press("let_in_again", person=meera.id))["t"] == "ok"
        assert [reader["name"] for reader in last_told(asha)["readers"]] == [NIKHIL], "she has no browser"
        await club.writes(asha, WORDS)
        for t, what in (("letters", {"night": 1}), ("take_back", {"letter": number})):
            assert (await meera.press(t, **what))["t"] == "sorry"
        assert "Zibbledorf" not in all_told(meera, since) and "letters" not in [message["t"] for message in meera.told[since:]]

        again = await club.comes(MEERA)
        assert nights(again) == [{"night": 1, "open": True, "new": True, "you": False, "wrote": [{"name": MEERA, "colour": 1}, {"name": ASHA, "colour": 0}]}]
        told = await club.opens(again)
        assert [(letter["name"], letter["you"]) for letter in told["letters"]] == [(MEERA, False), (ASHA, False)] and told["today"] == {"left": 20}
        assert (await again.press("take_back", letter=number))["t"] == "sorry" and club.row(number).words == "Mine. Quonk!"


async def test_who_takes_a_freed_name_has_seen_no_letter_yet(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        await club.writes(asha, WORDS)
        await meera.until(lambda state: state["page"]["nights"])
        assert (await asha.press("let_in_again", person=meera.id))["t"] == "ok"
        assert nights(await club.comes(MEERA))[0]["new"]


async def test_freeing_a_name_is_one_change_with_its_letters(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        await club.writes(meera)
        club.store.write("CREATE TRIGGER full BEFORE UPDATE OF named ON people BEGIN SELECT RAISE(ABORT, 'full'); END")
        assert (await asha.press("let_in_again", person=meera.id))["t"] == "sorry"
        assert club.rows("letters")[0].person == meera.id


# Sending


async def test_the_same_press_twice_and_one_after_a_lost_answer_is_one_letter(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        press = {"t": "send_letter", "night": 1, "typed": 77, "words": WORDS}
        await asha.send(n=501, **press)
        await asha.send(n=502, **press)
        assert (await club.writes(asha, WORDS, typed=77))["t"] == "ok"
        assert [message["t"] for message in asha.told if message.get("n") in (501, 502)] == ["ok", "ok"]
        again = await club.server.browser(like=asha)
        await again.hello()
        assert (await club.writes(again, WORDS, typed=77))["t"] == "ok"
        assert len(club.rows("letters")) == 1 and (await club.writes(meera, WORDS, typed=77))["t"] == "ok"
        assert len(club.rows("letters")) == 2, "another's number is another's"


async def test_20_in_a_day_by_the_number_that_stands_in_the_limits(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        for number in range(20):
            assert (await club.writes(asha, f"{number}"))["t"] == "ok"
        assert (await asha.press("take_back", letter=club.rows("letters")[3].number))["t"] == "ok"
        assert (await club.writes(asha)) == {"t": "sorry", "n": asha.n, "why": "day"}
        assert (await club.opens(asha))["today"] == {"left": 0} and (await club.writes(meera))["t"] == "ok"
        club.clock.now += 86400
        assert (await club.writes(asha))["t"] == "ok"


@pytest.mark.parametrize(("typed", "why"), [("a" * 501, "long"), (" \u200d\n", "nothing"), (None, None), (7, None)])
async def test_what_is_no_letter_is_refused_and_says_why(tmp_path, made_night, typed, why):
    async with writing(tmp_path, made_night) as club:
        asha, *_ = await club.three()
        answer = await club.writes(asha, typed)
        assert (answer["t"], answer.get("why")) == ("sorry", why) and club.rows("letters") == []


async def test_a_letter_of_500_emoji_fits_into_one_message_as_a_browser_writes_it(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, *_ = await club.three()
        message = {"t": "send_letter", "n": 900, "night": 1, "typed": 2**52, "words": "👍" * 500}
        await asha.socket.send_str(json.dumps(message, ensure_ascii=False))
        while (await asha.next()).get("n") != 900:
            pass
        assert asha.told[-1]["t"] == "ok" and club.rows("letters")[0].words == "👍" * 500


async def test_it_is_in_the_store_before_anybody_is_told_and_no_word_stands_in_the_log(tmp_path, made_night, caplog):
    caplog.set_level("DEBUG")
    async with writing(tmp_path, made_night) as club:
        asha, *_ = await club.three()
        club.road.breaks = True
        await club.writes(asha, WORDS)
        await asha.press("here")
        club.store.write("CREATE TRIGGER full BEFORE INSERT ON letters BEGIN SELECT RAISE(ABORT, 'full'); END")
        assert (await club.writes(asha, WORDS)) == {"t": "sorry", "n": asha.n}
        assert len(club.rows("letters")) == 1 and "RuntimeError" in caplog.text
        assert "Zibbledorf" not in caplog.text and ASHA not in caplog.text


async def test_a_page_is_told_the_newest_60(tmp_path, made_night):
    async with writing(tmp_path, made_night, letters_a_person=100) as club:
        asha, meera, _ = await club.three()
        for number in range(62):
            club.live.letters.kept.send(asha.id, club.club.id, 1, number, f"Letter {number}")
        assert words(await club.opens(meera)) == [f"Letter {number}" for number in range(2, 62)]


# Taking back


async def test_taken_back_it_is_gone_from_every_open_page_at_once_and_from_the_clubs_page(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three()
        await club.writes(asha, WORDS)
        for page in (asha, meera, nikhil):
            await club.opens(page)
        assert last_told(nikhil)["letters"][0]["own"], "it stands there in another language too"
        number = club.rows("letters")[0].number
        assert (await meera.press("take_back", letter=number))["t"] == "sorry" and club.row(number).words == WORDS
        assert (await asha.press("take_back", letter=number))["t"] == "ok"
        for page in (asha, meera, nikhil):
            assert (await told_until(page, lambda told: not told["letters"]))["letters"] == []
            await page.heard_since(0)
            assert nights(page) == []
        assert "Zibbledorf" not in "\n".join(club.store.db.iterdump())
        assert (await asha.press("take_back", letter=number))["t"] == "ok", "a late press, after a lost answer"


@pytest.mark.parametrize("letter", [None, "1", -1, 2**70, True, 5, [1]])
async def test_what_is_no_letter_of_hers_is_not_taken_back(tmp_path, made_night, letter):
    async with writing(tmp_path, made_night) as club:
        asha, *_ = await club.three()
        await club.writes(asha, WORDS)
        assert (await asha.press("take_back", letter=letter))["t"] == "sorry" and club.rows("letters")[0].words == WORDS


# On the club's page


async def test_who_has_written_stands_there_each_once_in_the_order_of_the_first_letter(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three()
        assert nights(asha) == []
        for page in (nikhil, meera, nikhil):
            await club.writes(page)
        await asha.heard_since(0)
        assert nights(asha) == [{"night": 1, "open": True, "new": True, "you": False, "wrote": [{"name": NIKHIL, "colour": 3}, {"name": MEERA, "colour": 1}]}]
        await nikhil.heard_since(0)
        assert nights(nikhil) == [{"night": 1, "open": True, "new": True, "you": True, "wrote": [{"name": MEERA, "colour": 1}]}]


async def test_only_she_has_written(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, *_ = await club.three()
        await club.writes(asha)
        await asha.heard_since(0)
        assert nights(asha) == [{"night": 1, "open": True, "new": False, "you": True, "wrote": []}]


async def test_something_is_new_until_she_has_them_open_or_comes_another_time(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, nikhil = await club.three()
        await club.writes(asha)
        for page in (meera, nikhil):
            await page.until(lambda state: state["page"]["nights"] and state["page"]["nights"][0]["new"])
            await page.heard_since(0)
            assert nights(page)[0]["new"], "whatever else is told meanwhile"
        await club.opens(meera)
        await meera.until(lambda state: not state["page"]["nights"][0]["new"])
        again = await club.server.browser(like=nikhil)
        await again.hello()
        assert not nights(again)[0]["new"]


# The light at `/`


async def test_the_light_comes_on_an_open_page_at_home_and_goes_out_on_the_clubs_page(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three(finished=False)
        club.finishes(asha)
        own = await club.own_book(meera)
        assert own.state["club_light"] is False
        since = len(own.told)
        await club.writes(asha, WORDS)
        await club.writes(asha, WORDS)
        assert await told_next(own, "club_light") == {"t": "club_light", "on": True}
        assert await own.heard_since(since) == [{"t": "club_light", "on": True}], "once, and nothing else of the club"
        new = await club.server.alone(like=own)
        await new.hello()
        assert new.state["club_light"] is True and "Zibbledorf" not in all_told(new) and ASHA not in all_told(new)

        there = await club.server.browser(like=meera)
        await there.hello()
        assert nights(there) == [{"night": 1, "open": False, "new": True, "you": False, "wrote": [{"name": ASHA, "colour": 0}]}]
        home = await club.own_book(meera)
        assert home.state["club_light"] is False, "also while they are closed for her"


async def test_her_own_letter_lights_nothing_and_one_taken_back_puts_it_out(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        await club.writes(meera)
        own = await club.own_book(meera)
        assert own.state["club_light"] is False
        await club.writes(asha)
        assert (await told_next(own, "club_light"))["on"]
        await asha.press("take_back", letter=club.rows("letters")[1].number)
        assert not (await told_next(own, "club_light"))["on"]


async def test_whoever_is_in_no_club_that_writes_has_no_light(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        nobody = await club.server.alone()
        await nobody.hello()
        alone = await club.server.reader()
        her = await club.started(kind="apart")
        assert [page.state["club_light"] for page in (nobody, alone, await club.own_book(her))] == [False] * 3
        assert (await alone.press("letters", night=1))["t"] == "sorry" and (await alone.press("send_letter", night=1, typed=1, words="a"))["t"] == "sorry"
        page = await visitor(club.server)
        await page.hello()
        assert (await page.press("letters", night=1))["t"] == "sorry"


# After a new start of the server


async def test_a_new_server_knows_them_all(tmp_path, made_night):
    async with writing(tmp_path, made_night) as club:
        asha, meera, _ = await club.three()
        await club.writes(asha, WORDS)
        link, secret = club.server.link, meera.secret
    async with writing(tmp_path, made_night, club=(link, "")) as club:
        page = await club.server.browser()
        await page.hello(secret=secret)
        assert words(await club.opens(page)) == [WORDS]
