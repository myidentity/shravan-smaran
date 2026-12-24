// The club's room: who is here, who can be heard; the count before the story; what the phone asks and what it refused.

import { html } from "../html.js";
import { cover, hem } from "../pictures.js";
import { sign } from "../signs.js";
import { button, face, foot, nameOf } from "./parts.js";

const MOST = 4;

const leave = (club, say) => button(club, { press: "leave", icon: "leave", kind: "small", word: say("leave") });

const head = (club, say, sentence) => html`<header class="head"><div class="bar">${leave(club, say)}</div>
  <h1>${sentence}</h1></header>${hem()}`;

export function room(club, say) {
  const { state, you, hour } = club;
  const here = state.people.filter((person) => person.place === "room");
  const alone = state.people.length === 0;
  const comeLater = alone && !you.inviter && hour;
  const open = club.mic.state === "open";
  return html`<main class="screen room">
    ${head(club, say, state.club.name)}
    <div class="inside">
      ${tiles(club, say, here)}
      <div class="beside">${cover(say("book"), say("label.book"), "low")}
        ${comeLater ? html`<p class="when" data-key="when">${say("come_tonight", { hour })}</p>` : start(club, say, hour)}</div>
    </div>
    ${foot(club, say, open
      ? button(club, { press: "stop_talking", icon: "mic_off", word: say("stop"), kind: "go" })
      : button(club, { press: "talk", icon: "mic", word: say("talk"), kind: "go" }))}
  </main>`;
}

const start = (club, say, hour) => html`<div class="facts" data-key="start">
  <p class="fact">${hour && html`<span class="sign">${sign("clock", 28)}</span><span>${say("tonight", { hour })}</span>`}</p>
  ${button(club, { press: "start", icon: "play", word: say("start_story") })}</div>`;

// The inviter first, she herself last. Who invites keeps a place in a broken line while they are not here.
function tiles(club, say, here) {
  const { you, state } = club;
  const { inviter } = state.club;
  const missing = !you.inviter && !here.some((person) => person.inviter);
  const others = [...here].sort((a, b) => b.inviter - a.inviter || a.id - b.id);
  const all = [
    ...(missing ? [notHere(club, say, inviter)] : []),
    ...(you.inviter && here.length === 0 ? [emptyPlace(say)] : []),
    ...others.map((person) => other(club, say, person)),
  ].slice(0, MOST - 1);
  const shown = [...all, herself(club, say)];
  return html`<ul class="people ${shown.length > 2 && "many"}">${shown}</ul>`;
}

const badge = (icon) => html`<span class="badge">${sign(icon, 25, 2.6)}</span>`;

const person = (key, look, label, circle, word) => html`<li class="person ${look}" data-key="${key}" aria-label="${label}">
  ${circle}<p aria-hidden="true">${word}</p></li>`;

function other(club, say, someone) {
  const name = nameOf(someone, say);
  const { mic = false, speaking = false } = club.call.people.get(`p-${someone.id}`) ?? {};
  const look = speaking ? "speaking" : mic ? "on" : "off";
  const label = say(`label.${speaking ? "speaking" : mic ? "mic_on" : "mic_off"}`, { name });
  return person(someone.id, look, label, circle(someone, say, badge(mic ? "mic" : "mic_off")), name);
}

function herself(club, say) {
  const { you, call } = club;
  const on = club.mic.state === "open";
  const heard = on && call.speech.published && call.people.size > 0;
  const hears = call.people.size === 1 && club.state.people.find((one) => call.people.has(`p-${one.id}`));
  const label = !on ? say("label.your_mic_off")
    : heard && hears ? say("label.your_mic_on", { name: nameOf(hears, say) })
    : say("label.your_mic_on_alone");
  const look = !on ? "off" : heard && call.speaking ? "speaking" : "on";
  return person("herself", look, label, circle(you, say, badge(on ? "mic" : "mic_off")), say("you"));
}

const circle = (someone, say, sticker) => html`<span class="round">${face(someone, say, 96)}${sticker}</span>`;

const broken = (letter, sticker) => html`<span class="round"><span class="face" style="--wide:96px">${letter}</span>${sticker}</span>`;

const emptyPlace = (say) => person("empty", "away", say("label.empty_place"), broken("", badge("clock")), "");

function notHere(club, say, inviter) {
  const name = nameOf(inviter, say);
  const reads = club.state.people.find((one) => one.inviter);
  const label = reads ? say(reads.place === "paused" ? "label.place_paused" : "label.place", { name, n: reads.line })
    : say("label.not_come", { name });
  return person("inviter", "away", label, broken([...name][0].toLocaleUpperCase(), badge("clock")), name);
}

export function count(club, say) {
  const { state, you } = club;
  const { by } = state.count;
  const left = Math.min(5, Math.max(1, Math.ceil(club.left(state.count.left_ms) / 1000)));
  const starter = state.people.find((one) => one.id === by);
  const sentence = by === you.id ? say("starting_you") : say("starting", { name: starter ? nameOf(starter, say) : say("guest") });
  const here = state.people.filter((one) => one.place === "room").sort((a, b) => b.inviter - a.inviter || a.id - b.id);
  return html`<main class="screen count">
    ${head(club, say, sentence)}
    <div class="middle">
      <div class="numbers"><span aria-hidden="true">${left < 5 && left + 1}</span>
        <strong role="timer" aria-live="assertive">${left}</strong><span aria-hidden="true">${left > 1 && left - 1}</span></div>
      <ul class="row" aria-hidden="true">${[...here.slice(0, MOST - 1), you].map((one) => html`<li>${face(one, say, 48)}
        <p>${one === you ? say("you") : nameOf(one, say)}</p></li>`)}</ul>
    </div>
    ${foot(club, say, button(club, { press: "wait", icon: "hand", word: say("wait"), kind: "go" }))}
  </main>`;
}
