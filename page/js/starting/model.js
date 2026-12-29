// Starting a club on this page: what has been chosen so far, and the one press that makes it. Nothing of it is anywhere else before that press, and Back keeps all of it; a page
// that is loaded anew begins anew. `server/MESSAGES.md`, "Starting a club, and coming in".

import { isSpokenIn, WAYS } from "../clubs/ways.js";
import { keepFor, useClub } from "../keep.js";
import { asHour, comingSunday, fitting, halfHours, today } from "./days.js";
import { addressOf, copy, invite } from "./invitation.js";

export const MOST = 11; // friends: a club holds twelve
const FIGURES = 12;
const OF_THE_GUARD = { words: "cannot_stand", wait: "one_moment", day: "all_today" }; // of a club that anybody may find
const BACK = { how: null, people: "how", name: "people", our_name: "people", when: "people" };

export class Starting {
  /** `line`: the page's line to the server, with `ask`; `draw`: draws the page; `language`: gives the code of the language it is in. `say`, its words, is given anew at each
   * drawing. */
  constructor({ line, draw, language }) {
    Object.assign(this, { line, draw, language, say: null });
    this.visit = null; // what the server says of today, and when it said so
    this.step = null; // which screen; null: none of these
    this.kind = "together";
    this.ourName = null; // null: the one that the page proposes
    this.her = { name: "", colour: 0 };
    this.friends = []; // {name, colour}, in the order in which they were added
    this.typed = ""; // the name that is being added
    this.typedColour = 1;
    this.anybody = false; // whether anybody may find it: then no name waits in it, and the friends are kept here for when she turns it off again
    this.about = ""; // what such a club is for
    this.chosen = null; // {weekday, half_hour}: a day keeps its name also when a page stays open over midnight
    this.notice = null; // the key of a sentence
    this.wrong = null; // "name", "about" or "her", her own first name: of which of them that sentence is
    this.busy = false;
    this.link = null; // of the club, once it is made
    this.copied = null; // whether the letter was copied; null: not tried
  }

  // From the server

  /** `visit`: the message. It comes again when the line was lost. */
  takes(visit) {
    this.visit = { ...visit, came: Date.now() };
  }

  /** Whether "Start a club of your own" leads anywhere for her. */
  get canStart() {
    return Boolean(this.visit?.clubs && !this.visit.club && this.ways.length > 0);
  }

  // Reading it

  /** In which ways a club of hers can read: one in which her language is not spoken is no choice. */
  get ways() {
    return WAYS.filter((way) => isSpokenIn(way, this.language()));
  }

  get now() {
    return this.visit?.india ? today(this.visit.india, Date.now() - this.visit.came) : null;
  }

  get clubName() {
    return (this.ourName ?? "").trim() || this.say.starting("sunday_readers");
  }

  /** The day and the hour, as the server wants them: so many days from today. */
  get meets() {
    const { weekday, half_hour } = this.chosen;
    return { days: (weekday - this.now.weekday + 7) % 7, half_hour };
  }

  /** The hour in the words of `../together/hour.js`. */
  get hour() {
    return asHour(this.now, this.meets);
  }

  get halfHours() {
    return halfHours(this.now, this.meets.days);
  }

  get invitation() {
    return { say: this.say, name: this.her.name.trim(), club: this.clubName, link: this.link };
  }

  /** The next figure after this one that nobody has. `of`: whose it is now; theirs does not count. */
  nextFree(after, of = null) {
    const taken = new Set([this.her, ...this.friends].filter((one) => one !== of).map(({ colour }) => colour));
    for (let k = 1; k <= FIGURES; k++) if (!taken.has((after + k) % FIGURES)) return (after + k) % FIGURES;
    return after;
  }

  // What she presses

  change(some) {
    Object.assign(this, { notice: null, wrong: null }, some);
    this.draw();
  }

