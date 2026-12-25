// The one question before somebody leaves a club.

import { html } from "../html.js";

export const leaving = (club, say) => html`<main class="phone leaving" data-key="leave"><p>${say.letters("leave_sure")}</p><button type="button" data-press="our_page">${
  say.letters("not_now")}</button><button type="button" class="main" data-press="leave_sure">${say.letters("leave")}</button></main>`;
