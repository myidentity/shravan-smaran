// Somebody of a club that reads apart comes from the club's page by "And then?": her own book goes on at once, in the way she used last. The phone may hold the sound
// back, for she has pressed nothing on this page yet: then "Tap to listen" stands there, as wherever it does.

const GO_ON = "#go-on"; // no secret, and in no log: a browser keeps what stands after # to itself

/** Takes the sign out of the address bar at once, so that a page that is loaded anew begins at the first screen. Gives what looks, after each drawing, whether the server
 * has said where she was. `go()` is "And then?". */
export function goesOnAtOnce(reader, go) {
  let waits = location.hash === GO_ON;
  if (waits) history.replaceState(null, "", location.pathname + location.search);
  return () => {
    if (!waits || !reader.you || !reader.night) return;
    waits = false;
    setTimeout(() => reader.place === "door" && reader.hasBegun && (!reader.hasFinished || reader.isInside) && go()); // after this hello is over
  };
}
