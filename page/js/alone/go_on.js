// Somebody of a club that reads apart comes from the club's page by "And then?" or "On to Milestone Two": her own book goes on at once, in the way she used last. The phone may hold the
// sound back, for she has pressed nothing on this page yet: then "Tap to listen" stands there, as wherever it does.

import { FROM_CLUB, GO_ON } from "../keep.js";
import { PRESSES } from "./presses.js";


/** Takes the sign out of the address bar at once, so that a page that is loaded anew begins at the first screen. Gives what looks, after each drawing, whether the server
 * has said where she was. */
export function goesOnAtOnce(reader) {
  let waits = location.hash === GO_ON;
  reader.fromClub = waits || location.hash === FROM_CLUB;
  if (reader.fromClub) history.replaceState(null, "", location.pathname + location.search);
  return () => {
    if (!waits || !reader.you || !reader.night) return;
    waits = false;
    setTimeout(() => reader.place === "door" && goesOn(reader)); // after this hello is over
  };
}

/** In the newest night that she may open, for that is the one the club's page speaks of, whichever she heard last: there "And then?", or "Begin" where it is not the first one. When she has
 * finished that too, in the one that she is hearing once more. */
function goesOn(reader) {
  const newest = reader.rows.at(-1), stage = reader.stageOf(newest);
  if (stage === "inside" || (stage === "not_begun" && newest.number > 1)) PRESSES.go_on(reader, newest.number);
  else if (reader.isInside) PRESSES.go_on(reader);
}
