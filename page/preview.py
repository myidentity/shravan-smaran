"""Makes page/preview.png, the one picture that a messenger shows for an address of this app, from page/preview.svg beside it: python page/preview.py

It needs the browser of the tests (CLAUDE.md, "Run and test"). To be run again only when the drawing changes."""

from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
SIZE = {"width": 1200, "height": 630}  # as server/preview.py says it


def main():
    with sync_playwright() as play:
        browser = play.chromium.launch()
        page = browser.new_page(viewport=SIZE)
        page.set_content(f"<style>body {{ margin: 0 }} svg {{ display: block }}</style>{(HERE / 'preview.svg').read_text(encoding='utf-8')}")
        page.screenshot(path=HERE / "preview.png")
        browser.close()


if __name__ == "__main__":
    main()
