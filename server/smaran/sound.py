"""The voice of one side of a card, under its long random word."""

from pathlib import Path

from aiohttp import web

FOLDER = "card-sounds"  # beside the store's file, so that two stores never share one


def file_of(db, word):
    """Where the voice of this word lies. The worker writes it, the server gives it away."""
    store = db.execute("PRAGMA database_list").fetchone()["file"]
    return Path(store).parent / FOLDER / f"{word}.m4a"


async def card_sound(request):
    """Only what stands in the table as made. In byte ranges and under the one type that an iPhone plays."""
    from server.app import CARDS  # app.py takes this function from here, so it cannot be asked at the top

    path = request.app[CARDS].sound(request.match_info["word"])
    if path is None:
        raise web.HTTPNotFound
    return web.FileResponse(path, headers={"Content-Type": "audio/mp4"})
