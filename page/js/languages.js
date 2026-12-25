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

/** The language of a page on which nobody has chosen yet: the phone's, if there are words for it. */
export function phoneLanguage(ready, phone = navigator.language) {
  const code = String(phone ?? "").toLowerCase().split("-")[0];
  return ready.includes(code) ? code : "en";
}
