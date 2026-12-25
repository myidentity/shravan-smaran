// Put into a page before anything of its own runs: a made-up microphone that says what the test tells it to, and an ear
// that notes when each sound of the page can be heard. Times are milliseconds since 1970, the same clock for every page.
(() => {
  const now = () => performance.timeOrigin + performance.now();
  const phone = {
    asked: [], tracks: [], refuse: false, held: false, release: null, said: [], silenced: [], began: [], taps: [], loud: {}, voices: {}, elements: [],
  };
  window.__phone = phone;
  let context = null;
  let out = null;

  navigator.mediaDevices.getUserMedia = async () => {
    phone.asked.push({ at: now(), inTap: navigator.userActivation.isActive });
    if (phone.held) await new Promise((go) => { phone.release = go; });
    if (phone.refuse) throw new DOMException("Permission denied", "NotAllowedError");
    context ??= new AudioContext();
    await context.resume();
    out = context.createMediaStreamDestination();
    const [track] = out.stream.getAudioTracks();
    phone.tracks.push(track);
    return out.stream;
  };

  // Says one recorded sentence into the open microphone; answers when it is over.
  phone.say = async (name) => {
    const bytes = Uint8Array.from(atob(phone.voices[name]), (letter) => letter.charCodeAt(0));
    const sound = await context.decodeAudioData(bytes.buffer);
    const source = context.createBufferSource();
    source.buffer = sound;
    source.connect(out);
    const from = now();
    await new Promise((over) => { source.onended = over; source.start(); });
    const said = { name, from, to: now() };
    phone.said.push(said);
    return said;
  };
  phone.open = () => phone.tracks.filter((track) => track.readyState === "live" && track.enabled).length;

  document.addEventListener("click", (event) => {
    phone.taps.push({ at: now(), on: event.target.closest("button")?.innerText?.trim() ?? "" });
  }, true);

  const play = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function (...rest) {
    if (!phone.elements.includes(this)) {
      phone.elements.push(this);
      this.addEventListener("playing", () => phone.began.push({ at: now(), src: this.srcObject ? null : new URL(this.currentSrc).pathname }));
      this.addEventListener("pause", () => phone.silenced.push({ at: now(), book: Boolean(this.currentSrc && !this.srcObject) }));
    }
    return play.apply(this, rest);
  };
  phone.book = () => {
    const book = phone.elements.find((element) => element.currentSrc.includes("/sound/"));
    return book ? { src: new URL(book.currentSrc).pathname, at: book.currentTime, playing: !book.paused && book.readyState > 2 } : null;
  };

  // The voices of a call come as streams: note each stretch in which one is loud.
  const ears = new Map();
  setInterval(() => {
    for (const element of phone.elements) {
      const stream = element.srcObject;
      if (!stream?.getAudioTracks?.().length || element.paused) continue;
      if (!ears.has(stream.id)) {
        context ??= new AudioContext();
        const analyser = context.createAnalyser();
        context.createMediaStreamSource(stream).connect(analyser);
        ears.set(stream.id, { analyser, data: new Float32Array(analyser.fftSize) });
        phone.loud[stream.id] = [];
      }
      const { analyser, data } = ears.get(stream.id);
      analyser.getFloatTimeDomainData(data);
      const level = Math.sqrt(data.reduce((sum, value) => sum + value * value, 0) / data.length);
      if (level > 0.01) phone.loud[stream.id].push(now());
    }
  }, 20);
  phone.heard = (since) => Object.values(phone.loud).flat().filter((at) => at >= since).sort((a, b) => a - b);
})();
