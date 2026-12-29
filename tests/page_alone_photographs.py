"""Photographs of the screens of somebody who reads alone: two languages, by day and by night, on a high phone and on a low one."""

import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from tests import page_alone_browser as kit
from tests.page_alone_server import AloneServer
from tests.page_hindi import OF_PICTURES


def photograph(folder, wanted, screens, bring):
    """`wanted`: parts of names, or =name; without any, all. `bring(name, server, code, opens, **phone)` gives the page that shows a screen."""
    folder.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as play:
        browser = play.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
        for name in [name for name in screens if not wanted or any(part == f"={name}" or part in name for part in wanted)]:
            for code in OF_PICTURES:
                for look, high in (("light", 844), ("dark", 844), ("light", 664), ("dark", 664)):
                    _one(browser, folder, name, code, look, high, bring)
        browser.close()


def _one(browser, folder, name, code, look, high, bring):
    with tempfile.TemporaryDirectory() as made:
        server = AloneServer(Path(made))
        phones = kit.Phones(browser, server)
        try:
            page = bring(name, server, code, phones.open, size=(390, high), look=look)
            page.screenshot(path=folder / f"{name}--{code}--{look}--{high}.png")
            print(name, code, look, high, *phones.problems())
        except Exception as problem:
            print("FAILED", name, code, look, high, str(problem)[:300])
        finally:
            phones.close()
            server.stop()
