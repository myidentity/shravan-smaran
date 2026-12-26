"""How high a voice is, and whether two voices can be told apart by it.

The pitch of a voice is the middle one of the heights of all its voiced moments. Two voices are taken as two only where these are three semitones apart:
a quarter of an octave, which is heard without listening for it.
"""

import math
from array import array
from itertools import accumulate, combinations
from operator import mul
from statistics import median

from book.sound import RATE

APART = 3.0  # semitones between any two voices that speak to each other

FEWER = 3  # of three samples one is made: a voice's pitch needs no more, and it is reckoned in a ninth of the time
SLOW = RATE // FEWER
LOWEST, HIGHEST = 60, 500  # hertz: from a deep man to a small child
MOMENT, STEP = round(0.040 * SLOW), round(0.020 * SLOW)  # one look at the sound, and how far on the next one is
LOUD = 300  # a moment quieter than this on the average is a pause
VOICED = 0.6  # how alike a moment must be to itself one swing later; a hiss is not
AS_GOOD = 0.9  # the first swing that is nearly as good as the best is taken: two swings look like one that is an octave lower


def _slower(samples):
    return array("i", (sum(samples[i : i + FEWER]) // FEWER for i in range(0, len(samples) - FEWER + 1, FEWER)))


def _height(sound):
    """The hertz of the moment with which this bit of sound begins, or None where nothing is voiced. It is longer than the moment by the slowest swing."""
    moment = sound[:MOMENT]
    sums = [0, *accumulate(map(mul, sound, sound))]
    energy = sums[MOMENT]
    if energy < LOUD * LOUD * MOMENT:
        return None
    shortest, longest = SLOW // HIGHEST, SLOW // LOWEST
    alike = {}
    for lag in range(shortest - 1, longest + 2):
        alike[lag] = sum(map(mul, moment, sound[lag : lag + MOMENT])) / math.sqrt(energy * (sums[lag + MOMENT] - sums[lag]) or 1)
    peaks = [lag for lag in range(shortest, longest + 1) if alike[lag - 1] <= alike[lag] > alike[lag + 1]]
    best = max((alike[lag] for lag in peaks), default=0)
    if best < VOICED:
        return None
    lag = next(lag for lag in peaks if alike[lag] >= AS_GOOD * best)
    before, here, behind = alike[lag - 1], alike[lag], alike[lag + 1]
    return SLOW / (lag + (before - behind) / (2 * (before - 2 * here + behind)))  # the top of the curve lies between two samples


def heights_in(samples):
    """The hertz of every voiced moment."""
    slow = _slower(samples)
    reach = MOMENT + SLOW // LOWEST + 2
    moments = (_height(slow[at : at + reach]) for at in range(0, len(slow) - reach, STEP))
    return [height for height in moments if height]


def pitch_of(samples):
    """The pitch of a voice in hertz, from what it says."""
    heights = heights_in(samples)
    if not heights:
        raise ValueError("nothing in it is voiced")
    return median(heights)


def apart(one, other):
    """How many semitones the pitch `one` lies above the pitch `other`."""
    return 12 * math.log2(one / other)


def too_near(pitches):
    """Of {who: the pitch}: every pair that cannot be told apart, as (one, other, the semitones between them)."""
    pairs = ((one, other, abs(apart(pitches[one], pitches[other]))) for one, other in combinations(pitches, 2))
    return [pair for pair in pairs if pair[2] < APART]
