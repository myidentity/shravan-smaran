// In which clubs a reader's language is spoken. One that writes needs less ready in a language than one that meets, so a language can be let into the first and not into the second (`server/offered.py`).

import { mayGo } from "../languages.js";

const PLACES = { together: "talks", apart: "talks", letters: "clubs" }; // the ways in which a club reads, in the order in which they are offered
export const WAYS = Object.keys(PLACES);

export const isSpokenIn = (way, language) => mayGo(PLACES[way], language);
