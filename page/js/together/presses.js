// What the buttons of the evening do, beside those of `../presses.js`. What must happen in the tap itself (the microphone, the first sound) stands before any await.

import { leaveThem, PRESSES as OF_THE_CARDS } from "../cards/presses.js";
import { FROM_CLUB } from "../keep.js";
import { goOn, PRESSES as OF_A_CLUB } from "../presses.js";
import { PRESSES as OF_LEAVING } from "../leaving/presses.js";
import { PRESSES as OF_READING_LETTERS } from "../letters/read/presses.js";
import { PRESSES as OF_WRITING_ONE } from "../letters/write/presses.js";
import { PRESSES as OF_ITS_PAGE, goesToHerBook } from "./page_presses.js";
import { PRESSES as OF_THE_TALK } from "./talk/presses.js";

const OF_THE_EVENING = {
  /** In the language she reads in: one that she has only pressed for at the door is told first. */
  async cards(club) {
    const code = club.language;
    if (club.you.language !== code && !(await club.send("language", { code }))) return;
    OF_THE_CARDS.cards(club);
  },

  // The other places at the foot: her own book is on another page
  book: (club) => goesToHerBook(club, FROM_CLUB),
  club: leaveThem,

  // The way in
  /** Only on this page: the server hears of it with "This is me". */
  language: (club, code) => club.change({ chosen: code, trouble: false }),

  // The door of whoever is nobody here yet (door.js)
  it_was_me: ({ door }) => door.answer(true),
  i_am_new: ({ door }) => door.answer(false),
  i_am: ({ door }, id) => door.choose(Number(id)),
  to_names: ({ door }) => door.toTheNames(),
  another_figure: ({ door }) => door.another(),
  be: ({ door }) => door.comeIn(),
  to_the_club: ({ door }) => location.assign(door.other.address),
  back_to_clubs: () => location.assign("/club"),
  somebody_else({ door }) {
    door.somebodyElse();
    document.getElementById("name")?.focus(); // in the tap itself, or the phone's keyboard stays closed
  },

  async come_in(club) {
    club.wake();
    if (club.replaced && (!(await club.comeBack()) || club.you?.place !== "door")) return; // a newer page had taken this one's place
    const atTheEnd = club.place === "ended";
    const code = club.language;
    if (club.you?.language !== code && !(await club.send("language", { code }))) return;
    if (!(await club.send("come_in", club.isKnown ? {} : { name: club.name.trim() }, { then: { chosen: null } }))) return;
    club.kept.set("been", true);
    if (atTheEnd && !club.state.discussion && club.state.may_discuss) await OF_THE_TALK.discuss(club); // "Talk with the others"
  },

  read_alone: (club) => goesToHerBook(club, FROM_CLUB),

  // The night's end
  enough: (club) => OF_A_CLUB.leave(club),

  // A question
  /** Something else, under an answer. */
  speak: (club) => OF_A_CLUB.ask(club),

  /** Out of a question: the book stands still where it was. */
  back(club) {
    club.hush();
    if (club.you.place === "asking") return club.stopAsking();
    club.closeMic();
    club.change({ asking: null });
  },

  /** The phone said no: without a microphone the book goes on, or the room is as it was. */
  listen_only(club) {
    if (club.mic.purpose === "ask") return goOn(club);
    club.closeMic();
    club.draw();
  },
};

/** Where people write to each other nobody comes in: from a page that a newer one had replaced, writing is the press that brings this one back. */
const OF_THE_LETTERS = {
  ...OF_READING_LETTERS,
  ...OF_WRITING_ONE,
  async write(club, night) {
    if (club.replaced && !(await club.comeBack())) return;
    await OF_WRITING_ONE.write(club, night);
  },
};

export const PRESSES = { ...OF_A_CLUB, ...OF_THE_CARDS, ...OF_THE_EVENING, ...OF_ITS_PAGE, ...OF_THE_TALK, ...OF_THE_LETTERS, ...OF_LEAVING };
