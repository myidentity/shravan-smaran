"""The keeper's page on a laptop: the real page and the real server, with a made-up Sarvam and a folder of its own for the scans, and what the tests press on it."""

import asyncio
import threading

from aiohttp import web

from server.app import create_app
from tests.keeper_server import THE_WORD, a_keeper
from tests.made_scan import RIGHTS
from tests.made_written import MadeWritten
from tests.page_browser import FONTS, _font
from tests.server_web import StandInCalls

LAPTOP, PHONE = (1280, 800), (390, 844)
OF_THE_FORM = tuple(RIGHTS)


class KeeperServer:
    """It runs in a thread of its own, beside the browser that a test drives. `restart` stops it and starts another one on the same files, as after a kill."""

    def __init__(self, folder, night, sarvam=None, **about):
        self.folder, self.night, self.about = folder, night, about
        self.sarvam, self.port = sarvam, 0
        self._start()

    def _start(self):
        self.loop, self._over, ready = asyncio.new_event_loop(), threading.Event(), threading.Event()
        self.thread = threading.Thread(target=self._run, args=(ready,), daemon=True)
        self.thread.start()
        assert ready.wait(20)
        self.address = f"http://127.0.0.1:{self.port}"

    def _run(self, ready):
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self._serve(ready))
        self.loop.close()

    async def _serve(self, ready):
        self._stops = asyncio.Event()
        self.keeper = a_keeper(self.folder, self.night, self.sarvam, **self.about)
        self.sarvam = self.keeper.sarvam
        app = create_app(night=self.night, db_path=self.folder / "club.db", calls=StandInCalls(), written=MadeWritten(), keeper=self.keeper)
        runner = web.AppRunner(app, access_log=None, shutdown_timeout=0.2)
        await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", self.port)
        await site.start()
        self.port = site._server.sockets[0].getsockname()[1]
        ready.set()
        await self._stops.wait()
        await runner.cleanup()

    def stop(self):
        self.loop.call_soon_threadsafe(self._stops.set)
        self.thread.join(20)

    def restart(self):
        self.stop()
        self._start()


def on_a_laptop(browser, server, size=LAPTOP, look="light", scale=1):
    """A page of somebody who has opened the word."""
    context = browser.new_context(viewport={"width": size[0], "height": size[1]}, color_scheme=look, locale="en-IN", device_scale_factor=scale)
    context.route(FONTS, _font)
    page = context.new_page()
    page.problems = []
    page.on("pageerror", lambda problem: page.problems.append(str(problem)))
    page.set_default_timeout(6000)
    page.goto(f"{server.address}/keeper/{THE_WORD}")
    page.wait_for_selector("form")
    return page


def says_its_rights(page, **other):
    for name, value in (RIGHTS | other).items():
        if name == "language":
            page.locator("select").select_option(value)
        else:
            page.locator(f'[name="{name}"]').fill(value)
    page.locator("button[type=submit]").click()


def lays_down(page, pdf, name="a name that nobody is told.pdf"):
    page.wait_for_selector(".lay-here")
    page.locator("input[type=file]").set_input_files({"name": name, "mimeType": "application/pdf", "buffer": pdf})


def press(page, name):
    page.locator(f'[data-press="{name}"]').first.click()
