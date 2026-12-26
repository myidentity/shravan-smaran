// After the last line: the last picture stays, and over it that the night is over.

import { html } from "../../html.js";
import { button, foot, notice, pair } from "../../alone/screens/frame.js";
import { moment, paper } from "../../alone/screens/sheet.js";
import { nightName } from "../../night.js";
import { inOrder, who } from "../people.js";
import { asReader } from "../reader.js";
import { enough, onPaper } from "./parts.js";

export function ended(club, say) {
  const { state } = club;
  const reader = asReader(club);
  const others = inOrder(state.people);
  const [over, here] = say("the_end", { night: nightName(say) });
  const talk = others.length > 0 && !state.enough;
  const see = club.cards.any.today; // the talk stays the main press: somebody may wait for it
  const out = button({ press: "enough", word: say("enough_today"), kind: talk || see ? "quiet" : "main" });
  const cards = see && button({ press: "cards", sign: "cards", word: say.cards("see"), kind: talk ? "plain" : "main" });
  return paper({
    row: onPaper(club, say, "stands"),
    field: html`<section class="field asks" data-key="field"><h1 class="headline" data-key="over">${over}</h1><p class="answer" data-key="here">${here}</p></section>${moment(reader)}`,
    wall: html`${others.length > 0 && who(club, others, say, { label: say("label.who_is_here") })}${state.enough && enough(say)}${notice(reader, say)}
      ${talk ? foot(cards ? pair(cards, out) : out, button({ press: "come_in", sign: "people", word: say("talk_with_others"), kind: "main" })) : foot(out, cards)}`,
  });
}
