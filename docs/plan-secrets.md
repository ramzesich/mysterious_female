# The secrets: what is left to refine (the user, 2026-12-05)

**When:** after the win screen and the game's ending mechanics and logic are done (the user: "We'll do those when we're
done with the ending screen and the game ending mechanics/logics").

**Where the list comes from:** `docs/secrets-review.md` (every thing that was, or had been called, a secret, with a link
to each and the way there). The numbers below are its rows; the user marked each one.

**Already done the same day** (the user: "All the fixes, the cleanup, the numbers' update ... The document updates"):
the eighteen secrets go through one function, `world.secretFound(id)` (the chime the first time, recorded, written),
`SECRETS` in `src/config.js` is those eighteen and the win screen counts them; the not-secrets lost their chime, their
record and their `sec_` ids (the ice swan's E and the dryer's E are gone, the stall's humming is a hum); GAME_DESIGN.md
§6.1.11 lists them. What is below is only what the user marked for refinement, with the user's notes.

## To refine

| # | What | The user's note |
|---|---|---|
| 3 | The spotlight (deck 6, centre stage) | Standing still 3 s -> 1 s; its place should change. **Done 2026-12-05**: the spot where the user stood in their screenshot (248.95 m), 1 s, the spotlight on it from the bar's 4th lantern; the stage manager 20 px forward, the two dancers gone after near-catch 3, done out of her view (`stage_clear`) |
| 8 | The court (deck 12) | The animation; the basket and the ball's layering. **Done 2026-12-05**: her own clip, `court-shot` (she picks the ball up and makes a two-handed set shot; the ball hers until her hands open, then the game's from there); the ball in front of the board, cut at the ring's top as it sits on it (the user: "layered between the ring and the shooter's square"), behind the ring and the net through them; the spark gone (the user); it hops back toward her and rolls to her toes, turning the way it rolls; the hoop's player keeps her ball while it is in the air |
| 9 | The telescope (the funnel's top) | Which way it points, and what she looks at (plan-the-rest row T). **Done 2026-12-05**: a telescope of its own behind the railing, aimed aft and down (generated, the user's try 2); E only standing at its eyepiece (as at her mirror); she bends to it (`scope-look`), the round view opens where it points and swings to the Great Outdoors' soft-serve machine, where her husband overfills a big bowl, takes a spoonful, eats, smiles and walks off aft (his clips `bowl-fill`, `bowl-eat`, `bowl-walk`; the bowl darkened, the moustache out of the smile and the cells touched up by the user, `at-machine-by-hand.png`); the chime at his smile; she straightens up and shrugs. After the ending the machine alone |
| 10 | The piano (deck 12, the Spinnaker) | The animation. **Done 2026-12-05**: the piano made again in strict side view (the user's try 1 of four, generated at the game's size with Magnum's piano as its style, in its own colours; a first round of three redraws turned down), its keys' end 8 px in front of where she plays; her own clip at it, made at this piano (try 1 of two, the stray skin and the pink on her arms mended: the user's word), from her stand back to it; while her hands are at the keys one frame a note, each note on its strike (the user: "this doesn't match the music"), about 4.8 s (`tools/build_piano_play.py`, `assets/source/ship/spinnaker-piano/`) |
| 11 | The slide (deck 12, the kids' pool) | The animation. **Done 2026-12-05**: E at its ladder, she steps to its foot, climbs it (her own clip made on the slide's picture, her legs behind its rails and chute, hands and upper body in front: the user's circles), sits a beat at the top (her seat the user's pick) and rides down leaning with the chute, gathering speed, 0.6 s (`tools/build_slide_ride.py`, `assets/source/her/slide-ride/`); off its foot her last frame flies on into the water, where the game's own entry takes her (her swim with the badge, "Brrrr!" and out without, as before) |
| 12 | The captain's door (deck 9) | She faces the screen and shrugs after no response. **Done 2026-12-05**: her three knocks with her back to us as before, a silent wait (0.9 s), then she turns to us and does her usual shrug (`shrug()`), free as it plays; the "…" popup gone (the user's choice) |
| 14 | The chess set (deck 11) | The user rethinks how it works and looks. **Done 2026-12-05**: the board one row of eight squares as a real board's (20 px each, 160 px in all, centred where it stood), the pergola's middle blue post gone; six generated pieces (the user's try 1 of four, in their own colours), whites on squares 1, 2, 3, blacks on 5, 7, 8; E: she pushes the black pawn forward from 5 to 4, once; as it stops the white king falls flat behind the knight (a generated clip from the game's king, try 1 of two), then the chime; so it stays (`tools/build_chess.py`, `assets/source/ship/chess/`, `CHESS` in the config) |
| 15 | The hot tub (deck 11) | Her animation; the hot tub's animation. **Done 2026-12-05**: its water bubbles all the while, the bubbles over the back rim (a generated loop of the game's own tub, try 1; "a bubble bath, not a foam bath"), and it pulses with them; E, she goes to the foot of its steps, climbs them, sits on the rim and lowers herself in (her own clip made on the tub's picture, try 1), soaks with her head back against the rim (soak 2, a loop) while the steam rises (drawn as the funnel's smoke), until any key after a moment, then up onto the rim, turns and walks down the steps facing forward (try 2's start and try 3 of a clip of its own: "rotating her and walking down"); the chime (`tools/build_hot_tub.py`, `assets/source/her/hot-tub/`, `assets/source/ship/hot-tub-water/`, `HOT_TUB` in the config) |
| 16 | The jackpot (deck 7, the casino) | The animation. **Done 2026-12-06**: the user: "the lever has to be on the side of the machine, she has to stand close to it, pull it", the three tangerines falling nearby, not on her. She walks round to the right machine's lever (on its own pivot, where every machine's lever is: the user's word) and pulls it, the knob in her fist frame by frame (her own character's clip by poses, `lever-pull`); she lets go, the reels spin and stop one by one on a tangerine with a ding; the beacon, the marquee and the belly panel flash with bells; three tangerines out of the tray onto the carpet, a bounce, a roll, 22 to 40 px ahead of her; the chime. The lever redrawn chrome with a red knob (the old one, dark on the dark wall, could hardly be seen); the reels keep their three tangerines for good; its glint taken off (the user). The two chip spills either side of it taken out (the user); the third, aft, stays, its logic to be talked over next (`tools/build_jackpot.py`, `src/world/jackpot.js`) |
| 19 | The galley's crate (deck 5, inside the galley) | The crates' look |
| 21 | The cat photo (deck 6, the Photo Gallery) | It does not work at all right now: make it a secret that works (until then it cannot be found, and the win screen's Secrets row cannot reach 18) |
| 26 | The Chapel's ceremony (deck 12) | The picture's logic and placement (`slot_chapel`) |

Each is a step of its own, shown and approved as always (pictures in the chat, then the game). The documents that a
refinement changes are updated with it.

## Settled with the user

- The horn's cord, cabin 8206's desk and Bumbot's bed had `sec_` ids though none is a secret: renamed `horn_cord`,
  `desk`, `bed` (the user, 2026-12-05). Only the eighteen secrets carry `sec_`.
