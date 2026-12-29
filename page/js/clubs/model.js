// The shelf of clubs, as the page of `/club` holds it: the clubs that anybody may join, the sheet of one of them, "Come along", and what she has asked for, typed or said. The asking is that of the shelf of
// books (`../shelf/model.js`), over other rows. What is said to the server and what comes back: `server/MESSAGES.md`, "The shelf of clubs". Nothing of it is kept anywhere.

import { mayGo } from "../languages.js";
import { Shelf } from "../shelf/model.js";
import { addressOf } from "../starting/invitation.js";
import { isSpokenIn } from "./ways.js";

const NOTHING_THERE = { clubs: [], examples: {}, asks: false };
const OF_THE_CLUBS = { ask_shelf: "ask_clubs" }; // the same question, put to the other shelf

export class Clubs extends Shelf {
  /** As of `Shelf`; `anew()`: the server is asked once more who she is. */
  constructor({ ask, anew, ...how }) {
    super({ ...how, ask: (t, more) => ask(OF_THE_CLUBS[t] ?? t, more) });
    // `stand`: what the server said last. `isComing`: "Come along" waits for its answer. `no`: why it leads nowhere: "gone", "day", "in_club", or "here" for whatever a second press may mend
    Object.assign(this, { anew, stand: NOTHING_THERE, isComing: false, no: null });
  }

  // From the server

  /** `visit.shelf`, or `clubs`: what stands there now. A club that has gone is no answer any more; its sheet stays until she leaves it, and one that stands there still says what is so now. */
  takes(stand) {
    this.stand = stand ?? NOTHING_THERE;
    if (this.one) this.one = this.bookOf(this.one.id) ?? this.one;
    this.found = this.found.map(({ book, why }) => ({ book: this.bookOf(book.id), why })).filter(({ book }) => book);
    if (this.phase === "found" && this.found.length === 0) this.toTheWhole();
    else this.draw();
  }

  /** `clubs_found`. */
  take({ q, how, clubs }) {
    super.take({ q, how, books: clubs });
  }

  // Reading the model

  /** Those in which her language is spoken, in the server's order; first those in which it is read. */
  get clubs() {
    const hers = ({ languages }) => languages.includes(this.language());
    const open = this.stand.clubs.filter(({ kind }) => isSpokenIn(kind, this.language()));
    return [...open.filter(hers), ...open.filter((club) => !hers(club))];
  }

  /** Whether the evening of the three stands over them. */
  get hasEvening() {
    return mayGo("evenings", this.language());
  }

  get told() {
    return { books: this.clubs, examples: this.stand.examples[this.language()] ?? [], asks: this.stand.asks && this.clubs.length > 0 };
  }

  /** Whether there is anything to be shown of it. Else the page has its older first screens, which are the evening's: where that does not speak her language the shelf stands there also with no club on it. */
  get isThere() {
    return this.one !== null || this.clubs.length > 0 || !this.hasEvening;
  }

  /** A page that is made anew now would lose her place, her words or what she waits for. */
  get isUsed() {
    return this.one !== null || this.phase !== "whole" || this.tops.whole > 0 || document.activeElement?.localName === "textarea";
  }

  // The sheet of one, and out of it

  show(id) {
    this.no = null;
    super.show(id);
  }

  /** Back to where she stood on the shelf. If she has turned out to be in a club already, there is no shelf for her. */
  leaveTheSheet() {
    const { no } = this;
    this.show(null);
    if (no === "in_club") this.anew();
  }

  /** She goes elsewhere on this page: nothing hears her, and nothing is looked for. */
  rest() {
    if (["hears", "looks"].includes(this.phase)) this.toTheWhole();
  }

  /** "Come along": only now is her page told where the club is. */
  async comeAlong() {
    const { one } = this;
    Object.assign(this, { isComing: true, no: null });
    this.draw();
    const { answer, why } = await this.ask("come_along", { club: one.id });
    this.isComing = false;
    if (this.one?.id !== one.id) return; // she has gone back meanwhile
    if (answer) return void location.assign(addressOf(answer.link));
    this.no = ["gone", "day", "in_club"].includes(why) ? why : "here";
    this.draw();
  }
}
