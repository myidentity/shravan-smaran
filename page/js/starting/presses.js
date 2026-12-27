// What the presses and the fields of starting a club do. The page they stand on has the model as `page.starting`.

export const PRESSES = {
  step_back: ({ starting }) => starting.back(),
  way: ({ starting }, kind) => starting.change({ kind }),
  next: ({ starting }) => starting.change({ step: "people" }),

  another_figure: ({ starting }, whose) => starting.anotherFigure(whose),
  take_away: ({ starting }, k) => starting.takeAway(Number(k)),
  add_name: ({ starting }) => (starting.addName(), attend("friend-name")),
  add: ({ starting }) => (starting.add(), attend("friend-name")),
  our_name: ({ starting }) => (starting.change({ step: "our_name", ourName: starting.clubName }), attend("our-name")),
  name_done: ({ starting }) => starting.back(),

  when: ({ starting }) => starting.change({ step: "when" }),
  day: ({ starting }, days) => starting.onDay(Number(days)),
  earlier: ({ starting }) => starting.at(starting.chosen.half_hour - 1),
  later: ({ starting }) => starting.at(starting.chosen.half_hour + 1),
  hour_done: ({ starting }) => starting.back(),

  /** Without her own first name there is no invitation: the field is where the sentence points. */
  invite({ starting }) {
    const sent = starting.send();
    if (starting.notice === "name_first") attend("her-name");
    return sent;
  },
  anybody_finds: ({ starting }) => starting.change({ anybody: !starting.anybody }),
  start_the_club({ starting }) {
    const started = starting.start();
    if (starting.notice === "name_first") attend("her-name");
    return started;
  },
  copy: ({ starting }) => starting.copyIt(),
  to_our_club: ({ starting }) => starting.toOurClub(),
};

/** In the tap itself, or the phone's keyboard stays closed. */
function attend(id) {
  document.getElementById(id)?.focus();
}

// ---- the fields: what is typed belongs to the model, and a drawing never disturbs it

const FIELDS = {
  "her-name": [({ her }) => her.name, (starting, name) => starting.change({ her: { ...starting.her, name } })],
  "friend-name": [({ typed }) => typed, (starting, typed) => starting.change({ typed })],
  "our-name": [({ ourName }) => ourName ?? "", (starting, ourName) => starting.change({ ourName })],
  "what-for": [({ about }) => about, (starting, about) => starting.change({ about: about.replace(/\s*\n\s*/g, " ") })],
};
const TYPING = ["friend-name", "our-name"]; // here the keyboard's own key does what the main press beside the field shows

/** After each drawing. */
export function fillFields(app, starting) {
  for (const [id, [read]] of Object.entries(FIELDS)) {
    const field = app.querySelector(`#${id}`);
    if (field && field.value !== read(starting)) field.value = read(starting);
  }
  asHighAsItsWords(app.querySelector("#what-for"));
  const hours = app.querySelector(".the-hour");
  if (hours) hours.value = starting.chosen.half_hour;
}

/** For a browser that does not do it by itself (`field-sizing`). */
function asHighAsItsWords(field) {
  if (!field || CSS.supports("field-sizing", "content")) return;
  field.style.height = "auto";
  field.style.height = `${field.scrollHeight}px`;
}

/** Once, for the page. */
export function hearFields(app, starting) {
  app.addEventListener("input", ({ target }) => FIELDS[target.id]?.[1](starting, target.value));
  app.addEventListener("change", ({ target }) => target.matches(".the-hour") && starting.at(Number(target.value)));
  app.addEventListener("keydown", (event) => {
    if (event.key !== "Enter" || event.isComposing || !(event.target.id in FIELDS)) return;
    event.preventDefault();
    if (TYPING.includes(event.target.id)) app.querySelector(".typing .main:not([hidden])")?.click();
    else event.target.blur();
  });
}
