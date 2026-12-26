// The picture of what she kept, and what she can change on it.

import { button, crown, field, frame } from "../alone/screens/frame.js";

/** Bare. */
export const screen = (reader, say) => frame({
  kind: "sending",
  crown: crown({ row: button({ press: "leave_kept", sign: "back", label: say("label.back"), kind: "round" }) }),
  field: field(""),
  wall: "",
});
