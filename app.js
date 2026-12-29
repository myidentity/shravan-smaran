/* The first page of Shravan Smaran. The films and their player: films.js. */
const $ = (q, of = document) => of.querySelector(q), $$ = (q, of = document) => [...of.querySelectorAll(q)];
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.500 18.500 12 8 18.500z"/></svg>';

// ---- the films: one large player, three to choose from
const screen = $("#screen"), films = $("#films");
let chosen = "short";
function poster(key) {
  chosen = key; const f = FILMS[key]; if (f.youtube) $("#elsewhere").href = onYouTube(key);
  screen.innerHTML = `<button type="button" class="start" aria-label="Play: ${f.name}"><img src="${f.poster}" alt=""><span><i>${PLAY}</i>${f.name}<small>${f.length}</small></span></button>`;
  $(".start", screen).onclick = () => toFilm(key);
  $$("button", films).forEach((b) => b.setAttribute("aria-pressed", b.dataset.key === key));
}
function play(key, from = 0) {
  poster(key); hush(); still(); screen.innerHTML = player(key, from); wire(screen); if (FILMS[key].youtube) $("#elsewhere").href = onYouTube(key, from);
}
films.innerHTML = ready.map((key) => [key, FILMS[key]]).map(([key, f]) => `<button type="button" data-key="${key}" aria-pressed="false"><span class="thumb"><img src="${f.poster}" alt="" loading="lazy"><i>${f.length}</i></span><b>${f.name}</b></button>`).join("");
films.onclick = (e) => { const b = e.target.closest("button"); if (b) toFilm(b.dataset.key); };
const toFilm = (key, from) => { play(key, from); screen.scrollIntoView({ block: "center", behavior: calm.matches ? "auto" : "smooth" }); };
$$("[data-film]").forEach((a) => (a.onclick = (e) => { e.preventDefault(); toFilm(a.dataset.film); }));

// ---- how high the headline stands, for the two buttons above it
const up = () => { const h = $(".hero"); h.style.setProperty("--up", `${Math.round(h.getBoundingClientRect().bottom - $(".words h1").getBoundingClientRect().top)}px`); };
new ResizeObserver(up).observe($(".words")); addEventListener("resize", up); document.fonts?.ready.then(up); up();

// ---- the first picture: press her or him, and hear the same line
let heard = null;
function hush() { if (!heard) return; const { half, sound } = heard; heard = null; sound.pause(); sound.currentTime = 0; half.classList.remove("on"); $(".hero").classList.remove("heard"); }
$$(".hero .line").forEach((l) => (l.innerHTML = l.textContent.split(" ").map((w) => `<span>${w}</span>`).join(" ")));
$$(".hear").forEach((b) => {
  const half = b.closest(".half"), sound = $(`#v-${b.dataset.voice}`), words = $$(".line span", half);
  b.onclick = () => { const mine = heard?.half === half; hush(); still(); if (mine) return; heard = { half, sound }; half.classList.add("on"); $(".hero").classList.add("heard"); words.forEach((w) => w.classList.remove("lit")); sound.play().catch(hush); };
  sound.addEventListener("timeupdate", () => { const n = Math.ceil((sound.currentTime / (sound.duration || 6)) * 1.08 * words.length); words.forEach((w, i) => w.classList.toggle("lit", i < n)); });
  sound.addEventListener("ended", () => heard?.sound === sound && setTimeout(() => heard?.sound === sound && hush(), 700));
});

// ---- one line in eight languages: press a page, and hear it
const page = new Audio(); let leaf = null;
function still() { if (!leaf) return; leaf.classList.remove("on"); leaf = null; page.pause(); }
$$(".said").forEach((l) => (l.innerHTML = l.textContent.split(" ").map((w) => `<span>${w}</span>`).join(" ")));
$("#leaves").onclick = (e) => {
  const l = e.target.closest(".leaf"); if (!l) return; const mine = l === leaf; still(); hush(); if (mine) return;
  leaf = l; l.classList.add("on"); $$(".said span", l).forEach((w) => w.classList.remove("lit")); page.src = `snd/l-${l.dataset.l}.m4a`; page.play().catch(still);
};
page.ontimeupdate = () => { if (!leaf) return; const w = $$(".said span", leaf), all = w.reduce((n, x) => n + x.textContent.length, 0), upto = (page.currentTime / (page.duration || 7)) * 1.06 * all; let n = 0; w.forEach((x) => { x.classList.toggle("lit", n < upto); n += x.textContent.length; }); };
page.onended = () => { const l = leaf; setTimeout(() => l === leaf && still(), 600); };

