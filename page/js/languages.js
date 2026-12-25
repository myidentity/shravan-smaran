// The eight languages, each by its own name, and the fonts a language is written with.

export const NAMES = {
  mr: "मराठी",
  en: "English",
  kn: "ಕನ್ನಡ",
  hi: "हिन्दी",
  ta: "தமிழ்",
  te: "తెలుగు",
  bn: "বাংলা",
  gu: "ગુજરાતી",
};

const FONTS = "https://fonts.googleapis.com/css2?display=swap";
const ANEK = {
  mr: "Devanagari",
  en: "Latin",
  kn: "Kannada",
  hi: "Devanagari",
  ta: "Tamil",
  te: "Telugu",
  bn: "Bangla",
  gu: "Gujarati",
};
// The book's own letters. An English book is set in the Latin letters that come with the Marathi ones.
const BOOK = { en: "Tiro+Devanagari+Marathi", kn: "Tiro+Kannada" };
const WEIGHTS = ":wght@400..800";

/** The phone's own languages first, as the phone has them; the others keep their order. */
export function inPhoneOrder(codes, phone = navigator.languages ?? [navigator.language]) {
  const wanted = phone.map((tag) => String(tag).toLowerCase().split("-")[0]);
  const rank = (code) => (wanted.includes(code) ? wanted.indexOf(code) : wanted.length);
  return [...codes].sort((a, b) => rank(a) - rank(b));
}

/** The language of a page on which nobody has chosen yet: the phone's, if there are words for it. */
export function phoneLanguage(ready, phone = navigator.language) {
  const code = String(phone ?? "").toLowerCase().split("-")[0];
  return ready.includes(code) ? code : "en";
}

/** Only the letters of the languages' names: a few kilobytes for the scripts of all eight. With the same weights as the
 * whole fonts, or a browser would go on taking these few letters, and the rest from the phone. What a person typed is no
 * part of an address, so the Latin letters come whole. */
export function fontsForNames() {
  load("latin", `${FONTS}&family=Anek+Latin${WEIGHTS}`);
  const scripts = [...new Set(Object.values(ANEK))].filter((name) => name !== "Latin");
  const families = scripts.map((name) => `family=Anek+${name}${WEIGHTS}`);
  const letters = encodeURIComponent(Object.values(NAMES).join(""));
  load("names", `${FONTS}&${families.join("&")}&text=${letters}`);
}

export function fontsFor(code) {
  const families = [...new Set(["Latin", ANEK[code]])].map((name) => `family=Anek+${name}${WEIGHTS}`);
  if (BOOK[code]) families.push(`family=${BOOK[code]}`);
  load(code, `${FONTS}&${families.join("&")}`);
}

const loaded = new Set();

function load(name, address) {
  if (loaded.has(name)) return;
  loaded.add(name);
  const link = document.createElement("link");
  link.rel = "stylesheet";
  link.href = address;
  document.head.append(link);
}
