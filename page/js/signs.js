// The signs: strokes on a field of 24 by 24, drawn in the colour of the words beside them.

import { html } from "./html.js";

const MIC = "M12 3a3 3 0 0 1 3 3v5a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3zM5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21";
const DOOR = "M4 12h10.5M10.5 8l4 4-4 4";

const STROKES = {
  again: "M4 12a8 8 0 1 0 2.6-5.9M4 4.5v4h4",
  back: "M15 5l-7 7 7 7",
  clock: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v5.3l3.5 2",
  come_in: `M14 4h5v16h-5${DOOR}`,
  globe: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM3.3 9.5h17.4M3.3 14.5h17.4M12 3c-5.3 5-5.3 13 0 18M12 3c5.3 5 5.3 13 0 18",
  hand: "M7 13V6.5a1.5 1.5 0 0 1 3 0V11V4.5a1.5 1.5 0 0 1 3 0V11V5.5a1.5 1.5 0 0 1 3 0V12V8a1.5 1.5 0 0 1 3 0v6a7 7 0 0 1-13 3.6l-2.4-4a1.6 1.6 0 0 1 2.7-1.7L7 13",
  hourglass:
    "M6 3.5h12M6 20.5h12M7.5 3.5v3.3c0 2.3 4.5 3.7 4.5 5.2s-4.5 2.9-4.5 5.2v3.3M16.5 3.5v3.3c0 2.3-4.5 3.7-4.5 5.2s4.5 2.9 4.5 5.2v3.3",
  leave: "M10 4H5v16h5M9.5 12H20M16 8l4 4-4 4",
  mic: MIC,
  mic_off:
    "M9 9v2a3 3 0 0 0 5 2.2M15 10V6a3 3 0 0 0-5.7-1.3M5.5 11a6.5 6.5 0 0 0 10.5 5.1M18.5 11a6.5 6.5 0 0 1-.6 2.7M12 17.5V21M4 3.5l16 17",
  next: "M5 12h13M13 7l5 5-5 5",
  not_recorded: "M4 9.5v5h3.5l4.5 4v-13l-4.5 4zM16 9.5l5 5M21 9.5l-5 5",
  page_menu: "M5 4h14v9H5zM5 17h14M5 20.5h9",
  pause: "M8.5 5v14M15.5 5v14",
  play: "M8 5.5v13l11-6.5z",
  pointing: "M9 11.5V4.2a1.8 1.8 0 0 1 3.6 0V10V8.8a1.7 1.7 0 0 1 3.4 0V10.4V9.8a1.7 1.7 0 0 1 3.4 0v1.6a1.6 1.6 0 0 1 3.1.6v3a7 7 0 0 1-7 7h-1.8a7 7 0 0 1-5-2.1L3.6 15.7a1.7 1.7 0 0 1 2.5-2.4L9 15.5V11.5",
  sliders:
    "M4 7h9M17 7h3M4 17h3M11 17h9M15 9.2a2.2 2.2 0 1 0 0-4.4 2.2 2.2 0 0 0 0 4.4zM9 19.2a2.2 2.2 0 1 0 0-4.4 2.2 2.2 0 0 0 0 4.4z",
  speaker: "M4 9.5v5h3.5l4.5 4v-13l-4.5 4zM15.5 9.5a3.5 3.5 0 0 1 0 5M18 7a7 7 0 0 1 0 10",
  tick: "M5 12.5l4.5 4.5L19 7.5",
};

export function sign(name, size, weight = 2.2) {
  return html`<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    stroke-width="${weight}" stroke-linecap="round" stroke-linejoin="round"><path d="${STROKES[name]}" /></svg>`;
}

/** Bars of a voice, each with its height. They move while somebody speaks. */
export const wave = (heights, extra = "") =>
  html`<span class="wave ${extra}" aria-hidden="true">${heights.map((high) => html`<i style="--high:${high}px"></i>`)}</span>`;
