"""A stand-in for LiveKit's page library, as text for the browser. `window.call` says what the page did with it, and lets
a test be the others in the room or Svaram."""

STAND_IN = """
(() => {
  const names = ["ParticipantConnected", "ParticipantDisconnected", "TrackPublished", "TrackUnpublished", "TrackMuted",
    "TrackUnmuted", "ActiveSpeakersChanged", "TrackSubscribed", "TrackUnsubscribed", "DataReceived", "Disconnected"];
  const RoomEvent = Object.fromEntries(names.map((name) => [name, name]));
  const call = (window.call = { rooms: [], published: [], unpublished: [], told: [], order: [], attached: 0 });

  class LocalAudioTrack {
    constructor(media, constraints, provided) { Object.assign(this, { media, provided, buffer: false }); }
    startPreConnectBuffer() { this.buffer = true; }
    stopPreConnectBuffer() { this.buffer = false; }
    stop() { this.media.stop(); }
  }

  class Room {
    constructor(options) {
      Object.assign(this, { options, listeners: {}, remoteParticipants: new Map(), activeSpeakers: [], canPlaybackAudio: true });
      const room = this;
      this.localParticipant = {
        identity: "p-2",
        async publishTrack(track, options) {
          const publication = { track, name: options.name };
          call.published.push({ name: options.name, buffer: options.preConnectBuffer && track.buffer, state: track.media.readyState });
          return publication;
        },
        async unpublishTrack(track) { call.unpublished.push(track.media.readyState); },
        async publishData(bytes, options) { call.told.push({ ...JSON.parse(new TextDecoder().decode(bytes)), topic: options.topic, to: options.destinationIdentities }); },
      };
    }
    on(name, take) { (this.listeners[name] ??= []).push(take); return this; }
    emit(name, ...what) { (this.listeners[name] ?? []).forEach((take) => take(...what)); }
    async connect(url, token) {
      call.order.push("in");
      await new Promise((resolve) => setTimeout(resolve, 30));
      call.rooms.push(this);
      call.room = this;
    }
    async disconnect() { call.order.push("out"); if (call.room === this) call.room = null; }
    async startAudio() {}
  }

  const ParticipantKind = { STANDARD: 0, AGENT: 4 };
  const somebody = (identity) => {
    const agent = !identity.startsWith("p-");
    const kind = agent ? ParticipantKind.AGENT : ParticipantKind.STANDARD;
    return { identity, kind, isAgent: agent, audioTrackPublications: new Map() };
  };

  call.join = (identity, mic = false) => {
    const person = somebody(identity);
    if (mic) person.audioTrackPublications.set("a", { isMuted: false });
    call.room.remoteParticipants.set(identity, person);
    call.room.emit("ParticipantConnected", person);
    if (mic) call.room.emit("TrackSubscribed", { kind: "audio", attach: () => call.attached++, detach: () => call.attached-- });
  };
  call.part = (identity) => {
    call.room.remoteParticipants.delete(identity);
    call.room.emit("ParticipantDisconnected");
  };
  call.speak = (...identities) => {
    call.room.activeSpeakers = identities.map((identity) => ({ identity }));
    call.room.emit("ActiveSpeakersChanged", call.room.activeSpeakers);
  };
  // Data of whoever this is: at LiveKit another page's reaches this one too.
  call.says = (identity, message) => {
    const bytes = new TextEncoder().encode(JSON.stringify(message));
    call.room.emit("DataReceived", bytes, somebody(identity), 0, "svaram");
  };
  call.svaram = (message) => call.says("svaram", message);
  call.breaks = () => call.room.emit("Disconnected");

  window.LivekitClient = { Room, RoomEvent, LocalAudioTrack, ParticipantKind };
})();
"""
