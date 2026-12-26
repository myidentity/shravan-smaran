// When in her day the book suits her: one of four, or none. It is kept on this phone and told to nobody. All it does: it stands chosen when she comes back, and from the day after
// on one sentence greets her with it. It reminds her of nothing.

import { dayInIndia } from "../starting/days.js";

export const HOURS = ["way", "dinner", "sleep", "any"];

export class Hour {
  /** `kept`: what this phone holds at "/" (`../keep.js`), where it is `hour`: {which, day}. */
  constructor(kept) {
    this.kept = kept;
  }

  get which() {
    return this.kept.get("hour")?.which ?? null;
  }

  /** The one that stands there is taken off, with its day. Changing among the four keeps the day of her first choice: nothing begins anew. */
  press(which) {
    const { which: now, day = dayInIndia() } = this.kept.get("hour") ?? {};
    this.kept.set("hour", which === now ? undefined : { which, day });
  }

  /** Whether today, in India, comes after the day on which she first chose. */
  get isLater() {
    return dayInIndia() > (this.kept.get("hour")?.day ?? Infinity);
  }
}
