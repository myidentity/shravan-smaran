// The one question before somebody leaves a club.

import { html } from "../html.js";

export const leaving = (club, say) => html`<main class="phone leaving" data-key="leave"><p>${say.leaving("what_stays")}</p><button type="button" data-press="our_page">${
  say.leaving("not_now")}</button><button type="button" class="main" data-press="leave_sure">${say.leaving("leave")}</button></main>`;
