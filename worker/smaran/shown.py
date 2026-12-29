"""What whoever reads the cards is shown of them on the terminal: every text in every language, the book's line, and what came back of the
languages they may not read."""

from book.languages import LANGUAGES
from worker.smaran.given import ENGLISH
from worker.smaran.read_back import texts_of

OTHERWISE = "  <-- SOMETHING ELSE"


def shown(cards, came_back, night):
    """The lines of text for all cards that stand. `came_back`: {number: rows of `read_back.read_back`}."""
    lines = []
    for card in cards:
        rows = iter(came_back[card.number])  # they are in the order of the texts, one language after the other
        lines += [f"Card {card.number}, line {card.line}", *_of_the_book(card, night)]
        back = {(row["language"], id_of): row for row, id_of in zip(rows, _places(card))}
        for place, (part, text) in enumerate(texts_of(card)):
            lines.append(f"  {part}")
            for language, words in text.items():
                lines.append(f"    {language}    {words}")
                if language != ENGLISH:
                    lines.append(_came_back(back[language, place]))
        lines.append("")
    return lines


def _places(card):
    """The place of its text on the card, for each row that came back."""
    count = len(texts_of(card))
    return [place for language in card.question if language != ENGLISH for place in range(count)]


def _of_the_book(card, night):
    languages = dict.fromkeys([ENGLISH, *card.question, night.book.original])  # each once: a book's own language may be one that can be chosen
    return ["  the book", *(f"    {code}    {night.lines(code)[card.line]}" for code in languages)]


def _came_back(row):
    if row["back"] is None:
        return f"    back  nothing that can be used{OTHERWISE}"
    sure = "" if row["same"] is None else f"  (the same: {row['same']:.2f})"
    return f"    back  {row['back']}{sure}{OTHERWISE if row['found'] else ''}"


def what_went(kept):
    """What fell, or was left out of a card that stands, and why. `kept`: the cards of a `Record`."""
    return [
        f"Line {card['line']}, “{card['title']}”: {why}" + ("" if card["number"] is None else f" (card {card['number']} stands without it)")
        for card in kept
        for why in card["notes"]
    ]


def found_by_the_machine(cards, came_back):
    """One sentence on what came back otherwise. It is a machine's word."""
    numbers = [str(card.number) for card in cards if any(row["found"] for row in came_back[card.number])]
    others = " and ".join(LANGUAGES[code].name for code in cards[0].question if code != ENGLISH)
    if not numbers:
        return f"The machine found nothing in the {others}, which is read by no reader."
    which = f"card {numbers[0]}: drop it." if len(numbers) == 1 else f"cards {listed(numbers)}: drop them."
    return f"It says something else on {which} The {others} is read by no reader."


def listed(numbers):
    *before, last = map(str, numbers)
    return f"{', '.join(before)} and {last}" if before else last