// ---- what you can do with it: turned by hand, by arrow or by dot
const reel = $("#reel"), cards = $$("article", reel), dots = $("#dots");
cards.forEach((c, i) => {
  const d = document.createElement("button"); d.type = "button"; d.ariaLabel = $("h3", c).textContent; d.onclick = () => turn(i); dots.append(d);
  const w = document.createElement("button"); w.type = "button"; w.className = "story"; w.innerHTML = `${PLAY}Watch this story`; w.onclick = () => toFilm("full", +c.dataset.at); c.append(w);
});
const middle = () => { const x = reel.scrollLeft + reel.clientWidth / 2; return cards.reduce((a, c, i) => (Math.abs(c.offsetLeft + c.offsetWidth / 2 - x) < Math.abs(cards[a].offsetLeft + cards[a].offsetWidth / 2 - x) ? i : a), 0); };
function turn(i) { const c = cards[Math.max(0, Math.min(cards.length - 1, i))]; reel.scrollTo({ left: c.offsetLeft + c.offsetWidth / 2 - reel.clientWidth / 2, behavior: calm.matches ? "auto" : "smooth" }); }
let now = -1;
function mark() { const m = middle(); if (m === now) return; now = m; cards.forEach((c, i) => c.classList.toggle("now", i === m)); [...dots.children].forEach((d, i) => d.setAttribute("aria-current", i === m)); $('[data-turn="-1"]').disabled = m === 0; $('[data-turn="1"]').disabled = m === cards.length - 1; }
reel.addEventListener("scroll", mark, { passive: true }); addEventListener("resize", mark); mark();
$$("[data-turn]").forEach((b) => (b.onclick = () => turn(now + +b.dataset.turn)));
cards.forEach((c, i) => $(".scene", c).addEventListener("click", () => i !== now && turn(i)));

// ---- the app's screens in the language you press
$$("[data-tongue]").forEach((b) => (b.onclick = () => {
  $$("[data-tongue]").forEach((o) => o.setAttribute("aria-pressed", o === b));
  for (const n of ["home", "listen", "answer"]) { const t = b.dataset.tongue, i = $(`#t-${n}`), u = n === "answer" && t !== "hi" ? "img/ph-answer.webp" : `img/ph-${n}-${t}.webp`, next = new Image(); next.onload = () => { i.src = u; i.animate?.([{ opacity: 0.25 }, { opacity: 1 }], 350); }; next.src = u; }
}));

// ---- the lamps in the tree
const lamps = $(".lamps"), pen = lamps.getContext("2d"), LONG = [62, 100, 36, 30, 88, 118, 70, 104, 78, 34, 28, 74], FEW = [84, 30, 96, 74, 26, 60]; // short where the faces are
let W = 0, H = 0;
function size() { const d = Math.min(devicePixelRatio || 1, 2); W = lamps.clientWidth; H = lamps.clientHeight; lamps.width = W * d; lamps.height = H * d; pen.setTransform(d, 0, 0, d, 0, 0); }
function draw(t) {
  pen.clearRect(0, 0, W, H); const n = W < 700 ? 6 : 12, loud = heard ? 1.35 : 1;
  for (let i = 0; i < n; i++) {
    const a = calm.matches ? 0 : Math.sin(t * 1.3 + i * 2.1) * 0.05, x = ((i + 0.5) / n) * W, l = W < 700 ? FEW[i] * 0.7 : LONG[i], ex = x + Math.sin(a) * l, ey = Math.cos(a) * l, r = 62 * loud * (0.94 + 0.06 * Math.sin(t * 3 + i));
    const g = pen.createRadialGradient(ex, ey + 6, 2, ex, ey + 6, r); g.addColorStop(0, "rgba(255,201,77,.5)"); g.addColorStop(0.35, "rgba(255,170,60,.16)"); g.addColorStop(1, "rgba(255,150,50,0)");
    pen.strokeStyle = "#7d4390"; pen.lineWidth = 3; pen.beginPath(); pen.moveTo(x, 0); pen.lineTo(ex, ey); pen.stroke(); pen.fillStyle = g; pen.beginPath(); pen.arc(ex, ey + 6, r, 0, 7); pen.fill(); pen.fillStyle = "#ffd36b"; pen.beginPath(); pen.arc(ex, ey + 6, 7, 0, 7); pen.fill();
  }
}
let seen = true; new IntersectionObserver(([e]) => (seen = e.isIntersecting)).observe(lamps);
(function tick(ms) { if (seen) draw(ms / 1000); if (!calm.matches) requestAnimationFrame(tick); })(0);
size(); draw(0); addEventListener("resize", () => { size(); draw(performance.now() / 1000); });

// ---- things rise a little when they come into sight
const rises = $$(".wrap > h2, .lead, .screen, .films, .steps > li, .tries > li, .shelf > article, .leaves > li, .made dl > div, .git, .fixes > div, .reach, .end h2");
const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px" });
rises.forEach((r) => { r.classList.add("rise"); r.style.setProperty("--late", `${(["LI", "ARTICLE", "DIV"].includes(r.tagName) ? [...r.parentElement.children].indexOf(r) % 4 : 0) * 70}ms`); io.observe(r); });

const asked = new URLSearchParams(location.search).get("film"); if (ready.length) poster(ready.includes(asked) ? asked : ready[0]); else screen.innerHTML = `<div class="soon"><img src="img/film-short.jpg" alt=""><p>The film will play here soon.</p></div>`; // the help sends whoever wants it whole to ?film=full#watch
