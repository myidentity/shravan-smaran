"""A pretend phone at `/club`: its buttons are found by the words that stand on them, first among those of the open evening."""

import re

from tests.club_phone import FOREIGN, NEVER, ON_THE_SCREEN
from tests.phone import Phone

BLOCKS = ("evening", "together", "alone", "cards")
NOT_HERE = {"en": "bot member demo simulation host soon error".split(), "kn": "ಬಾಟ್ ಸದಸ್ಯ ಡೆಮೊ ದೋಷ".split(), "hi": "बॉट सदस्य डेमो मेज़बान जल्द त्रुटि".split()}
PLAYED = ".puppet, .of-wood, .of-one-played"  # wherever one of the three is drawn, a head alone too


class EveningPhone(Phone):
    def word(self, key, **values):
        for block in BLOCKS:
            found = self.words[block]
            for part in key.split("."):
                found = found.get(part) if isinstance(found, dict) else None
            if found is not None:
                return found.format(**values) if isinstance(found, str) else found
        raise KeyError(key)

    def button(self, key):
        return self.page.get_by_role("button", name=self.word(key), exact=True)

    def sees_word(self, key, timeout=5000, **values):
        self.sees(self.word(key, **values), timeout)

    def is_clean(self, *typed):
        """One language, none of the words that are not for people, and wherever one of the three is to be seen it stands there that the app plays them."""
        language, seen = self.ask_js(ON_THE_SCREEN)
        assert language == self.language, f"the page is in {language}"
        for piece in (*typed, "Allow"):
            seen = seen.replace(piece, "")
        found = [word for word in (*NEVER[language], *NOT_HERE[language]) if word in re.findall(r"[\w\u0900-\u0963\u0970-\u097f\u0c80-\u0cff]+", seen.casefold())]
        assert not found, f"{found} in {seen!r}"
        foreign = [letter for letters in FOREIGN[language] for letter in letters.findall(seen)]
        assert not foreign, f"{''.join(foreign)!r} in {seen!r}"
        if self.page.locator(PLAYED).count():
            assert self.word("played") in seen or self.word("not_real")[0] in seen, f"the three are seen, and nothing says that they are played: {seen!r}"
