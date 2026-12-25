// Writing a letter (5-03): a field, "Send", and who will read it.

import { html } from "../../html.js";

export const writing = (club, say) => html`<main class="phone a-letter" data-key="write"><textarea id="letter" aria-label="${say.letters("your_words")}">${
  club.letters.draft}</textarea><button type="button" class="main" data-press="letter_send">${say.letters("send")}</button></main>`;
