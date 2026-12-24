// LiveKit's page library: which one, from where, and the hash it must have.

const ADDRESS = "https://cdn.jsdelivr.net/npm/livekit-client@2.26.3/dist/livekit-client.umd.min.js";
const HASH = "sha384-aX65yraO8QS/oFwfZYrwxwYQNOd5fnZLlEeTht+DzWet1pPZsczbP7Ha9FaRWYnY";

let coming = null;

/** Fetched when a call is first needed. After a failure the next call tries again. */
export function library() {
  coming ??= fetchIt().catch((problem) => {
    coming = null;
    throw problem;
  });
  return coming;
}

function fetchIt() {
  return new Promise((resolve, reject) => {
    const script = document.createElement("script");
    Object.assign(script, { src: ADDRESS, integrity: HASH, crossOrigin: "anonymous", async: true });
    script.onload = () => resolve(window.LivekitClient);
    script.onerror = () => {
      script.remove();
      reject(new Error("the call's library did not come"));
    };
    document.head.append(script);
  });
}
