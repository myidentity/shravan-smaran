// Who comes from another page of the app by a press that says what comes next. From a club that reads apart: "Read to Milestone One", "Read on", "On to Milestone Two": her own book goes on at once, in
// the way she used last. The phone may hold the sound back, for she has pressed nothing on this page yet: then "Tap to listen" stands there, as wherever it does. From the end of an open evening:
// "See the cards".

import { FROM_CLUB, GO_ON, READ_TO_HER, SEE_CARDS } from "../keep.js";
import { PRESSES } from "./presses.js";


/** Takes the sign out of the address bar at once, so that a page that is loaded anew begins at the first screen. Gives what looks, after each drawing, whether the server
 * has said where she was. */
export function goesOnAtOnce(reader) {
  let sign = location.hash;
  reader.fromClub = [FROM_CLUB, GO_ON, READ_TO_HER, SEE_CARDS].includes(sign);
  if (reader.fromClub) history.replaceState(null, "", location.pathname + location.search);
  return () => {
    const does = DOES[sign];
    if (!does || !reader.server.greeted || (reader.you && !reader.night && does !== seesHerCards)) return;
    sign = null;
    setTimeout(() => reader.place === "door" && does(reader)); // after this hello is over
  };
}

const seesHerCards = (reader) => PRESSES.cards(reader);
const DOES = { [GO_ON]: (reader) => goesOn(reader), [READ_TO_HER]: readsToHer, [SEE_CARDS]: seesHerCards };

/** "Read it to me", pressed on another page: something is heard in any case, also by whoever is nobody yet, and by who has finished all of it. */
function readsToHer(reader) {
  if (!reader.you) return void PRESSES.begin(reader, "ear");
  const newest = reader.rows.at(-1);
  if (reader.stageOf(newest) !== "finished" || reader.isInside) return goesOn(reader, "ear");
  reader.way = "ear";
  PRESSES.restart(reader, newest.number);
}

/** In the newest night that she may open, for that is the one the club's page speaks of, whichever she heard last: from where she is in it, or from its beginning. When she has finished that too, in the one
 * that she is hearing once more. Somebody whom the server does not know finds the first screen. */
function goesOn(reader, way = reader.way) {
  if (!reader.you) return;
  const newest = reader.rows.at(-1), isOver = reader.stageOf(newest) === "finished";
  if (isOver && !reader.isInside) return;
  reader.way = way;
  PRESSES.go_on(reader, isOver ? undefined : newest.number);
}
