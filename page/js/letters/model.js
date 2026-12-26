// What the people of a club wrote to each other, as this page knows it: the server's last word of it (`letters` in server/MESSAGES.md), and the letter she
// is writing. The screens are in `read/` and `write/`.

export const MOST = 500; // letters of one letter, counted as the server counts them: code points
const NEARLY = 430; // from so many on she sees how much still fits
const newNumber = () => crypto.getRandomValues(new Uint32Array(2)).reduce((whole, part) => whole * 2 ** 21 + (part & 0x1fffff), 0);

/** How long a letter is, as the server counts: an emoji is one or more, never two for one sign of its own. */
export const lengthOf = (text) => [...text].length;

const signs = globalThis.Intl?.Segmenter && new Intl.Segmenter();

/** What stands in the field after she has typed or pasted: when it is too much, what has just come in before the caret is cut, never what stood there already, and no
 * emoji of several code points is cut in two. `before`: what stood there. */
export function fitted(before, text, caret) {
  const over = lengthOf(text) - MOST;
  if (over <= 0) return { text, caret };
  const typed = text.slice(0, caret);
  let end = [...typed].slice(0, -over).join("").length;
  let old = 0;
  while (old < end && before[old] === typed[old]) old++;
  end = Math.max(old, signs?.segment(typed).containing(end)?.index ?? end);
  return { text: text.slice(0, end) + text.slice(caret), caret: end };
}

export class Letters {
  constructor(club) {
    this.club = club;
    this.told = null; // the last `letters`, whole; null: she has not opened them, or they are shut
    this.night = null; // the night whose letters are open on this page
    this.about = 1; // the night after which she writes
    this.fields = {}; // {night: {draft, typed}}: what she writes after one night never stands under another
    this.why = null; // why the last "Send" did not send: "day", "nothing", "long", "not_finished", or "lost" where no answer came
    this.sending = false;
    this.asked = null; // the number of her own letter of which she is asked whether she takes it back
  }

  /** `draft`: what stands in the field; `typed`: the number of the letter that is being sent, for the same press again carries the same. */
  get field() {
    return (this.fields[this.about] ??= { draft: "", typed: null });
  }

  get draft() {
    return this.field.draft;
  }

  /** The server's `letters`. */
  take(message) {
    if (this.night !== message.night) return; // she has shut them meanwhile
    this.told = message;
    if (this.why === "day" && message.today.left > 0) this.why = null; // another day has begun
    if (this.asked !== null && !message.letters.some(({ number, you }) => you && number === this.asked)) this.asked = null;
    this.club.draw();
  }

  /** Whether one more letter fits today, as far as the server has said. */
  get mayWrite() {
    return (this.told?.today.left ?? 1) > 0;
  }

  /** Whether there is something in the field that could be sent now. */
  get canSend() {
    return !this.sending && this.mayWrite && this.why !== "day" && this.draft.trim() !== "";
  }

  get isNearlyFull() {
    return lengthOf(this.draft) >= NEARLY;
  }

  /** How much of a letter's room the field has used, from 0 to 1. */
  get full() {
    return Math.min(1, lengthOf(this.draft) / MOST);
  }

  /** Opens the letters of a night: the server tells them from now on. False if it does not. */
  async show(night) {
    this.night = night;
    const { answer } = await this.club.connection.ask("letters", { night });
    if (!answer) Object.assign(this, { night: null, told: null });
    this.club.draw();
    return answer;
  }

  shut() {
    if (this.night !== null) this.club.connection.tell("letters_shut");
    Object.assign(this, { night: null, told: null, asked: null });
  }

  /** What she types; while a letter is being sent the field takes nothing. The page is drawn anew only when something beside the field is another thing now. */
  write(text) {
    if (this.sending) return;
    const before = this.beside;
    const draft = [...text].slice(0, MOST).join("");
    if (draft !== this.draft) this.field.typed = null; // other words are another letter: the number of one whose answer was lost stays with those words
    this.field.draft = draft;
    this.why = this.why === "day" ? "day" : null; // the day stays over
    if (this.beside !== before) this.club.draw();
  }

  /** What the screen shows of the draft beside its words. */
  get beside() {
    return `${this.canSend} ${this.why} ${this.isNearlyFull && this.full}`;
  }

  /** "Send". True: it is sent, and the field is empty. Else her words stay, and `why` says why; after no answer the next press carries the same number. */
  async send(night) {
    if (!this.canSend) return false;
    const { field } = this; // she may go on to another night before the answer is there
    field.typed ??= newNumber();
    Object.assign(this, { sending: true, why: null });
    this.club.draw();
    const { answer, why } = await this.club.connection.ask("send_letter", { night, typed: field.typed, words: field.draft });
    this.sending = false;
    if (answer) Object.assign(field, { draft: "", typed: null });
    else this.why = why ?? "lost";
    if (!answer && why) field.typed = null; // refused: what she sends next is another letter
    this.club.draw();
    return answer;
  }

  /** "Take it back", after the one question. */
  async takeBack(number) {
    const { answer } = await this.club.connection.ask("take_back", { letter: number });
    this.asked = null;
    this.club.draw();
    return answer;
  }
}
