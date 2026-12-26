// The covers of the books that were written in English: what each shows is something one sees in it. On 84 by 112; `covers.js` says what a row holds.

import { dots } from "../alone/parts.js";

const NIGHT = "#2B1033", PLUM = "#45184F", CREAM = "#FFF8EC", SUN = "#FFC94D";

/** From the street one sees his shadow on the lit blind. */
const shadow = () => `<path d="M-20 91h124v44H-20z" fill="#1D2433"/><path d="M10 49h64v42H10z" fill="#2B3446"/><path d="M14 52h56v37H14z" fill="${SUN}"/><path d="M14 52h56v5H14z" fill="#F2A51F"/><path d="M6 88h72v4.500H6z" fill="${CREAM}"/>
  <g transform="translate(5 14) scale(.86)"><path d="M18 86c1-6 8-9 18-10v-6c-5-3-7-8-6-14 2-8 20-8 23 0l1 4 4 6-4 1.500c0 5-1 7-5 7h-3v2c10 1 17 4 18 9.500z" fill="${NIGHT}"/><path d="M26 61c0-12 24-14 30-1l5 2.500-7 1H33l-9 1z" fill="${NIGHT}"/><path d="M29 60c-3 3-4 7-2 9l5-3z" fill="${NIGHT}"/>
  <path d="M53 71.500 60 74" stroke="${NIGHT}" stroke-width="1.800" stroke-linecap="round"/><path d="M59 70.500h6v4c0 3.500-6 3.500-6 0z" fill="${NIGHT}"/><path d="M62 67c-2-3 2-4 0-7" stroke="${CREAM}" stroke-width="1.700" fill="none" stroke-linecap="round"/></g>`;

/** The white rabbit looks at his watch: he is late. */
const rabbit = () => `<path d="M-20 91c30-4 90-4 124 0v44H-20z" fill="${NIGHT}"/><g transform="translate(6.500 15) scale(.83)"><path d="M42 62c-5-8-6-19-2-25 6 3 9 14 8 24zM52 61c0-10 4-20 11-23 4 7 1 18-6 25z" fill="${CREAM}"/><path d="M43.500 58c-3-6-4-12-2-16 3 3 4.500 9 4 15zM54 58c1-7 3-12 7-15 1 5-1 11-4 16z" fill="#F9A8B8"/>
  <path d="M26 98c-1-13 6-20 16-21h14c10 1 16 8 15 21z" fill="#CC2B56"/><path d="M42 77l7 13 7-13z" fill="${CREAM}"/><path d="M41 77l8 4 8-4 1 7-9-3-9 3z" fill="#17777C"/><path d="M36 67c0-9 7-12 14-12s13 4 13 12-6 13-13 13-14-5-14-13z" fill="${CREAM}"/>
  <g fill="${NIGHT}">${dots([[45, 65], [55, 65]], 1.9)}</g><path d="M48 70h4l-2 2.500z" fill="#E0456B"/><path d="M50 72.500v2.500M39 71l-6-1M39 73.500l-5 1.500M61 71l6-1M61 73.500l5 1.500" stroke="${NIGHT}" stroke-width="1" stroke-linecap="round"/>
  <path d="M37 91c-5 0-8-2-11-5" stroke="#A31D42" stroke-width="7.500" fill="none" stroke-linecap="round"/><circle cx="25" cy="85" r="4.200" fill="${CREAM}"/><path d="M49 90c-10 8-22 8-29-4" stroke="${SUN}" stroke-width="1.400" fill="none"/><circle cx="19" cy="76" r="10.500" fill="${SUN}"/><circle cx="19" cy="76" r="7.800" fill="${CREAM}"/><rect x="17" y="61.500" width="4" height="4.500" rx="1.500" fill="${SUN}"/><path d="M19 71v5l3.500 2" stroke="${NIGHT}" stroke-width="1.700" fill="none" stroke-linecap="round"/></g>`;

