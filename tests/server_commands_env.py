"""What the programs are given as their environment when a test starts them: a LiveKit where nobody listens, and no real key."""

SECRET = "the-secret-of-livekit-that-no-log-may-hold"
KEY = "the-key-of-sarvam-that-no-log-may-hold"
ENV = {
    "LIVEKIT_URL": "ws://127.0.0.1:9",  # nobody listens there
    "LIVEKIT_API_KEY": "the-key-of-livekit",
    "LIVEKIT_API_SECRET": SECRET,
    "AGENT_NAME": "entry-test",
    "SARVAM_API_KEY": KEY,
}
