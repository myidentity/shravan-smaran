// An answer that is longer than its box moves on by itself while Svaram speaks. Nobody tells the page which word is
// spoken, so it goes by the usual pace of the voice. Whoever moves it with a finger keeps it where they put it.

const LETTERS_A_SECOND = 13;

let shown = null; // {since, text, touched}
let timer = null;

export function follow(asking) {
  const box = document.querySelector(".tells .words");
  if (!box || !asking) return stop();
  if (!shown || shown.since !== asking.since || shown.text !== asking.answer) {
    stop();
    box.scrollTop = 0;
    shown = { since: asking.since, text: asking.answer, touched: false };
    box.onpointerdown = box.onwheel = () => shown && (shown.touched = true);
    timer = setInterval(() => move(box, false), 200);
  }
  if (!asking.speaking && timer !== null) {
    move(box, true);
    clearInterval(timer);
    timer = null;
  }
}

function stop() {
  clearInterval(timer);
  timer = null;
  shown = null;
}

function move(box, over) {
  const room = box.scrollHeight - box.clientHeight;
  if (!shown || shown.touched || room <= 0) return;
  const spoken = Math.min(1, ((Date.now() - shown.since) / 1000 / Math.max(1, shown.text.length)) * LETTERS_A_SECOND);
  const wanted = over ? room : Math.min(room, Math.max(0, spoken * box.scrollHeight - box.clientHeight * 0.6));
  if (wanted > box.scrollTop + 1) box.scrollTo({ top: wanted, behavior: calm() ? "auto" : "smooth" });
}

const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
