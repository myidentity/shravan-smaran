"""A pretend phone: a browser window of a phone's size, driven by the words on its buttons, with a made-up microphone."""

import base64
import json
import time
from pathlib import Path

SCRIPT = Path(__file__).with_name("phone.js")
WORDS = Path(__file__).parent.parent / "page" / "words"
TALL, LOW = (390, 844), (390, 664)


def words_in(language):
    return json.loads((WORDS / f"{language}.json").read_text(encoding="utf-8"))


def of_night(sentence, words, number=1):
    """A sentence of the page's own that names a night, as it stands on the screen for this one. `words`: the whole file of a language."""
    return sentence.format(night=words["alone"]["nights"][number - 1])


class Phone:
    def __init__(self, browser, language, size=TALL, look="light", voices=None, scale=1):
        """`voices` is {name: path of a sound file}: what this phone's owner can say."""
        self.language, self.words = language, words_in(language)
        locale = {"en": "en-IN", "kn": "kn-IN", "hi": "hi-IN"}[language]
        width, height = size
        self.context = browser.new_context(
            viewport={"width": width, "height": height}, color_scheme=look, locale=locale, has_touch=True, device_scale_factor=scale
        )
        self.context.add_init_script(path=str(SCRIPT))
        self.voices = {name: base64.b64encode(Path(path).read_bytes()).decode() for name, path in (voices or {}).items()}
        self.told, self.sent, self.errors = [], [], []  # what the server told this page, what the page sent, what went wrong
        self.calls = []  # [when it began, when it ended or None] of each call it was in, by this computer's clock in seconds
        self.new_page()

    def new_page(self):
        """Also after the first one was closed: it is the same browser, and knows what it kept."""
        self.page = self.context.new_page()
        self.page.on("websocket", self._listen)
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))

    def _listen(self, socket):
        if "/rtc" in socket.url:
            call = [time.time(), None]
            self.calls.append(call)
            socket.on("close", lambda _: call.__setitem__(1, time.time()))
        if socket.url.endswith("/ws"):
            socket.on("framereceived", lambda text: self.told.append(text))
            socket.on("framesent", lambda text: self.sent.append(text))

    def open(self, address):
        self.page.goto(address)
        self.page.evaluate("voices => Object.assign(window.__phone.voices, voices)", self.voices)

    def button(self, key):
        """The button with this word on it (or read out for it)."""
        words = self.words
        for part in key.split("."):
            words = words[part]
        return self.page.get_by_role("button", name=words, exact=True)

    def tap(self, key, timeout=5000):
        """Press it as a person does: after it has stood there long enough to be pressed."""
        button = self.button(key)
        button.wait_for(timeout=timeout)
        self.page.wait_for_timeout(850)  # a button that has just come takes no press at first
        button.click(timeout=timeout)

    def sees(self, text, timeout=5000):
        self.page.get_by_text(text).first.wait_for(timeout=timeout)

    def ask_js(self, script, given=None):
        return self.page.evaluate(script, given)

    def say(self, name):
        return self.ask_js("name => window.__phone.say(name)", name)

    def book(self):
        return self.ask_js("() => window.__phone.book()")

    def open_microphones(self):
        return self.ask_js("() => window.__phone.open()")

    def state(self):
        """The last `state` the server told this page, or the last `reader` for somebody who reads alone."""
        return next((m for m in map(json.loads, reversed(self.told)) if m.get("t") in ("state", "reader")), None)

    def place(self):
        state = self.state()
        return state and state["you"] and state["you"]["place"]

    def wait_until(self, what, seconds=10, why=""):
        """Wait for something this phone's owner could notice; `what` is a function of nothing."""
        for _ in range(int(seconds * 20)):
            if what():
                return
            self.page.wait_for_timeout(50)
        raise AssertionError(f"waited {seconds} s in vain: {why or what}")

    def close(self):
        self.context.close()
