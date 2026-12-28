"""Another's voice that comes out of a loudspeaker and back through somebody's microphone: whose words a stretch of speech was. Only the lines for the others' pages ask for
this (`across.py`); what Svaram is given is not looked at.

Told apart are the two only where their ears write different letters: an ear of another language writes what it hears sound by sound, "Nanna ajjiyu heege mara
suttuttiddaru." for "ನನ್ನ ಅಜ್ಜಿಯೂ ಹೀಗೇ ಮರ ಸುತ್ತುತ್ತಿದ್ದರು.", and nobody says that themselves in their own language. In the same letters it may as well be somebody who
said the same, so it stays theirs.
"""

from dataclasses import dataclass

from worker.discussion.echo import SOUNDS_ALIKE, is_in_other_letters

LONG, LONG_ALIKE = 10, 0.85  # of so many sounds that much is enough: "school" and "laugh" are not written as they sound, and an echo in a real call was alike by 0.897. Of 37,757 pairs that are no
# echo 2 are so long and so much alike; a short one is like another by chance, so for it the bar stays. And it must have been said while the other spoke, who began.


@dataclass(frozen=True)
class Piece:
    """One stretch of somebody's speech, as their ear wrote it."""

    words: str
    began: float
    written: float  # when the ear had written it, which is after its last word


def their_own(pieces, of_theirs, of_others):
    """Of these pieces of somebody those that they have said themselves. `of_theirs`: all that they said lately, these among it; `of_others`: for each other person the same."""
    return [piece for piece in pieces if not any(_is_of(other, piece, of_theirs) for other in of_others)]


def _is_of(other, piece, of_theirs):
    """Whether this piece came from the other: it was said while they spoke, in the same sounds, and it was they who began. One ear may part it otherwise than the
    other, so all that lies side by side counts as one."""
    beside = [one for one in other if _together(one, piece)]
    if not beside:
        return False
    here = [one for one in of_theirs if any(_together(one, said) for said in beside)]
    they_began = min(one.began for one in beside) < min(one.began for one in here)
    return they_began and is_in_other_letters(piece.words, " ".join(one.words for one in beside), _alike)


def _alike(sounds):
    return LONG_ALIKE if sounds >= LONG else SOUNDS_ALIKE


def _together(one, other):
    return one.began < other.written and other.began < one.written
