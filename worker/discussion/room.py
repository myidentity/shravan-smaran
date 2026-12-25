"""LiveKit's side of a discussion: the club's room, with a microphone for each person who has opened one."""

import re

from livekit import rtc

from server.settings import TOPIC, identity
from worker.room import Call

A_PERSON = re.compile(r"p-(\d{1,15})")


class ClubRoom(Call):
    """Hears only the tracks that carry this discussion's number: whoever talks in the open room is not heard by Svaram."""

    def __init__(self, room, lead, number, sound_of, sound_from_before):
        super().__init__(room, sound_of, sound_from_before)
        self._lead, self._track_name = lead, f"talk-{number}"
        room.on("participant_connected", self._came)
        room.on("participant_active", self._can_be_told)
        room.on("participant_disconnected", self._went)
        room.on("track_published", self._published)
        room.on("track_subscribed", self._subscribed)
        room.on("track_unsubscribed", lambda track, publication, participant: self._track_went(publication))
        room.on("track_unpublished", lambda publication, participant: self._track_went(publication))
        room.on("data_received", self._received)

    def look_around(self):
        """Once, after connecting: who is here already, perhaps with an open microphone."""
        for participant in list(self._room.remote_participants.values()):
            self._came(participant)

    def _came(self, participant):
        self._can_be_told(participant)
        for publication in list(participant.track_publications.values()):
            self._published(publication, participant)

    def _can_be_told(self, participant):
        """Called twice for whoever comes: as they come, and once they are quite there, for a message in between may be lost."""
        person = _person(participant)
        if person is not None:
            self._lead.came(person)

    def _went(self, participant):
        person = _person(participant)
        if person is not None:
            self._lead.went(person)

    def _published(self, publication, participant):
        sound = publication.kind == rtc.TrackKind.KIND_AUDIO
        if sound and publication.name == self._track_name and _person(participant) is not None:
            publication.set_subscribed(True)

    def _subscribed(self, track, publication, participant):
        person = _person(participant)
        ours = publication.name == self._track_name and person is not None
        member = self._lead.microphone_came(person) if ours else None
        if member:
            self._begin_to_hear(track, publication, member)

    def _track_went(self, publication):
        member = self._end_to_hear(publication)
        if member:
            self._lead.microphone_went(member)

    def _received(self, packet):
        """The person is read from the connection, never from the message."""
        person = _person(packet.participant) if packet.participant and packet.topic == TOPIC else None
        if person is not None:
            self._lead.page_says(person, packet.data)

    def tell(self, message, people=None):
        """Send this to the pages of these people, or to everybody's."""
        if people is None or people:
            self._tell(message, [identity(person) for person in people or ()])


def _person(participant):
    found = A_PERSON.fullmatch(participant.identity)
    return int(found[1]) if found else None
