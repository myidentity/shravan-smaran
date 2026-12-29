/* The help shows ONE thing at a time. Nothing in the address: the welcome, and under it the list of all the help (#find). #story-1 to #story-7: one story. #ask and its sisters, as the app sends people: that answer alone. Without this script everything simply stands below each other. */
const root = document.documentElement, all = (q) => [...document.querySelectorAll(q)], up = document.querySelector(".name").getAttribute("href");
const back = document.querySelector(".back > a"), word = back.textContent; let story = ""; // from a story to the answer that shows where to press, and back to that story
const faces = all(".face"), langs = all(".tongues a");
const still = () => all(".scene iframe, .scene video").forEach((f) => { f.closest(".scene").classList.remove("on"); f.remove(); });
function show() {
  const name = decodeURIComponent(location.hash.slice(1)), face = faces.find((f) => f.id === name) || faces[0], kind = ["welcome", "tale", "find", "answer"].find((k) => face.classList.contains(k));
  still();
  if (kind === "tale") story = face.id; else if (kind !== "answer") story = "";
  back.hash = story || "find"; back.lastChild.textContent = story ? back.dataset.back : word;
  // the list of all the help stands under the welcome
  const front = kind === "welcome" || kind === "find"; faces.forEach((f) => f.classList.toggle("now", f === face || (front && (f === faces[0] || f.id === "find"))));
  root.dataset.face = front ? "welcome" : kind; langs.forEach((a) => (a.hash = face === faces[0] ? "" : face.id)); scrollTo({ top: kind === "find" ? face.getBoundingClientRect().top + scrollY - document.querySelector(".bar").offsetHeight : 0, behavior: "instant" });
}
addEventListener("hashchange", show); show();
all(".play").forEach((b) => (b.onclick = () => { const t = b.closest(".tale"), s = b.closest(".scene"); s.insertAdjacentHTML("beforeend", player("full", +t.dataset.from, +t.dataset.to, up)); s.classList.add("on"); wire(s, still); })); // a story is over: the painting comes back, not YouTube's end screen
// Whoever comes from the app has it open behind this page: no second "Open the app", but the word to close this one. The app names no site when it opens a tab: a new tab that opens at one answer is from there.
if (document.referrer.startsWith("https://entry.34-100-172-44.sslip.io") || (!document.referrer && history.length === 1 && faces.some((f) => f.id === location.hash.slice(1) && f.classList.contains("answer")))) sessionStorage.setItem("from", "app"); else if (document.referrer.startsWith(location.origin) && !document.referrer.includes("/help/")) sessionStorage.removeItem("from");
root.dataset.phone = /android/i.test(navigator.userAgent) ? "android" : /iphone|ipad/i.test(navigator.userAgent) || (/macintosh/i.test(navigator.userAgent) && navigator.maxTouchPoints > 1) ? "iphone" : ""; // the microphone's answer: only the lines of one's own phone
root.classList.toggle("from-app", sessionStorage.getItem("from") === "app");
