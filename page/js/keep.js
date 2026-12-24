// What this browser keeps for one club: the secret that says who it is, and whether it has been inside. Where the
// browser lets nothing be kept (a private window), it is held as long as the page is open.

export function keepFor(link) {
  const place = `club:${link}`;
  let held = read(place);
  return {
    get: (name) => held[name],
    set(name, value) {
      held = { ...held, [name]: value };
      try {
        localStorage.setItem(place, JSON.stringify(held));
      } catch {
        // Held in memory only: the page works until it is closed.
      }
    },
  };
}

function read(place) {
  try {
    return JSON.parse(localStorage.getItem(place)) ?? {};
  } catch {
    return {};
  }
}
