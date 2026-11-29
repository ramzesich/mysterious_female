# Her mishap gags (docs/plan-three-uses.md §1.6, step 4's revision)

Raw PixelLab output, kept so the sheet `assets/sprites/her-mishaps.png` can be rebuilt
(`python tools/build_sprites.py`, `HER_MISHAPS`). Each gag of her with a thing is one state of her
character "Bumbusik (final)" (`ebd5dadc-1318-4717-b0c0-6f429a7a58f0`) with the thing drawn in
(80 x 80 canvas, 10 generations), then animated v3, east, from that state:

| Folder | What | PixelLab |
|---|---|---|
| `ride-vacuum/` | 5b: her riding the robot vacuum, the state's rotations | state `454fc6c8-07dc-478d-a2e4-1692d7a0f5c0` |
| `ride-vacuum/east-small.png` | 5b: the riding picture with the vacuum made smaller (the user: "it looks too big"): the state's east picture, the big vacuum's pixels taken out, the approved small one set under her, she lowered 2 px (approved) | made here, the start of the two clips below |
| `vacuum-ride/` | 5b: the ride, arms up, hair streaming (frame 0 the start picture) | animation `ride-small-vacuum` of her base character, v3 from `east-small.png` |
| `vacuum-sit/` | 5b: caught at the heels, she plops down onto it | animation `sit-on-small-vacuum` of her base character, v3 from her standing with the small vacuum at her heels (frame 0, not used) to `east-small.png` |
| `ride-suitcase/` | 6b: her riding the runaway suitcase, handle up, the game's colours | state `fe79eecf-34e3-4ce8-b3f9-8419d001ba01` |
| `suitcase-sit/` | 6b: bumped at the knees, she sits back onto it | its animation `sit-on-suitcase`, as the vacuum's |
| `suitcase-ride/` | 6b: the ride, clutching her hands | its animation `ride` |
| `suitcase-tip/` | 6b: at the end of the roll it tips; she lands sitting on the floor | its animation `tip-off` |
| `suitcase-dazed/` | 6b's end: she sits dazed beside it, her head wobbling, eyes open, two yellow butterflies circling over her head (the user, 2026-11-17: butterflies added, then "don't add frames with her eyes blinking"); frames 1 to 8 loop, `start.png` the tip's last frame with the butterflies of her own dazed clip set over her head, the start and end it was made from | its animation `suitcase-dazed-wobble` (v3, start = end = `start.png`) |
| `suitcase-dazed-tries/` | Not used: butterflies that flew off (`suitcase-dazed-loop`, `suitcase-dazed`), a loop with her grinning eyes-closed (`suitcase-dazed-ring`, the first shown), one drifting higher (`-ring-2`), one unsmiling (`-stare`) | the same state |
| `paper-tent/` | 4a, first version (approved as a clip, then dropped by the user once seen in the game, 2026-11-16): a paper slid her way, she sits down hard and it flutters over her head (a tent) | animation `paper-tent-end` of her base character, v3 from `paper-start/start-4a.png` (her own standing sprite) toward `end-4a.png` |
| `paper-blanket/` | 4b, first version: onto her belly, the paper floating down in front of her onto her back | `paper-blanket-end`, v3 from `start-4b.png` toward `end-4b.png` |
| `paper-blanket-behind/` | 4b, the same with the paper coming from behind her (the user's pick of the two; in the game in this commit, then dropped with 4a) | `paper-blanket-behind` |
| `paper-behind-sit/` | **4b in the game (approved 2026-11-17; frames 2 to 10, the first three quicker):** the paper slides in from behind under her heel, her leg kicks up forward with it on her sole, she sits down hard, it circles over and lands on her head as a tent (the user's brief: from behind, on her bottom) | `paper-behind-sit-1`, v3 from `start2-4a.png` (her standing on the sliding newspaper B at 10 px) toward `end-4a.png` |
| `paper-front-belly/` | **4a in the game (approved 2026-11-17; the same):** the paper under her front foot skids it back, that leg flies up behind her, she topples onto her belly, the paper carried up and dropped on her back (the user's brief: from the front, on her belly) | `paper-front-belly-3`, v3 from `start2-4b.png` toward `end-4b.png` |
| `paper-front-kick/` | Not used: the first try at the one above, the leg kicked up in front | `paper-front-belly-1` |
| `paper-start/` | The pictures the paper clips were made from: her own standing sprite in an 80 px frame (`start-*`; `start2-*` with the sliding newspaper under her foot), and the targets (`end-*`: the first stills shrunk to her size) | made here |
| `cart-drape/` | **Draped over the porter's bags** (approved 2026-11-17 as 8a's): her arms down the far side, legs kicking. **Since 2026-11-29 only frames 5 to 8 are in the game** (`cart-kick`, 4 a second: faster read as twitching, the user), where a jump ends on his bags facing him; its lead-in from her standing (3: a crouch, 4: a rise) is no longer built (the user: "almost falling on the floor, then hopping on top of the bags") | animation `cart-8a-draped` of her base character, v3 from `cart-start/start-8a.png` (her own standing sprite before the game's own cart, its two atlas pieces) |
| `cart-push/` | **8b:** the cart pushes into her front; she leans into it, back-pedals and sits down hard (her alone: the world's cart follows her) | `cart-8b-backpedal-2`, v3 from `cart-start/start-solo.png` toward `end-8b.png` (8d's first try's sitting frame, its cushion taken out) |
| `cart-drape-run/`, `cart-sit-back/` | **F1 (the user's play, 2026-11-29).** Two lead-ins made from the frame the game shows at the hit, PixMiniMax toward the old clips' own frames (jobs `13ddad50-7c59-46db-b733-d73ce127efe2`, 8a: her run's frame, `cart-start/start-8a-run.png`, to `cart-drape/5.png`; `181b1693-8dde-4a28-9866-143339a87a1f`, 8c: her stand, `start-8c-back.png`, to `cart-sit/6.png`; 8 frames each, 1 generation each; raw in `cart-tries/f1/`). The generator moved the cart up to 15 px: in every frame the game's own cart is laid back and she is moved with it (`cart-start/starts2.py`, `fix_f1.py`). Shown from the floor, the user: "It's a bit better, but it still looks weird. Let's do the floor gags our usual floor gags, as with others. And only the jumps will end on top ... Don't make her go down and then up". **In the game, in a jump onto his bags only:** `cart-land-drape` (`cart-drape-run/` 1 and 2: hung on the stack's front, her legs swinging up; before `cart-kick` when she meets the front going up), `cart-land-sit` (`cart-sit-back/` 3 to 8: on her bottom on the top bag, her legs out, then the old clip's last three). Not used: `cart-drape-run/0`, `cart-sit-back/0` to `2` (the lead-ins from the floor) | as said |
| `cart-sit/` | **Until 2026-11-29 8c's clip, no longer built** (its frames 6 to 8 live on as `cart-sit-back/` 6 to 8). The cart reaches her back; she hops back onto the stack and sits, the top bag on her lap. The generator tossed the top bag into the air twice: here it is taken out, and in frames 1 to 5 the game's own cart is put back under her, her pixels kept by their colours (`cart-start/fix8c.py`); the raw frames are `cart-tries/cart-8c-sit-raw/` | `cart-8c-sit-2`, v3 from `start-8c.png` toward `end-8c.png` (the first try's last frame) |
| `cart-bounce/` | **8d:** she runs into his back, bounces off and sits (her alone) | `cart-8d-bounce-2`, v3 from `start-solo.png` toward `end-8d.png` |
| `cart-start/` | The start pictures and end targets of the four, and the scripts that made them and the composed strips shown to the user (`starts.py`, `fix8c.py`, `compose.py`) | made here |
| `cart-tries/` | Not used: the first tries (8b ended lying flat; 8d drew a cushion, "something soft" in the description; 8c threw the bag up) | the same character |
| `tray-sit/` | **10a and 10b (approved 2026-11-17):** she runs into the breakfast stewardess's tray, reels back and sits, the toast landing on her head and the flower behind her ear; frames 2 to 8 in the game (`tray-sit`). 10b, the tray meeting her back, is the same clip with her turned round to face it (`turn` in `GAGS` trayBack: the user liked it so) | `bf-10a-sit`, v3 from `cart-start/start-solo.png` toward `tray-start/end-10a.png` |
| `tray-start/` | 10a's end picture (her sitting, toast on her head, the flower behind her ear: edit_image_pro_flash of `cart-start/end-8d.png`, its second try) and a crouch taken from a 10b try, an end target for another | made here |
| `tray-tries/` | Not used: the first end picture (the toast a bun), an end pose for 10b that came out bigger than her with the stain on her front, three v3 tries at 10b (one turned to show her back, one hardly moved, one ran), and the pixminimax squirm on the spot that was put in the game and dropped by the user ("looks weird"; `tray-squirm/`) | the same character |
| `trolley-trip/` | **10c (approved 2026-11-17):** her trolley parked, no one just past it, she runs into it and trips over it head first, onto her belly past it; frames 1 to 8 in the game. The trolley it was drawn with is taken out of every frame (`trolley-start/fix10c.py`: inside its box by colour, then loose specks), since the world's own trolley stays and is drawn over her while it plays; its last frame is her mended lying pose (`her/lie-fix/`) | `trolley-10c-trip`, v3 from `trolley-start/start-10c.png` (her standing sprite before the game's own trolley, its front to her) toward `end-10c.png` (her trip's lying frame past it) |
| `trolley-start/` | 10c's start and end pictures and the scripts (`starts.py`, `fix10c.py`) | made here |
| `trolley-tries/` | The raw frames of 10c (`trolley-10c-trip-raw/`), and the unused second try (`trolley-10c-trip-b/`: she stepped up onto the trolley and dived off it) | the same character |

The porter's tip of the cap (8c's end) is his own clip, `assets/source/people/porter/tip/` (his character
`00c30095-76c1-4898-a423-34f740532970`, animation `tip-cap`, v3 from his pushing frame; frames 1 to 8).

The rest of the stewardess's trolley (10d to 10f) are clips she already had: bumped back off it with
the stewardess just past it (8b's `cart-push`), her own trip forward and dazed at her back (10e,
`her/tripfall`, `dazed-lie`), bounced off the stewardess (8d's `cart-bounce`). Her trip's and dazed
loop's lying pose had one leg bent straight up; mended from one edit (`assets/source/her/lie-fix/`,
the user, 2026-11-17). The stewardess's own pushing walk, her hands on the handle:
`assets/source/people/roomservice-push-start/`.

The first two stills of the paper gags (states `7902a37e-18bc-40f0-a669-a788ff8dadfd` "Paper tent" and
`71676d85-d4ae-466c-8b6e-d3cdbf5545ca` "Paper blanket") came out a quarter bigger than her (the user saw
it at once); they are only the targets, shrunk, for clips made from her own sprite, which keep her size.
The sliding newspaper's candidates are in `assets/source/things/newspaper-sliding/`.

The world's own vacuum and suitcase are cut from these same pictures (where she sits on them,
each row filled from its own colours, or the column below it), so that the one that hits her is
the one she rides: `assets/source/things/robot-vacuum.png`, `suitcase-rolling.png`. The vacuum was
then made smaller by taking out its plain middle columns and a plain row of its side (32 x 13 to
22 x 11, nothing resampled), its top line run out to mirror its left end and greyed to `#525460`;
the suitcase keeps the original's rounded corners (all approved by the user, 2026-11-16). The
state's own clips with the big vacuum (`ride`, `sit-on-vacuum`) are on PixelLab, not used.

Tried and not used: a first suitcase state (`56fd2d7c-b0b4-47f1-84ca-334628f115f1`: darker, no
handle, unlike the game's); a map object to complete the vacuum (`18c5fa65-...`: flatter and
lighter than the one she rides).

## The dog's lick (2026-11-17)

`dog-lick/raw/`: PixMiniMax (`28bdde8e-003a-446c-bb65-f8af818d781f`, 1 generation) from
`raw/start.png` (her `dazed-lie/1.png` with the dog's standing picture turned to her at her face, its
feet on her floor) to the same: the dog licks her face. `butterflies.py` puts her butterflies back to
her yellow (the generator drew some purple and teal) and writes `dog-lick/0.png` to `7.png`. In the
sheet as `dog-lick`, on her row 74 as her dazed clip is; played by the dog (`LICK` in
src/world/movers.js).

## The red suitcase's clips (2026-11-26, plan-the-rest §7f, 3)

`redcase-sit/`, `redcase-ride/`, `redcase-tip/`, `redcase-dazed/`: the `suitcase-*` clips' frames with the case turned
burgundy by `tools/recolour_suitcase.py` (the user: "Make two suitcases different colors"; red of four tries: red, teal,
mustard, green), with `assets/source/things/suitcase-rolling-red.png`. No generations; written by the tool, never by hand.
