"""What is counted for a day, as the store holds it: what came from each address, by a mark that is made of it, and the minutes of the calls. A part of `Store`
(`store.py`), which inherits it. How the marks are made: `addresses.py`; what may be used up: `allowance.py`.
"""


class Counted:
    # Addresses, by the mark that is made of each for one day

    def day_key(self, day):
        """The random key of this day, or None if it has none yet."""
        row = self.one("SELECT key FROM day_key WHERE day = ?", day)
        return row and row.key

    def begin_day(self, day, key):
        """A new key; those of every other day are thrown away, with all that was counted and marked by them."""
        self.db.execute("DELETE FROM day_key")
        self.db.execute("DELETE FROM addresses")
        self.db.execute("UPDATE seen SET mark = NULL WHERE mark IS NOT NULL")
        self.db.execute("INSERT INTO day_key (day, key) VALUES (?, ?)", (day, key))

    def set_mark(self, person, mark):
        """After `set_seen`: the mark of the address their newest page came from."""
        self.db.execute("UPDATE seen SET mark = ? WHERE person = ?", (mark, person))

    def mark_of(self, person):
        row = self.one("SELECT mark FROM seen WHERE person = ?", person)
        return row and row.mark

    def add_new_person(self, day, mark):
        self._add_to_address(day, mark, "people", 1)

    def add_address_club(self, day, mark):
        self._add_to_address(day, mark, "clubs", 1)

    def add_address_minutes(self, day, mark, minutes):
        self._add_to_address(day, mark, "minutes", minutes)

    def add_address_evening(self, day, mark):
        self._add_to_address(day, mark, "evenings", 1)

    def _add_to_address(self, day, mark, column, more):
        self.db.execute(
            f"INSERT INTO addresses (day, mark, {column}) VALUES (?, ?, ?)"
            f" ON CONFLICT (day, mark) DO UPDATE SET {column} = {column} + excluded.{column}",
            (day, mark, more),
        )

    def from_address(self, day, mark):
        """(minutes, new people) that came from there this day."""
        row = self.one("SELECT minutes, people FROM addresses WHERE day = ? AND mark = ?", day, mark)
        return (row.minutes, row.people) if row else (0.0, 0)

    def clubs_from(self, day, mark):
        """How many clubs were started from there this day."""
        row = self.one("SELECT clubs FROM addresses WHERE day = ? AND mark = ?", day, mark)
        return row.clubs if row else 0

    def evenings_from(self, day, mark):
        """How many open evenings were begun from there this day."""
        row = self.one("SELECT evenings FROM addresses WHERE day = ? AND mark = ?", day, mark)
        return row.evenings if row else 0

    # The minutes of the calls

    def add_minutes(self, day, club, minutes):
        self.db.execute(
            "INSERT INTO minutes (day, club, used) VALUES (?, ?, ?)"
            " ON CONFLICT (day, club) DO UPDATE SET used = used + excluded.used",
            (day, club, minutes),
        )

    def minutes(self, day, club=None):
        """Of one club, or of all of them together."""
        sql = "SELECT total(used) FROM minutes WHERE day = ?" + ("" if club is None else " AND club = ?")
        return self.db.execute(sql, (day,) if club is None else (day, club)).fetchone()[0]

    def minutes_of_members(self, day, club):
        """What those of this club have used up this day over their own books."""
        sql = "SELECT total(used) FROM minutes WHERE day = ? AND club IN (SELECT home FROM people WHERE club = ?)"
        return self.db.execute(sql, (day, club)).fetchone()[0]

    def minutes_of_evenings(self, day):
        sql = "SELECT total(used) FROM minutes JOIN clubs ON clubs.id = minutes.club WHERE day = ? AND kind = 'evening'"
        return self.db.execute(sql, (day,)).fetchone()[0]
