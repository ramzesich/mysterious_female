# The chip machine's player, and the roulette lady after her (deck 7, the casino)

The secrets' refinements, after 16 (the user, 2026-12-06): the one machine that still spills its chips (`haz_chips_3`,
166.8 m) gets "a similar logic" to the jackpot's. The user's choices, one by one: a guest pulls it (B); an older lady;
on the pair's own stool in its middle, her back to us; Bumbusik passes in front of her (washed with the casino's
people), only the chips trip her; she pulls every couple of seconds and wins half her pulls at random; the chips lie
4 s and go as before; the wait before her next pull counts from the moment they go, or, after a losing pull, from the
reels' stop; she leans from the stool to the right machine's lever (its own, where the jackpot's is).

Then: "Why can't we use this lady?" (the roulette lady, the stand-in on the first rough): she plays the machine, and a
new lady takes her seat at roulette (157.29 m, `amb_player_lady`).

## Pictures

| File | What | PixelLab | Gens | |
|---|---|---|---|---|
| `tries/still-s11.png`, `still-s27.png` | the casino lady's back view edited into an older lady with a coin cup | `8aab31e8-fe8a-41b0-a166-31aeb7cf17b0`, `b34d3d60-324c-45a9-8cf6-62432349e1ad` | 10 | try 1 chosen, then "Remove the cup"; then the roulette lady taken instead |
| `tries/still-s11-seated.png`, `still-s11-nocup.png` | try 1 mirrored (the cup to her left hand), her feet cut (sat, not stood on the seat), the cup out (her free hand mirrored) | by pixels | 0 | the reference for the roulette lady |
| `tries/back-unstooled.png` (= `pull/back-unstooled.png`) | **the slot lady**: the casino lady's own back view, her stool cut off (rows 42 on; row 41 only its outline) | by pixels | 0 | **approved** |
| `tries/roulette-ref11.png` | A: the casino lady's side picture edited into try 1's lady, try 1 as the reference | `5b7b2cda-a424-4aee-9706-7ad3348d18d3` | 5 | |
| `tries/roulette-txt11.png` | **B**: the same from the words alone | `4e3f2f71-2312-41b5-a815-590353dd559f` | 5 | **approved** (the roulette lady) |

## Her pull (`pull/`, game px, on the game's own picture of the spot)

`pull/pins.py` makes the sets from `spot.png` (the renderer's snapshot halved; the pair's top left at 282, 103) with the
pair drawn by the jackpot's pieces (`assets/ship/jackpot/`), as the game will draw this machine: `set-bare.png` (the
lever at rest), `set-down.png` (14 px down), `set-start.png` (her on the stool: `stand-small.png`, the people's build's
0.8), `set-nolever.png`, and the pins of the last two clips on the set without its lever. `cut.py` cuts her out of each
raw frame by what differs from its set (her largest piece, its holes filled); `mend.py` (run after it) mends them;
`preview.py` plays them over the shot with the game's knob in her fist (`%TEMP%/bumbusik-playtest/slotlady/pull.gif`).

| Raw | What | PixelLab | Gens | |
|---|---|---|---|---|
| `peak-s11.png` (`peak-clean.png`: her pixels only, over the set) | the top of her pull: she leans right, her hand on the knob | `09cd0332-23da-4b9c-97ba-6094cd2bc92b` | 5 | used |
| `peak-s27.png` | the same, seed 27 | `ab69c994-0615-447d-9967-c42252333aa5` | 5 | her fist 5 to 8 px off the knob |
| `raw-reach/` | PixMiniMax, `set-start` to `peak-clean`, 8 frames | `88d635fb-7791-44da-8ade-3d9118713841` | 1 | **used**: `reach/` |
| `raw-pull/` | PixMiniMax, `peak-clean` back to `set-start`, 12 frames | `20454498-a5b4-48fe-ac7a-9d01bd3fe335` | 1 | not used: her hand left the knob at its 3rd frame, 13 px from the lever |
| `down-s11.png` | the bottom of the pull: her fist on the knob drawn 14 px down (`peak-down-in.png`) | `10a82052-2827-4069-9a63-37008d0a5923` | 5 | used (`pin-bottom.png`) |
| `down-s27.png` | the same, seed 27 | `cc12677e-927a-4d08-b5cb-aad73ac74152` | 5 | |
| `raw-down/` | PixMiniMax, `pin-top` to `pin-bottom`, 4 frames | `4d1f72e7-9ca0-45f1-835c-8205d542e17d` | 1 | **used**: `down/` |
| `raw-back/` | PixMiniMax, `pin-bottom` to `pin-start`, 8 frames (she lets go, sits back) | `34e9cdaf-a3e3-4795-9d33-8ffd66c3dda6` | 1 | **used**: `back/` |

In all, 44 generations.

**What `mend.py` does, each step checked at 12x:** (1) the lever the generator drew beside her fist taken out; (2) her
level forearm lengthened (its column at x 66 repeated, 1 to 4 px) so that her fist is on the game's knob (crop x 73 to
76, straight down its column); (3) the reels' pixels the cut took in beside her head; (4) in down 2, down 3, down 4,
back 0 one closed fist drawn by pixels round the knob, its red under her knuckles, and the same hand opened flat in
back 1 as she lets go, the forearm one even band from her sleeve (the user: "Fix the wobbly hand on these frames"; of
the copied hand, two finger spikes and holes in the arm); (5) a lone outline pixel under her elbow in down 4 and back 0
(the user's). Approved by the user, 2026-12-06.

**As played** (`preview.py`'s `SEQ`, the knob px under its rest from her fist): reach 0, 1, 2, 3, 5, 8 at 70 ms, 8 held
120; down 1 to 4 at 80 (the knob 5, 10, 12, 12); back 0 (12), back 1 (6: she lets go, it springs up), back 2 to 8 at 90;
2.3 s from sitting to sitting.

## The round

`pull/animatic.py` plays the whole round over the shot by the clock that became the config's `SLOT` (a loss, a win, the
lights, 60 chips poured out of the tray behind her, lying 4 s, flickering, gone): approved 2026-12-06 after the reels'
two corrections, this machine's own (`SLOT_STRIPS` in tools/build_jackpot.py): green sevens ("the 7's should be green")
and its own cherry, two lit balls low on a brown stem ("The cherry looks very close to the 7's", the fifth of five). In
the game: `ChipMachine`, src/world/chips.js; her frames are packed by tools/build_jackpot.py (`slot-lady`).