/** His hat and her bonnet, side by side on a table, not quite looking at each other. */
const hats = () => `<path d="M-20 90h124v45H-20z" fill="${PLUM}"/><path d="M-20 90h124v3H-20z" fill="#8F2F5C"/>
  <path d="M11 85c0-14-2-24-3-32 6-4 24-4 30 0-1 8-3 18-3 32z" fill="${NIGHT}"/><path d="M10.500 75h25l-.500 8h-24z" fill="#CC2B56"/><path d="M1 85c4-3 40-3 44 0 1 4-4 6-22 6S0 89 1 85z" fill="${NIGHT}"/><path d="M14 57c0 8 1 12 1 16" stroke="#6C2F7C" stroke-width="2" fill="none" stroke-linecap="round"/>
  <path d="M56 57c14-5 27 3 27 17 0 9-6 14-14 14H56z" fill="#EFD9A9"/><path d="M61 63c9-2 16 3 16 12M61 69c5-1 10 2 10 8" stroke="#C99A4E" stroke-width="1.600" fill="none" stroke-linecap="round"/><path d="M59 56c-9-7-15-6-15-2 0 3 2 5 2 9 0 7-3 13-1 20 2 8 10 9 14 5z" fill="${CREAM}"/>
  <path d="M55 54.500c6 9 6 24 1 35h6c4-12 4-24-1-34z" fill="#17777C"/><g fill="#CC2B56">${dots([[66, 57, 4], [71.500, 60, 4], [65.500, 63, 3.600]])}</g><circle cx="67.700" cy="60" r="2.200" fill="${SUN}"/><path d="M57 88c-2 4 2 6-1 9M60 88c3 2 3 5 6 7" stroke="#17777C" stroke-width="3" fill="none" stroke-linecap="round"/>`;

/** The machine stands still, and over it the moon goes through its month. */
const machine = () => {
  const moon = (x, y, shadow) => `<circle cx="${x}" cy="${y}" r="5" fill="${CREAM}"/>${shadow ? `<circle cx="${x + shadow}" cy="${y}" r="5" fill="#372055"/>` : ""}`;
  return `<path d="M-20 91c30-4 90-4 124 0v44H-20z" fill="#150721"/>${moon(8, 60, 2.2)}${moon(20, 51, 4.5)}${moon(35, 47.500, 0)}${moon(50, 48, -4.5)}${moon(76, 51, -2.2)}
    <circle cx="60" cy="72" r="17" fill="#E08E12"/><circle cx="60" cy="72" r="12.500" fill="${SUN}"/><g stroke="#E08E12" stroke-width="1.800">${[0, 45, 90, 135].map((turn) => `<path d="M48 72h24" transform="rotate(${turn} 60 72)"/>`).join("")}</g><circle cx="60" cy="72" r="3.500" fill="#CC2B56"/>
    <path d="M6 84c-1 6 3 8 8 8h58c5 0 7-2 8-5" stroke="${SUN}" stroke-width="3.400" fill="none" stroke-linecap="round"/><path d="M20 91V80M46 91V80" stroke="#E08E12" stroke-width="3"/><path d="M18 80h30" stroke="${SUN}" stroke-width="3.400" stroke-linecap="round"/>
    <path d="M28 78c-1-4 2-6 6-6h8c2-6 3-11 6-12 4 1 3 8 1 18z" fill="#CC2B56"/><path d="M20 80 15 63" stroke="#8FD6D0" stroke-width="2.600" stroke-linecap="round"/><path d="M26 80V67" stroke="#8FD6D0" stroke-width="2.600" stroke-linecap="round"/><g fill="${CREAM}">${dots([[15, 62], [26, 66]], 2.8)}</g>`;
};

export const ENGLAND = {
  sherlock_holmes: { ground: "#4C5A75", drawn: shadow() },
  alice: { ground: "#6C2F7C", drawn: rabbit() },
  pride_and_prejudice: { ground: "#F9A8B8", ink: NIGHT, drawn: hats() },
  time_machine: { ground: "#372055", drawn: machine() },
};
