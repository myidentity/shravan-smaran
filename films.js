/* The films, for BOTH pages (the first page and the help). THE FILMS: put a YouTube id into `youtube` and both pages play it from there; `soon: true` keeps a film off. Nothing else has to be changed: "Watch" in the bar, the stories in the help and on the first page come by themselves. */
const FILMS = {
  short: { youtube: "4wU8NyGJifM", files: ["short.mp4"], poster: "img/film-short.jpg", name: "The film in three minutes", length: "3:08" },
  made: { youtube: "n5JeHmvTgHk", files: [], poster: "img/film-made.jpg", name: "How we made it, and where it can go", length: "2:17" },
  full: { youtube: "dpCew8mMIvw", files: ["full-av1.mp4", "full-hevc.mp4"], poster: "img/film-full.jpg", name: "The full film", length: "9:58" },
};
const AT_HOME = /^(127\.|192\.168\.|localhost)/.test(location.hostname) && !location.search.includes("away"); // the files play on this laptop and his wifi alone; ?away shows the page as the web sees it
const PLAYLIST = "PLaVYeXbU-rK4"; // the YouTube playlist of all three

// A film is on the pages when YouTube has it (his word of 29 December: the files go nowhere yet). Without any, nothing on them speaks of films.
const ready = Object.keys(FILMS).filter((k) => !FILMS[k].soon && (AT_HOME || FILMS[k].youtube));
document.documentElement.classList.toggle("no-films", !ready.length); document.documentElement.classList.toggle("no-stories", !ready.includes("full"));

// The film on YouTube itself, for whoever's browser refuses the player here.
const onYouTube = (key, from = 0) => `https://www.youtube.com/watch?v=${FILMS[key].youtube}${from ? `&t=${from}s` : `&list=${PLAYLIST}`}`;

// The player of a film, from a second to a second. ⛔ `referrerpolicy` must stay: without the site's name YouTube says "Video player configuration error" (153) in every browser that holds it back (his find, 29 December).
// `up` is the way from the page to the first page's folder.
function player(key, from = 0, to = 0, up = "") {
  const f = FILMS[key];
  if (f.youtube) return `<iframe src="https://www.youtube-nocookie.com/embed/${f.youtube}?autoplay=1&rel=0&playsinline=1&enablejsapi=1&origin=${encodeURIComponent(location.origin)}&start=${from}${to ? `&end=${to}` : `&list=${PLAYLIST}`}" title="${f.name}" referrerpolicy="strict-origin-when-cross-origin" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>`;
  const kind = (u) => (u.includes("av1") ? 'video/mp4; codecs="av01.0.08M.08"' : "video/mp4");
  return `<video controls autoplay playsinline>${f.files.map((u) => `<source src="${up}films/${u}#t=${from}${to ? `,${to}` : ""}" type='${kind(u)}'>`).join("")}</video>`;
}

// Talks with YouTube's player: its own automatic subtitles stay off (the film carries its words in the picture), and `over` is called when the piece has ended.
function wire(box, over = () => {}) {
  const f = box.querySelector("iframe"); if (!f) return; const say = (m) => f.contentWindow?.postMessage(JSON.stringify(m), "*"), tell = (func, ...args) => say({ event: "command", func, args });
  f.onload = () => say({ event: "listening", id: "film" });
  addEventListener("message", function hear(e) {
    if (!f.isConnected) return removeEventListener("message", hear); if (e.source !== f.contentWindow) return; let m; try { m = JSON.parse(e.data); } catch { return; }
    const state = m.event === "onStateChange" ? m.info : m.info?.playerState; if (state === 1 || m.event === "onApiChange") { tell("setOption", "captions", "track", {}); tell("unloadModule", "captions"); } if (state === 0) over();
  });
}
