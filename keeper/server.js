// What the page asks of the server. Every answer that is no answer is one plain sentence, thrown as `Refused`.

export class Refused extends Error {}

const NO_ANSWER = "The app does not answer just now. Try again.";

async function told(answer) {
  const said = await answer.json().catch(() => null);
  if (answer.ok && said) return said;
  throw new Refused(said?.says ?? (answer.status === 404 ? "This is not here any more. Open the page anew by the keeper’s address." : NO_ANSWER));
}

async function ask(address, asked) {
  let answer;
  try {
    answer = await fetch(`/keeper/${address}`, asked);
  } catch {
    throw new Refused(NO_ANSWER);
  }
  return told(answer);
}

const post = (address, said) => ask(address, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(said) });

export const sayRights = (said) => post("rights", said);
export const scanOf = (name) => ask(`scan/${name}`);
export const jobOf = (name) => ask(`scan/${name}/job`);
export const letRead = (name, rupees, after) => post(`scan/${name}/read`, { rupees, after });
export const pictureOf = (name, page) => `/keeper/scan/${name}/page/${page}.webp`;

/** The file's own bytes as the body, and nothing of its name. `came(bytes)`: so many have gone. */
export function bring(file, row, came) {
  return new Promise((resolve, reject) => {
    const road = new XMLHttpRequest();
    road.open("POST", `/keeper/file?row=${encodeURIComponent(row)}`);
    road.setRequestHeader("Content-Type", "application/pdf");
    road.upload.addEventListener("progress", ({ loaded }) => came(loaded));
    road.addEventListener("load", () => told(new Response(road.responseText, { status: road.status })).then(resolve, reject));
    road.addEventListener("error", () => reject(new Refused(NO_ANSWER)));
    road.send(file);
  });
}
