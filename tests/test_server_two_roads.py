"""One person with one page on two roads, through the server: the older page is let go, and the others of the club see her go."""

from tests.server_web import running


async def together(server):
    """Somebody of the club in its room with somebody else, and a page with which she opens her own book."""
    her, other = await server.guest(name="Meera"), await server.guest(name="Ravi")
    await other.until(lambda state: [one["name"] for one in state["people"]] == ["Meera"])
    own = await server.alone()
    own.secret = her.secret
    return her, other, own


async def test_her_own_book_takes_her_out_of_the_room_and_the_older_page_is_let_go(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        her, other, own = await together(server)
        await own.hello(secret=her.secret)
        assert own.state["you"]["place"] == "door"
        await other.until(lambda state: state["people"] == [])
        assert (await her.press("come_in"))["t"] == "sorry" and "replaced" in [message["t"] for message in her.told]
        await server.called("put out", her.state["you"]["id"])


async def test_while_she_reads_there_the_others_do_not_see_her_nor_does_her_page_show_them(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        her, other, own = await together(server)
        await own.hello(secret=her.secret)
        assert (await own.press("go_on", way="ear"))["t"] == "ok"
        await other.send(t="stir")
        await other.press("here")
        assert other.state["people"] == [] and other.state["may_discuss"] is False
        assert all("Ravi" not in str(message) and "The well readers" not in str(message) for message in own.told)


async def test_back_at_the_clubs_address_she_stands_at_its_door_and_her_own_page_is_let_go(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        her, other, own = await together(server)
        await own.hello(secret=her.secret)
        await own.press("go_on", way="eye")
        back = await server.browser()
        await back.hello(secret=her.secret)
        assert (back.state["you"]["place"], back.state["you"]["name"]) == ("door", "Meera")
        assert (await own.press("go_on", way="ear"))["t"] == "sorry" and "replaced" in [message["t"] for message in own.told]
        await back.press("come_in")
        await other.until(lambda state: [one["name"] for one in state["people"]] == ["Meera"])


async def test_a_page_of_the_other_road_that_only_lost_its_line_does_not_take_her_back(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        her, _, own = await together(server)
        await own.hello(secret=her.secret)
        again = await server.browser()
        again.word = her.word
        answer = await again.press("hello", link=server.link, page=her.word, fresh=False, secret=her.secret)
        assert answer["t"] == "sorry" and "replaced" in [message["t"] for message in again.told]
        assert (await own.press("go_on", way="eye"))["t"] == "ok"
