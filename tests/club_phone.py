"""A pretend phone on a club's page: its buttons are found by the words that stand on them, first among those of a club, then among those that
the page for one person says in the same way."""

import re

from tests.phone import Phone

KANNADA = re.compile(r"[\u0c80-\u0cff]")
LATIN = re.compile(r"[A-Za-z]")
DEVANAGARI = re.compile(r"[\u0900-\u0963\u0970-\u097f]")
FOREIGN = {"en": (KANNADA, DEVANAGARI), "kn": (LATIN, DEVANAGARI), "hi": (LATIN, KANNADA)}  # letters that stand on no screen in this language but in a name, or in what somebody has said
NEVER = {  # what no screen of a club may say, or have read out
    "en": "line lines room link pass price rupees consent stranger strangers".split(),
    "kn": "ಸಾಲು ಕೋಣೆ ಲಿಂಕ್ ಪಾಸ್ ಬೆಲೆ ರೂಪಾಯಿ ಅಪರಿಚಿತ".split(),
    "hi": "पंक्ति पंक्तियाँ कमरा कमरे लिंक कीमत क़ीमत रुपये रुपया सहमति अजनबी".split(),
}
ON_THE_SCREEN = """() => {
  const seen = [document.title, document.body.innerText];
  for (const node of document.querySelectorAll("body *"))
    for (const name of ["aria-label", "placeholder", "alt", "title"]) seen.push(node.getAttribute(name));
  return [document.documentElement.lang, seen.filter(Boolean).join("\\n")];
}"""


class ClubPhone(Phone):
    def word(self, key, **values):
        """The word itself; a list of them as it is."""
        for block in ("together", "club_page", "alone"):
            found = self.words[block]
            for part in key.split("."):
                found = found.get(part) if isinstance(found, dict) else None
            if found is not None:
                return found.format(**values) if isinstance(found, str) else found
        raise KeyError(key)

    def button(self, key):
        return self.page.get_by_role("button", name=self.word(key), exact=True)

    def says_this_is_me(self):
        button = self.page.get_by_role("button", name=self.words["starting"]["this_is_me"], exact=True)
        button.wait_for()
        self.page.wait_for_timeout(850)
        button.click()

    def comes_to_the_door(self, name=None):
        """Opens nothing: this phone is at the door of a club that has no names, and becomes somebody there."""
        if name:
            self.page.get_by_label(self.words["starting"]["your_first_name"]).fill(name)
        self.says_this_is_me()
        self.wait_until(lambda: self.place() == "door" and self.state()["you"], why="somebody of the club")

    def is_in_the_book(self):
        """A press on the club's page has opened it at once. Where this browser holds the sound back one tap lets it be heard."""
        self.page.wait_for_url("**/")
        self.page.locator("main.sheet").wait_for()
        self.wait_until(lambda: self.state() and self.state()["t"] == "reader" and self.place() in ("reading", "text"), why="without another press")
        if self.button("tap_to_listen").count():
            self.tap("tap_to_listen")

    def sees_word(self, key, timeout=5000, **values):
        self.sees(self.word(key, **values), timeout)

    @property
    def shown(self):
        """(the page's language, everything that stands on the screen or is read out from it)"""
        return self.ask_js(ON_THE_SCREEN)

    def is_clean(self, *typed):
        """One language, and none of the words that are not for people. `typed`: names and what somebody has said themselves."""
        language, seen = self.shown
        assert language == self.language, f"the page is in {language}"
        for piece in (*typed, "Allow", "English", "ಕನ್ನಡ", "हिन्दी"):
            seen = seen.replace(piece, "")
        found = [word for word in NEVER[language] if word in re.findall(r"[\w\u0900-\u0963\u0970-\u097f\u0c80-\u0cff]+", seen.casefold())]
        assert not found, f"{found} in {seen!r}"
        foreign = [letter for letters in FOREIGN[language] for letter in letters.findall(seen)]
        assert not foreign, f"{''.join(foreign)!r} in {seen!r}"
