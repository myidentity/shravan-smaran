"""What the walks share in which a club is started on the page: a phone that finds the words of those screens too, and a guest at the door under a name she was given."""

import re

from tests.club_phone import ClubPhone
from tests.made_call import LIBRARY
from tests.walk import FONTS

BLOCKS = ("starting", "together", "club_page", "alone", "evening")


class Phone(ClubPhone):
    def __init__(self, browser, language, typed):
        super().__init__(browser, language)
        self.typed = typed
        self.context.route("**/page/js/livekit.js", lambda route: route.fulfill(content_type="text/javascript", body=LIBRARY.read_text()))
        self.context.route(FONTS, lambda route: route.abort())
        self.context.add_init_script("Object.defineProperty(navigator, 'clipboard', { value: { writeText: async (text) => void (window.copied = text) } })")
        self.loaded = []
        self.page.on("domcontentloaded", lambda page: self.loaded.append(re.sub(r"^https?://[^/]+", "", page.url)))  # not the entries that wait for the back key

    def word(self, key, **values):
        for block in BLOCKS:
            found = self.words[block]
            for part in key.split("."):
                found = found.get(part) if isinstance(found, dict) else None
            if found is not None:
                return found.format(**values) if isinstance(found, str) else found
        raise KeyError(key)

    def press(self, name, value=None):
        """By what it does, where the word on it is somebody's name or stands on several."""
        button = self.page.locator(f'button[data-press="{name}"]' + ("" if value is None else f'[data-value="{value}"]')).first
        button.wait_for()
        self.page.wait_for_timeout(850)
        button.click()

    def tap_place(self, tab):
        """One of the three places at the foot."""
        self.page.wait_for_timeout(850)
        self.page.get_by_role("button", name=self.words["cards"][tab], exact=True).click()

    def clean(self):
        self.is_clean(*self.typed, *re.findall(r"https?://\S+|/c/\S+", self.shown[1]))

    def heading(self):
        return " ".join(self.page.locator("h1").first.inner_text().split())

    def copied(self):
        """(the sentence, the address) of the invitation that was copied."""
        said, address = self.ask_js("() => window.copied").split("\n")
        assert re.fullmatch(r"http://[^/]+/c/[\w-]{43}", address) and self.ask_js("() => JSON.parse(localStorage.getItem('club:/')).secret") not in address
        return said, address

    def at_the_clubs_page(self, why="on the club's page"):
        self.page.locator("main.our-club").wait_for()
        self.wait_until(lambda: self.place() == "door" and self.state()["page"], why=why)
        return self.state()

    def others(self):
        """{name: how far they are}, as the club's page tells it."""
        return {one["name"]: one["far"] for one in self.state()["page"]["people"]}


def takes_a_name(guest, invitation, name, host):
    """The invitation is opened, a name is pressed, and she is somebody of the club."""
    guest.open(invitation)
    guest.page.locator(".whom").wait_for()
    assert guest.heading() == guest.word("would_like", name=host)
    guest.clean()
    guest.page.locator('button[data-press="i_am"]', has_text=name).click()
    guest.says_this_is_me()
    guest.wait_until(lambda: guest.state()["you"], why="somebody of the club")
    assert guest.state()["you"]["name"] == name
