# Washie's song (the user, 2026-12-14)

"Washie, washie, happy, happy!" as the crewman sang it on the real ship, sung by the user from memory (one take, 5.8 s; **the recording is theirs and stays in the
git-ignored `reference/audio/washie-user.m4a`**). Measured: all but one note (about 215 Hz, the A under middle C), a push of two or three semitones up on the second "wa"
and the second "ha", the last syllable of each half held (0.4 s), the halves 1.1 and 1.2 s long with 0.6 s of breath between (0.3 in the game).

`make.py` (needs `imageio_ffmpeg`, for its `rubberband`) makes three tries of it, each alone, as a duet, louder and quicker, and hummed in her head:

| Try | What | |
|---|---|---|
| 11BS | as it was sung | |
| **11BT** | its pitch up 1.17 times and the mouth 1.07: a younger, brighter man | **the game's**: `assets/sound/washie-alone.mp3`, `-duet`, `-loud`, `-head` |
| 11BU | a hum following its pitch and swells | |

Her part in the duet is the same recording at a woman's pitch (1.62 times, the mouth 1.17).

**Turned down before it** (all heard by the user; none kept): a voice made in code with the words half heard (11BM; "They don't sound well, now when I'm playing"), a generated
singer (11BN, 11BO), and a made-up tune hummed, whistled or plucked (11BP, 11BQ, 11BR: "Neither works"). They leapt about where he sang nearly on one note.

Played by `sfx.washie` (src/sfx.js, `WASHIE_TAKES`) from `src/world/washie.js` and the ship scene's idles.
