// The call. A person is in one room at a time: the club's, or their own with Svaram. Rooms are entered and left one
// after another; a pass is asked for just before it is used.

import { library } from "./livekit.js";
import { Speech } from "./speech.js";
import { Voices } from "./voices.js";

const TOPIC = "svaram";
const FRONT = 2; // of a crowd so many of the others are seen
const WAITS = [500, 1000, 2000, 5000];

export class Call {
  /** `pass(room)` gives {url, token} or null; `told(message)` takes Svaram's, in either room; `lost()`: the room is gone unasked;
   * `unheard()`: the microphone has been open for long and the call has not come. */
  constructor({ pass, changed, told, lost, unheard }) {
    Object.assign(this, { pass, changed, told, lost, unheard });
    this.voices = new Voices();
    this.speech = new Speech(this);
    this.wanted = null;
    this.inside = null; // "club" or "own", once connected
    this.room = null;
    this.people = new Map(); // identity: {mic, speaking}. In the club's room without Svaram, who is nobody there
    this.svaram = { here: false, speaking: false };
    this.front = []; // who has spoken, the last one first
    this.unsaid = [];
    this.fails = 0;
  }

  /** In a tap: the library is fetched, and a room that was not allowed to sound may do so now. */
  prepare() {
    if (this.room && !this.room.canPlaybackAudio) this.room.startAudio().catch(() => {});
    library().catch(() => {}); // `enter` tries again
  }

  /** The room to be in from now on: "club", "own" or null. */
  want(which) {
    if (this.wanted === which) return;
    this.wanted = which;
    this.unsaid = [];
    this.fails = 0;
    this.awake?.();
    this.walk();
  }

  async walk() {
    if (this.walking) return;
    this.walking = true;
    while (this.inside !== this.wanted) {
      if (this.inside) await this.leave();
      else if (!(await this.enter(this.wanted))) await this.rest();
    }
    this.walking = false;
  }

  /** The next try to come in is made at once. */
  hurry() {
    if (this.inside === this.wanted) return;
    this.fails = 0;
    this.awake?.();
  }

  rest() {
    const wait = WAITS[Math.min(this.fails++, WAITS.length - 1)];
    return new Promise((resolve) => {
      this.awake = resolve;
      setTimeout(resolve, wait);
    });
  }

  async enter(which) {
    try {
      const kit = await library();
      const pass = this.wanted === which && (await this.pass(which));
      if (this.wanted !== which) return true;
      if (!pass) return false;
      const room = new kit.Room({ publishDefaults: { stopMicTrackOnMute: true } });
      this.listen(room, kit.RoomEvent);
      await room.connect(pass.url, pass.token);
      Object.assign(this, { room, inside: which, fails: 0, agent: kit.ParticipantKind.AGENT });
    } catch {
      return false;
    }
    this.count();
    this.speech.settle();
    this.say();
    return true;
  }

  async leave() {
    const room = this.room;
    this.forget();
    await room.disconnect(true).catch(() => {});
  }

  forget() {
    Object.assign(this, { room: null, inside: null, people: new Map(), front: [], svaram: { here: false, speaking: false } });
    this.voices.dropAll();
    this.changed();
  }

  listen(room, events) {
    const count = () => this.room === room && this.count();
    for (const event of [
      events.ParticipantConnected,
      events.ParticipantDisconnected,
      events.TrackPublished,
      events.TrackUnpublished,
      events.TrackMuted,
      events.TrackUnmuted,
      events.ActiveSpeakersChanged,
    ])
      room.on(event, count);
    room.on(events.ParticipantConnected, () => this.room === room && this.say());
    room.on(events.TrackSubscribed, (track) => track.kind === "audio" && this.voices.hear(track));
    room.on(events.TrackUnsubscribed, (track) => this.voices.drop(track));
    room.on(events.DataReceived, (bytes, from, _kind, topic) => this.room === room && this.take(bytes, from, topic));
    room.on(events.Disconnected, () => {
      if (this.room !== room) return;
      this.forget();
      this.lost();
      this.fails = 2; // it was taken from us: a newer page may have the place
      this.rest().then(() => this.walk());
    });
  }

  count() {
    const speaking = new Set(this.room.activeSpeakers.map((person) => person.identity));
    this.people = new Map();
    this.svaram = { here: false, speaking: false };
    for (const person of this.room.remoteParticipants.values()) {
      if (person.kind === this.agent) this.svaram = { here: true, speaking: speaking.has(person.identity) };
      if (person.kind === this.agent && this.inside === "club") continue;
      const mic = [...person.audioTrackPublications.values()].some((track) => !track.isMuted);
      this.people.set(person.identity, { mic, speaking: mic && speaking.has(person.identity) });
    }
    this.speaking = speaking.has(this.room.localParticipant.identity);
    for (const [identity, { speaking: speaks }] of this.people) if (speaks) this.bringToFront(identity);
    this.changed();
  }

  /** Whoever is seen there already keeps the place: two who talk with each other do not change it at every word. */
  bringToFront(identity) {
    if (!this.front.slice(0, FRONT).includes(identity)) this.front = [identity, ...this.front.filter((one) => one !== identity)];
  }

  /** In the club's room only Svaram's own place in the call is believed: nobody else can put words into Svaram's mouth. */
  take(bytes, from, topic) {
    if (topic !== TOPIC || (this.inside === "club" && from?.kind !== this.agent)) return;
    try {
      this.told(JSON.parse(new TextDecoder().decode(bytes)));
    } catch (problem) {
      if (!(problem instanceof SyntaxError)) throw problem;
    }
  }

  /** A message to Svaram, and to nobody else in the room; it waits until Svaram is there. */
  tell(message) {
    this.unsaid = [...this.unsaid, message];
    this.say();
  }

  say() {
    const there = this.inside === "own" ? this.room?.remoteParticipants.size > 0 : this.svaram.here;
    if (!this.inside || !there) return;
    const messages = this.unsaid;
    this.unsaid = [];
    // without an address LiveKit hands it to everybody in the room, and what somebody types is for no other phone
    const destinationIdentities = [...this.room.remoteParticipants.values()].filter(({ kind }) => kind === this.agent).map(({ identity }) => identity);
    for (const message of messages) {
      const bytes = new TextEncoder().encode(JSON.stringify(message));
      this.room.localParticipant.publishData(bytes, { reliable: true, topic: TOPIC, destinationIdentities }).catch(() => {});
    }
  }
}