  open() {
    this.chosen ??= this.asChosen(comingSunday(this.now));
    this.change({ step: "how", kind: this.ways.includes(this.kind) ? this.kind : this.ways[0] });
  }

  back() {
    this.change({ step: BACK[this.step] ?? null });
  }

  addName() {
    this.change({ step: "name", typedColour: this.isFree(this.typedColour) ? this.typedColour : this.nextFree(this.typedColour) });
  }

  isFree = (colour) => ![this.her, ...this.friends].some((one) => one.colour === colour);

  /** "Add": the field is empty for the next one, and the keyboard stays. */
  add() {
    const name = this.typed.trim();
    if (!name || this.friends.length >= MOST) return;
    this.friends = [...this.friends, { name, colour: this.typedColour }];
    this.change({ typed: "", typedColour: this.nextFree(this.typedColour), step: this.friends.length < MOST ? "name" : "people" });
  }

  takeAway(k) {
    this.change({ friends: this.friends.filter((_, n) => n !== k) });
  }

  /** `whose`: "her", "typed", or the place of a friend. */
  anotherFigure(whose) {
    if (whose === "typed") return this.change({ typedColour: this.nextFree(this.typedColour) });
    if (whose === "her") return this.change({ her: { ...this.her, colour: this.nextFree(this.her.colour, this.her) } });
    this.change({ friends: this.friends.map((one, k) => (k === Number(whose) ? { ...one, colour: this.nextFree(one.colour, one) } : one)) });
  }

  asChosen = ({ days, half_hour }) => ({ weekday: (this.now.weekday + days) % 7, half_hour });

  onDay(days) {
    this.change({ chosen: this.asChosen(fitting(this.now, { ...this.meets, days })) });
  }

  at(half_hour) {
    if (this.halfHours.includes(half_hour)) this.change({ chosen: { ...this.chosen, half_hour } });
  }

  // The one press that makes it

  /** "Send the invitation": the club is made, and in the same breath the phone's own way of sending opens. The letter stands behind it, for a phone that has none or refuses it,
   * and for one that never says what became of it. */
  async send() {
    if (this.busy || !(await this.make())) return;
    this.change({ step: "letter" });
    if ((await invite(this.invitation)) === "sent") this.toOurClub();
  }

  /** "Start the club": anybody may find it, so nothing has to be sent. Its page is next, and the invitation can be sent from there. */
  async start() {
    if (!this.busy && (await this.make())) this.toOurClub();
  }

  /** Says whether it is there. With a link it is made, also when the answer behind it was lost. */
  async make() {
    if (!this.her.name.trim()) return this.change({ notice: "name_first" }), false;
    this.change({ busy: true });
    const { why, which } = this.link ? {} : await this.line.ask("start_club", this.wanted());
    this.busy = false;
    if (!this.link) return this.change({ notice: this.reason(why), wrong: which }), false;
    this.keep();
    return true;
  }

  wanted() {
    return {
      code: this.language(),
      kind: this.kind,
      name: this.clubName,
      her: { name: this.her.name.trim(), colour: this.her.colour },
      friends: this.anybody ? [] : this.friends,
      hour: this.kind === "letters" ? null : this.meets, // who write to each other never meet
      ...(this.anybody && { open: true, about: this.about.trim() }),
    };
  }

  reason(why) {
    if (why === "name") return "name_first";
    if (why in OF_THE_GUARD) return OF_THE_GUARD[why];
    return ["clubs", "hour", "in_club"].includes(why) ? `why.${why}` : "did_not_work";
  }

  /** She is one person here and at her own book: her browser's secret is the one of `/`. It opens the club's page too. */
  keep() {
    const kept = keepFor(this.link);
    kept.set("secret", keepFor("/").get("secret"));
    kept.set("name", this.clubName);
    kept.set("colour", this.her.colour);
    useClub(this.link);
  }

  async copyIt() {
    this.change({ copied: await copy(this.invitation) });
  }

  toOurClub() {
    location.assign(addressOf(this.link));
  }
}
