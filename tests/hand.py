"""Whoever holds the phone when there are cards on it: finds everything by the words that stand there, turns a card over and presses."""

from tests.page_alone_browser import everything
from tests.phone import words_in

FORGOT, REMEMBERED = "forgot", "remembered"


class Hand:
    """`night`: the one whose cards these are, made up or real."""

    def __init__(self, page, code, night):
        self.page, self.code, self.lines, self.words = page, code, night.lines(code), words_in(code)["cards"]

    def sees(self, text):
        self.page.locator("#app").get_by_text(text).first.wait_for()

    def shows(self, text):
        return text in everything(self.page)

    def button(self, key):
        return self.page.locator("#app button", has_text=self.words[key]).first

    def press(self, key):
        self.button(key).wait_for()
        self.page.wait_for_timeout(850)  # a button that has just come takes no press at first
        self.button(key).click()

    # A card

    def turns(self, question, behind, away, how):
        """One card: the question alone, then what is behind it with the true number of days, and one of the two presses."""
        self.sees(question)
        assert not any(self.shows(text) for text in behind if text not in question), "the answer is not there before it is wanted"
        self.press("show_it")
        for text in behind:
            self.sees(text)
        self.sees(self.words["back_in"]["1"])
        self.sees(self.words["back_in"][str(away)])
        self.press(how)

    def turns_the_nights(self, card, away, how):
        """`card`: a `book.cards.Card`."""
        texts = [text[self.code] for text in (card.title, *card.points)]
        self.turns(card.question[self.code], [*texts, self.lines[card.line]], away, how)

    def is_done(self, days):
        """Nothing is left for today, and the next one comes in so many days."""
        self.sees(self.words["all_done"])
        self.sees(self.words["next_tomorrow"] if days == 1 else self.words["next_in"].format(n=days))

    def opens_the_cards(self, many):
        """From the first screen: the light is read out, and how many came back is said on the screen of the cards only."""
        self.page.get_by_role("button", name=self.words["label"]["cards_are_here"]).wait_for()
        assert not any(self.shows(sentence) for sentence in self.words["came_back"])
        self.press("tab_cards")
        self.sees(self.words["came_back"][many - 1])
