// The door of a club for whoever is nobody there yet: what this phone knows of them, what they have chosen so far, and "This is me". `server/MESSAGES.md`, "Starting a club,
// and coming in". Nothing is sent before that press.

import { clubHere, keepFor } from "../keep.js";
import { mayBeFound } from "./doors.js";

export class Door {
  /** `club`: the page's model (`../club.js`); `link`: this club's. */
  constructor(club, link) {
    this.club = club;
    this.other = otherClub(link); // {address, name, ours, colour} of the club that this phone is in already
    this.wasHer = null; // whether that was who stands here now; null: not asked yet
    this.who = null; // the number of the name they have pressed
    this.isElse = false; // "Somebody else"
    this.wanted = 0; // the figure they would like
    this.notice = null;
    this.wasShut = false; // it was shut while they pressed "This is me"
  }

  // Reading it

  get names() {
    return this.club.state.door.names;
  }

  /** The secret of whoever has read alone here. */
  get hers() {
    return keepFor("/").get("secret") ?? null;
  }

  /** This phone may have two readers: what one of them has asked is never handed to the other unasked. */
  get asksWhoReadHere() {
    return this.hers !== null && this.wasHer === null;
  }

  /** They write their name themselves: in a club without names at once. */
  get writes() {
    return this.isElse || this.names.length === 0;
  }

  get chosen() {
    return this.names.find(({ id, taken }) => id === this.who && !taken) ?? null;
  }

  /** The figure of somebody else: the one they would like, or the next free one. */
  get figure() {
    return this.nextFree(this.wanted);
  }

  /** In a club that the command has made with nobody's name, a name may be left out, as it always could be. In one that anybody may find everybody has one. */
  get canComeIn() {
    if (!this.writes) return this.chosen !== null;
    return (this.names.length === 0 && !mayBeFound(this.club)) || this.club.name.trim() !== "";
  }

  /** Nobody new comes in. */
  get isShut() {
    return this.wasShut || this.club.state.door.shut;
  }

  /** What has to be said: also that somebody else was quicker. */
  get sentence() {
    return this.notice ?? (this.who !== null && !this.chosen ? "taken" : null);
  }

  nextFree(from) {
    const { free } = this.club.state.door;
    return free.find((figure) => figure >= from) ?? free[0] ?? 0;
  }

  // What they press

  change(some) {
    Object.assign(this, { notice: null }, some);
    this.club.change({ trouble: false });
  }

  answer = (wasHer) => this.change({ wasHer });
  choose = (who) => this.change({ who, isElse: false });
  somebodyElse = () => this.change({ who: null, isElse: true });
  toTheNames = () => this.change({ isElse: false });
  another = () => this.change({ wanted: this.nextFree(this.figure + 1) });

  async comeIn() {
    const { club } = this;
    if (club.busy) return;
    if (club.replaced && (!(await club.comeBack()) || club.you)) return;
    const said = { code: club.language, ...(this.writes ? { name: club.name.trim(), colour: this.figure } : { who: this.chosen.id }) };
    if (this.wasHer) said.own = this.hers;
    const before = club.kept.get("secret");
    this.notice = null;
    club.change({ busy: "be", trouble: false });
    const { answer, why } = await club.connection.ask("be", said);
    club.busy = null;
    if (answer) this.keep(before);
    else this.refused(why);
    club.draw();
  }

  /** From now on they are the same person here and at their own book; what somebody else has there is left alone. */
  keep(before) {
    const { kept } = this.club;
    const isNew = kept.get("secret") !== before; // `who` has come: who brought their own row has their secret already
    if (isNew && (this.hers === null || this.wasHer)) keepFor("/").set("secret", kept.get("secret"));
    if (!isNew && this.wasHer) kept.set("secret", this.hers);
    kept.set("been", true);
    this.club.chosen = null;
  }

  refused(why) {
    if (why === "taken") this.notice = "taken";
    else if (why === "words") this.notice = "cannot_stand"; // her name stays in the field
    else if (why === "full") this.club.full = true;
    else if (why === "shut") this.wasShut = true;
    else if (why === "in_club") Object.assign(this, { notice: "why.in_club", wasHer: null });
    else this.club.complain();
  }
}

function otherClub(link) {
  const held = clubHere();
  if (held === null || held === link) return null;
  const kept = keepFor(held);
  return { address: `/c/${encodeURIComponent(held)}`, name: kept.get("name") ?? null, ours: kept.get("ours"), colour: kept.get("colour") ?? null };
}
