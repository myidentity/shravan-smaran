"""A discussion as the store holds it: which one is open, who is in it, who was invited, and how it ends.

It is a state of the club's one room: whoever is in the room while it is open is in it. Whatever writes here is called inside
a change that somebody else has begun (`store.change`), so that a move and what it does to the discussion are one change.
What is said there stands in a table that no code of the server's names.
"""

from server.db import new_number

LEFT = "UPDATE attendances SET left_at = ? WHERE left_at IS NULL AND discussion = ?"


class Discussions:
    def __init__(self, store, clock, invitation, last):
        """`invitation`: for how many seconds it stands open. `last`: the last line of the night that a club reads, Night One: no talk goes further, however far everybody in it
        has come at home."""
        self.store, self.clock, self.invitation, self.last = store, clock, invitation, last

    def open_of(self, club):
        return self.store.one("SELECT * FROM discussions WHERE club = ? AND ended_at IS NULL", club)

    def one(self, discussion):
        return self.store.one("SELECT * FROM discussions WHERE id = ?", discussion)

    def invited_until(self, discussion, person):
        """Until when their invitation stands open; 0 if they have none."""
        row = self.store.one("SELECT until FROM invitations WHERE discussion = ? AND person = ?", discussion, person)
        return row.until if row else 0

    def came(self, discussion):
        """How many people have been in it, whether they still are or not."""
        return self.store.one("SELECT count(DISTINCT person) AS people FROM attendances WHERE discussion = ?", discussion).people

    # Inside a change

    def begin(self, asker):
        """Goes as far as this person has come, until somebody else is there (`follow`). Whoever has the book open is invited."""
        now = self.clock()
        discussion = self.store.write(
            "INSERT INTO discussions (number, club, asked_by, line, opened_at) VALUES (?, ?, ?, ?, ?)",
            new_number(), asker.club, asker.id, min(asker.furthest, self.last), now,
        ).lastrowid
        self.store.write(
            "INSERT INTO invitations (discussion, person, until)"
            " SELECT ?, id, ? FROM people WHERE club = ? AND own_road = 0 AND place IN ('reading', 'paused')",
            discussion, now + self.invitation, asker.club,
        )

    def put_away(self, discussion, person):
        self.store.write("DELETE FROM invitations WHERE discussion = ? AND person = ?", discussion, person)

    def follow(self, club):
        """Somebody may have come into the club's room or left it: the open discussion has the people of the room, goes as far as the one of them who is least
        far, so that nobody there is told what they have not reached, and ends when one is left who was not alone from the beginning."""
        found = self.open_of(club)
        if found is None:
            return
        room = set(self.store.in_room(club))
        there = self.store.all("SELECT person FROM attendances WHERE discussion = ? AND left_at IS NULL", found.id)
        in_it = {row.person for row in there}
        for person in sorted(room - in_it):
            self.store.write("INSERT INTO attendances (discussion, person, came_at) VALUES (?, ?, ?)", found.id, person, self.clock())
            self.put_away(found.id, person)
        for person in in_it - room:
            self.store.write(LEFT + " AND person = ?", self.clock(), found.id, person)
        if room:
            self.store.write(
                "UPDATE discussions SET line = (SELECT min(min(furthest), ?) FROM people JOIN attendances ON attendances.person = people.id"
                " WHERE discussion = discussions.id AND left_at IS NULL) WHERE id = ?", self.last, found.id,
            )  # fmt: skip
        if len(room) < 2 and self.came(found.id) > 1:
            self.end(found, "one_left")
        elif not room:
            self.end(found, "nobody_came")

    def end(self, found, why):
        now = self.clock()
        self.store.write("UPDATE discussions SET ended_at = ?, why = ? WHERE id = ?", now, why, found.id)
        self.store.write(LEFT, now, found.id)
