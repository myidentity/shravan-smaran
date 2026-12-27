"""Who may come into a club, in one word (`clubs.door`), and which clubs anybody may find. `MESSAGES.md`, "The shelf of clubs".

A club is open from its start, or never: in one that began by invitation people wrote to each other among people they know, so nothing here ever makes such a one open.
"""

from server.moves import Refused

INVITED, OPEN, OFF, SHUT, OURS = DOORS = ("invited", "open", "off", "shut", "ours")
# `invited`: whoever has the address, under a name that waits or their own; nobody finds it. `open`: it stands on the shelf. `off`: whoever has the address still comes in, and nobody
# finds it. `shut`: nobody new comes in. `ours`: on the shelf, one of the app's own, which has nobody who started it.
ON_THE_SHELF = (OPEN, OURS)
LEADS_TO = {OPEN: (OFF, SHUT), OFF: (OPEN, SHUT), SHUT: (OFF,)}  # what whoever started it can make of it; of the two others nobody can make anything


def may_be_found(club):
    """Whether anybody may come into it whom nobody there knows: its door names nobody, and its letters are looked at before others read them. Also while it is off the shelf: they came from there."""
    return club.door != INVITED


def can_become(club, person):
    """The words that this person can set now, in the order in which they are offered. Only who made the club puts it on the shelf: whoever takes their place has not chosen that."""
    if not person.inviter:
        return []
    return [door for door in LEADS_TO.get(club.door, ()) if door != OPEN or club.made_by == person.id]


def must_become(club, person, wanted):
    """Whether something changes. The word that it has already is the press before, whose answer was lost."""
    if person.inviter and club.door in LEADS_TO and wanted == club.door:
        return False
    if wanted not in can_become(club, person):
        raise Refused("not a door that they can make of it")
    return True
