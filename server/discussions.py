"""A discussion as the store holds it: which one is open, who is in it, who was invited, and how it ends.

It is a state of the club's one room: whoever is in the room while it is open is in it. Whatever writes here is called inside
a change that somebody else has begun (`store.change`), so that a move and what it does to the discussion are one change.
What is said there stands in a table that no code of the server's names.
"""

from server.db import new_number


class Discussions:
    def __init__(self, store, clock, invitation):
        """`invitation`: for how many seconds it stands open."""
        self.store, self.clock, self.invitation = store, clock, invitation

    def open_of(self, club):
        return self.store.one("SELECT * FROM discussions WHERE club = ? AND ended_at IS NULL", club)

    def last_of(self, club):
        return self.store.one("SELECT * FROM discussions WHERE club = ? ORDER BY id DESC LIMIT 1", club)

    def invited_until(self, discussion, person):
        """Until when their invitation stands open; 0 if they have none."""
        row = self.store.one("SELECT until FROM invitations WHERE discussion = ? AND person = ?", discussion, person)
        return row.until if row else 0

    def came(self, discussion):
        """How many people have been in it, whether they still are or not."""
        return self.store.one("SELECT count(DISTINCT person) AS people FROM attendances WHERE discussion = ?", discussion).people

    # Inside a change

    def begin(self, asker):
        """Goes as far as this person has come, once and for all. Whoever has the book open is invited."""
        now = self.clock()
        discussion = self.store.write(
            "INSERT INTO discussions (number, club, asked_by, line, opened_at) VALUES (?, ?, ?, ?, ?)",
            new_number(), asker.club, asker.id, asker.furthest, now,
        ).lastrowid
        self.store.write(
            "INSERT INTO invitations (discussion, person, until)"
            " SELECT ?, id, ? FROM people WHERE club = ? AND place IN ('reading', 'paused')",
            discussion, now + self.invitation, asker.club,
        )

    def put_away(self, discussion, person):
        self.store.write("DELETE FROM invitations WHERE discussion = ? AND person = ?", discussion, person)

    def follow(self, club):
        """Somebody may have come into the club's room or left it: the open discussion has the people of the room, and ends
        when one is left who was not alone from the beginning."""
        found = self.open_of(club)
        if found is None:
            return
        room = set(self.store.in_room(club))
        in_it = {row.person for row in self.store.all("SELECT person FROM attendances WHERE discussion = ? AND left_at IS NULL", found.id)}
        for person in sorted(room - in_it):
            self.store.write("INSERT INTO attendances (discussion, person, came_at) VALUES (?, ?, ?)", found.id, person, self.clock())
            self.put_away(found.id, person)
        for person in in_it - room:
            self._left(found.id, person)
        if len(room) < 2 and self.came(found.id) > 1:
            self.end(found, "one_left")
        elif not room:
            self.end(found, "nobody_came")

    def end(self, found, why):
        """Cards are wanted from it if two people were in it and something was said."""
        now = self.clock()
        self.store.write("UPDATE discussions SET ended_at = ?, why = ? WHERE id = ?", now, why, found.id)
        self.store.write("UPDATE attendances SET left_at = ? WHERE discussion = ? AND left_at IS NULL", now, found.id)
        if found.spoken and self.came(found.id) > 1:
            self.store.write("INSERT INTO card_sets (discussion, line, wanted_at) VALUES (?, ?, ?)", found.id, found.line, now)

    def _left(self, discussion, person):
        self.store.write(
            "UPDATE attendances SET left_at = ? WHERE discussion = ? AND person = ? AND left_at IS NULL", self.clock(), discussion, person
        )
