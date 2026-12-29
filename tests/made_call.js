// Stands in the place of `page/js/livekit.js`: a small library with LiveKit's names, whose rooms are on this machine
// (`tests/made_call.py`). Words are said as text: `madeCall.say("...")` goes into the microphone that is open.
// `window.holdLibrary`, set before the page is loaded, keeps the library back until `madeCall.bring()`.

const NAMES = ["ParticipantConnected", "ParticipantDisconnected", "TrackPublished", "TrackUnpublished", "TrackMuted", "TrackUnmuted",
  "ActiveSpeakersChanged", "TrackSubscribed", "TrackUnsubscribed", "DataReceived", "Disconnected"];
const RoomEvent = Object.fromEntries(NAMES.map((name) => [name, name]));
const ParticipantKind = { STANDARD: 0, AGENT: 4 };
const kindOf = (agent) => ({ kind: agent ? ParticipantKind.AGENT : ParticipantKind.STANDARD, isAgent: agent });
const locals = [];
const madeCall = (window.madeCall = { heard: [], order: [], rooms: new Set() });

class LocalAudioTrack {
  constructor(media) {
    Object.assign(this, { media, kept: null, send: null });
    locals.push(this);
  }
  startPreConnectBuffer() { this.kept = []; }
  stopPreConnectBuffer() { this.kept = null; }
  stop() { this.media.stop(); }
}

madeCall.say = (text) => {
  const open = locals.filter((track) => track.media.readyState === "live" && track.media.enabled);
  for (const track of open) {
    if (track.send) track.send({ said: text });
    else track.kept?.push(text);
  }
  return open.length;
};

class Room {
  constructor() {
    Object.assign(this, { listeners: {}, remoteParticipants: new Map(), activeSpeakers: [], canPlaybackAudio: true });
    this.localParticipant = {
      identity: null,
      publishTrack: async (track, options) => {
        const sid = crypto.randomUUID();
        track.send = (more) => this.send({ sid, ...more });
        track.send({ publish: options.name });
        if (options.preConnectBuffer) (track.kept ?? []).forEach((text) => track.send({ said: text }));
        track.kept = null;
        return { track, sid };
      },
      unpublishTrack: async (track) => {
        track.send?.({ unpublish: true });
        track.send = null;
      },
      publishData: async (bytes, { destinationIdentities = [] } = {}) => this.send({ data: new TextDecoder().decode(bytes), to: destinationIdentities }),
    };
  }
  on(name, take) { (this.listeners[name] ??= []).push(take); return this; }
  emit(name, ...what) { (this.listeners[name] ?? []).forEach((take) => take(...what)); }
  send(message) { if (this.socket.readyState === 1) this.socket.send(JSON.stringify(message)); }

  connect(url, token) {
    this.localParticipant.identity = JSON.parse(token).identity;
    this.socket = new WebSocket(`ws://${location.host}/made-call`);
    this.socket.onclose = () => { madeCall.rooms.delete(this); this.emit("Disconnected"); };
    return new Promise((resolve) => {
      this.socket.onopen = () => this.send({ in: token });
      this.socket.onmessage = ({ data }) => {
        const message = JSON.parse(data);
        if (message.people) this.fill(message.people);
        if (message.welcome) { madeCall.order.push("in"); madeCall.rooms.add(this); resolve(); }
        if (message.heard) this.hear(message);
        if (message.data) this.emit("DataReceived", new TextEncoder().encode(message.data), this.somebody(message.from), 0, "svaram");
      };
    });
  }

  async disconnect() {
    this.socket.onclose = null;
    madeCall.rooms.delete(this);
    madeCall.order.push("out");
    this.socket.close();
  }

  fill(people) {
    const before = this.remoteParticipants;
    this.remoteParticipants = new Map(people.map(({ identity, agent, tracks }) => [
      identity,
      { identity, ...kindOf(agent), audioTrackPublications: new Map(tracks.map((sid) => [sid, { isMuted: false }])) },
    ]));
    for (const person of this.remoteParticipants.values()) if (!before.has(person.identity)) this.emit("ParticipantConnected", person);
    this.emit("TrackPublished");
  }

  somebody(identity) {
    return this.remoteParticipants.get(identity) ?? { identity, ...kindOf(false) };
  }

  hear({ heard, from }) {
    madeCall.heard.push({ from, text: heard });
    this.activeSpeakers = [{ identity: from }];
    this.emit("ActiveSpeakersChanged", this.activeSpeakers);
    setTimeout(() => { this.activeSpeakers = []; this.emit("ActiveSpeakersChanged", []); }, 700);
  }
}

const kit = { Room, RoomEvent, LocalAudioTrack, ParticipantKind };
let coming = null;

export function library() {
  coming ??= new Promise((resolve) => {
    madeCall.bring = () => resolve(kit);
    if (!window.holdLibrary) resolve(kit);
  });
  return coming;
}
