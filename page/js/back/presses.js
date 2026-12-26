// What she presses on the first screen of whoever has finished the night. "Once more" is `restart` and "And then?" `go_on`, as everywhere (`../alone/presses.js`).

export const PRESSES = {
  suits: (reader, which) => (reader.hour.press(which), reader.draw()),
};
