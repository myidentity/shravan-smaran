// After the last line.

import { html } from "../../html.js";
import { draw } from "../../alone/parts.js";
import { button, crown, field, foot, frame, lean, notice, pair } from "../../alone/screens/frame.js";
import { figure } from "../figures.js";
import { inOrder, tilt } from "../people.js";
import { asReader } from "../reader.js";
import { enough, top } from "./parts.js";

export function ended(club, say) {
  const { state, you } = club;
  const others = inOrder(state.people);
  const [over, here] = say("the_end");
  const mine = figure(you.colour, "closed", "holds");
  const talk = others.length > 0 && !state.enough;
  const see = club.cards.any.today; // the talk stays the main press: somebody may wait for it
  const out = button({ press: "enough", word: say("enough_today"), kind: talk || see ? "quiet" : "main" });
  const cards = see && button({ press: "cards", sign: "cards", word: say.cards("see"), kind: talk ? "plain" : "main" });
  return frame({
    kind: "rosy seats",
    crown: crown({ voice: "wide", still: true, row: top(club, say) }),
    field: field(draw("view", "low", "bare")),
    wall: html`${others.length ? beside(others, mine) : lean(mine, "--part:.5;--wide:min(252px, 29dvh)", "at")}
      <h1 data-key="over">${over}</h1><p class="answer" data-key="here">${here}</p>${state.enough && enough(say)}${notice(asReader(club), say)}
      ${talk ? foot(cards ? pair(cards, out) : out, button({ press: "come_in", sign: "people", word: say("talk_with_others"), kind: "main" })) : foot(out, cards)}`,
  });
}

/** One friend or two beside this reader, who holds the closed book. */
const beside = ([one, two], mine) => html`<div class="still-here" aria-hidden="true" data-key="lean"><i style="${tilt(0)}">${figure(one.colour)}</i><i class="mine" style="${tilt(1)}">${mine}</i>${
  two && html`<i style="${tilt(3)}">${figure(two.colour)}</i>`}</div>`;
