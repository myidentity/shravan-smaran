"""The echo guard: what is left of the words that were heard while Svaram was speaking, once its own are taken out.

A loudspeaker hands Svaram's voice back to the microphone. Without this, Svaram is stopped by its own words and then
answers them. The guard compares words only, so it knows two weak spots: a person who says nothing but words that
Svaram is just saying is not heard, and four or more of Svaram's words in a row are taken out of a person's question.
"""

from dataclasses import dataclass
from difflib import SequenceMatcher
from functools import lru_cache

from book.ear import words_in

SAME_WORD = 0.8  # how alike two spellings of one word must be
MISHEARD = 0.5  # how alike a wrongly heard word at the edge must be to the word that was said there
A_RUN = 4  # so many of Svaram's words, in order, are an echo; fewer only when nothing else was heard
UNHEARD = 2  # so many of Svaram's words may be missing between two that came back


@dataclass(frozen=True)
class Run:
    """Words of what was heard, from `start` to `end`, that match what was said from `said_start` to `said_end`."""

    start: int
    end: int
    said_start: int
    said_end: int
    matched: int = 0
    wrong: int = 0  # words in between that were heard as something else
    between: tuple = ()  # places in between that match nothing: a person's words

    @property
    def weight(self):
        return self.matched - (self.wrong + len(self.between)) / 2


def what_is_hers(heard, said):
    """`heard` without the words of `said` that came back in order. An empty text means: it was only an echo."""
    tokens = [token for token in heard.split() if words_in(token)]
    left = _without_echo(
        [_plain(token) for token in tokens], [_plain(token) for token in said.split() if words_in(token)]
    )
    if len(left) == len(tokens):
        return heard.strip()
    return " ".join(tokens[place] for place in left)


def _plain(token):
    return "".join(words_in(token))


def _without_echo(heard, said):
    """The places of the heard words that are not an echo."""
    kept, to_look_at = [], [(0, len(heard))]
    while to_look_at:
        start, end = to_look_at.pop()
        run = _best_run(heard[start:end], said)
        if run is None or not _is_echo(run, end - start):
            kept += range(start, end)
            continue
        run = _with_misheard_edges(run, heard[start:end], said)
        kept += [start + place for place in run.between]
        to_look_at += [(start, start + run.start), (start + run.end, end)]
    return sorted(kept)


def _is_echo(run, length):
    nothing_else = run.start == 0 and run.end == length and not run.wrong and not run.between
    return run.matched >= A_RUN or nothing_else


def _with_misheard_edges(run, heard, said):
    """One single word left before or after the run belongs to it when it resembles the word that was said there."""
    start, end = run.start, run.end
    if start == 1 and run.said_start and _alike(heard[0], said[run.said_start - 1]) >= MISHEARD:
        start = 0
    if end == len(heard) - 1 and run.said_end < len(said) and _alike(heard[-1], said[run.said_end]) >= MISHEARD:
        end = len(heard)
    return Run(start, end, run.said_start, run.said_end, run.matched, run.wrong, run.between)


def _best_run(heard, said):
    ending, best = {}, None  # ending: the best run that ends just before these two places
    for h in range(len(heard)):
        for s in range(len(said)):
            for words, said_words in _same_here(heard, said, h, s):
                before = _before(ending, h, s)
                place = h + words, s + said_words
                matched = before.matched + 1
                run = Run(before.start, place[0], before.said_start, place[1], matched, before.wrong, before.between)
                if place not in ending or run.weight > ending[place].weight:
                    ending[place] = run
                if best is None or run.weight > best.weight:
                    best = run
    return best


def _same_here(heard, said, h, s):
    """How many words are the same from here on: one and one, two heard for one, or one heard for two."""
    if _alike(heard[h], said[s]) >= SAME_WORD:
        yield 1, 1
    if h + 1 < len(heard) and heard[h] + heard[h + 1] == said[s]:
        yield 2, 1
    if s + 1 < len(said) and heard[h] == said[s] + said[s + 1]:
        yield 1, 2


def _before(ending, h, s):
    """The best run that a match at these places can continue, or a new one."""
    choices = [Run(h, h, s, s)]
    choices += [ending[h, s - unheard] for unheard in range(UNHEARD + 1) if (h, s - unheard) in ending]
    if (h - 1, s - 1) in ending:
        run = ending[h - 1, s - 1]
        choices.append(Run(run.start, h, run.said_start, s, run.matched, run.wrong + 1, run.between))
    if (h - 1, s) in ending:
        run = ending[h - 1, s]
        choices.append(Run(run.start, h, run.said_start, s, run.matched, run.wrong, (*run.between, h - 1)))
    return max(choices, key=lambda run: run.weight)


@lru_cache(maxsize=20_000)
def _alike(one, other):
    if one == other:
        return 1.0
    return SequenceMatcher(None, one, other, autojunk=False).ratio()
