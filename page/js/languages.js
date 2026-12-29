// The eight languages, each by its own name.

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

const PLACES = ["clubs", "talks", "evenings"];
const EVERYWHERE = "en,kn"; // where the server has written nothing: a page that is opened as a file

const listed = (name) => (document.documentElement.dataset[name] ?? EVERYWHERE).split(",").filter(Boolean);

/** The languages that may be chosen on this page. The server has written them into its first tag, so they are known before it says anything on the line. */
export const offered = () => listed("languages");

/** What the server has said is ready, in the order in which the page offers it: a button does not move when the server speaks. */
export const inOrder = (codes) => [...offered().filter((code) => codes.includes(code)), ...codes.filter((code) => !offered().includes(code))];

/** Whether somebody who reads this language may go there: `clubs` (a club that writes, the shelf of clubs, starting one), `talks` (a club that meets), `evenings` (the open evening). A press that leads to a
 * place where the reader's language is not spoken is not drawn. */
export function mayGo(place, language) {
  if (!PLACES.includes(place)) throw new Error(`no place: ${place}`);
  return listed(place).includes(language);
}

/** The language of a page on which nobody has chosen yet: the phone's, if there are words for it. */
export function phoneLanguage(ready, phone = navigator.language) {
  const code = String(phone ?? "").toLowerCase().split("-")[0];
  return ready.includes(code) ? code : "en";
}
