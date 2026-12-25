// The way in: who invites, to which book, a language and a name. And what stands there when there is no way in.

import { html } from "../../html.js";
import { button, crown, field, foot, frame } from "../../alone/screens/frame.js";
import { NAMES } from "../../languages.js";

export const wayIn = (club, say, app) => frame({
  crown: crown({ row: html`<p>${app}</p>` }),
  field: field(""),
  wall: html`<h1>${say("invited", { name: club.state.club.inviter.name || say("guest") })}</h1>
    ${club.state.languages.ready.map((code) => button({ press: "language", value: code, word: NAMES[code] }))}
    ${club.you && club.step === "name" && html`<input id="name" type="text" aria-label="${say("your_name")}" maxlength="40">`}
    ${club.you && foot(button({ press: club.step === "name" ? "give_name" : "come_in", word: say("come_in"), kind: "main" }))}`,
});

export const nothing = (club, say, app) => frame({
  crown: crown({ row: html`<p>${app}</p>` }),
  field: field(""),
  wall: html`<h1>${club.noClub ? [say("no_club")].flat()[0] : club.full ? [say("full")].flat()[0] : ""}</h1>`,
});
