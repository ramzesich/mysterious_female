# What happens after: every interaction of hers that leaves a changed state

Asked by the user on 2026-12-06, while refinement 21 (the cat photo) was being designed: "Check every other interaction
of hers that leaves some sort of a changed state ... Give me a table with 'what happens after'. Does the state stay? If
it gets reset, when?" The facts below are read from the code on `refine` at 5c67f8fc. The user: "I feel that this has
to be addressed". It is not decided yet.

**Two rules that hold for every row:**

- **A scare** (a hit, then the fade back to her checkpoint, `respawn()` in `src/scenes/ShipScene.js`) puts back only the
  thing that hit her (`gagEnd`) and drops a tray she carried. Besides, only what a row
  below says a respawn puts back (`world.respawned`: 19, 22, 39); nothing else in the world is reset.
- **A reload:** for now every load is a new game (`DEV_FRESH` in `src/config.js`), so everything is new again. Once
  saving is on for the gift, the rows marked **saved** stay over a reload (`src/save.js`: `broken`, `seen`, `flags`,
  `books`, `loose`, `towelHung`...); the others come back as new.

**A respawn includes a reload** (the user, 2026-12-06: "a respawn has to also include a reload case in itself, logically"):
what a respawn puts back is never saved, so a reload puts it back too.

Rows are numbered once across all the tables.

## A. Secrets that leave a changed state

| # | What she does | What changes | Stays? | Reset when | Saved | Again? |
|---|---|---|---|---|---|---|
| 1 | The chess set (14): she pushes the black pawn | The pawn on its new square, the white king lying flat | For good | Never | Yes (`seen`) | No: E has nothing more |
| 2 | The jackpot (16): she pulls the lever | The reels on three tangerines; three tangerines on the carpet | The reels for good | Never | Yes (`seen`, its flag) | No: once |
| 3 | The galley's crate (19): her dash | Splinters, faded by 1.5 s; its two tangerines lie by it | Gone for good | Never | Yes (`broken`) | No |
| 4 | Deck 11's two crates (19): her dash | As the galley's | Gone for good | Never | Yes (`broken`) | No |
| 5 | Los Lobos' piñata (17): her dash or a lob | Broken, its three tangerines out | Gone for good | Never | Yes (`broken`) | No |
| 6 | The odd book (18) | The reading nook opens | For good | Never | Yes (its flag) | No |
| 7 | Cabin 8206's shower (24) | The towel round her head while she is in the cabin, then hung on the shower door's handle as she leaves | The towel on the handle for good | Her next shower takes it again | Yes (`towelHung`) | Yes |

## B. Secrets that leave nothing changed

Each plays and the world is as it was; she can do it again, the chime only the first time.

| # | Secret | Again? |
|---|---|---|
| 8 | Bliss's dance floor (2) | Yes |
| 9 | The spotlight (3) | Yes |
| 10 | The sea cabin's bed (5) | Yes |
| 11 | The sports court (8) | Yes |
| 12 | The telescope (9) | Yes |
| 13 | The Spinnaker's piano (10) | Yes |
| 14 | The kids' pool's slide (11) | Yes |
| 15 | The captain's door (12) | Yes |
| 16 | The hot tub (15) | Yes |
| 17 | The engraving (22) | Yes |
| 41 | The Medical Center's bell, eye chart and scale (29 to 31, 2026-12-13) | Yes |
| 18 | The bride's bouquet, caught in the Chapel (26; the ceremony watched until 2026-12-17) | The kiss is seen once; the bouquet is thrown again until she has it, on every coming back and after the ending. Caught, the bride's hands stay empty, and a vase with it is on cabin 8206's desk from the catch on. Its picture went to the Sushi Bar, 2026-12-06 |

## C. Things she knocks, breaks, pushes or spills

| # | What she does | What changes | Stays? | Reset when | Saved | Again? |
|---|---|---|---|---|---|---|
| 19 | A towel stack falls (deck 9's, and deck 4's, which this table had missed) | A heap on the floor, the stool beside it | Until her next respawn | A respawn (the user, 2026-12-06: "Respawn"; "Both stacks should behave the same") | No | Yes, once it stands again |
| 20 | She pushes the steward's trolley (deck 9) | It stands at the end it was pushed to | For good | Never | Yes (`cart_free`) | No |
| 21 | She pushes the linen room's laundry cart (near-catch 4) | The cart moved, its pillows scattered on the floor, the vent cover on the floor | For good | Never | Yes (`bb4`) | No |
| 22 | A hop pops a party balloon (deck 8) | That balloon gone | Until her next respawn; after the catch all of them go | A respawn (the user, 2026-12-06: "Respawn") | No | Yes, until the catch |
| 23 | A bump spills her delivery or tray | Its things fly, lie 0.7 s, fade | No | A fresh one at its table at once | No | Yes |
| 24 | Her delivery's top pillow slides off (she stops short) | It lies on the floor | Until she puts it back (E and her crouch) | When she puts it back | No | Yes |
| 25 | She bumps or lands on the art handlers' painting | They drop it, pick it up, go on | No | Their own round | No | Yes |
| 26 | The theatre's popcorn man tips his tub | Popcorn on the aisle's floor | `POPCORN.lie`, then it flickers and goes | Its own clock | No | Yes, every round |
| 27 | Magnum's cork | It lies where it lands | Until she has left it behind | Once she is past | No | Yes |
| 28 | A door bursts, a sprinkler soaks her, the drill's boat comes down, the walkway's tarp wraps her | Each plays and goes back as it was | No | At once, or at her checkpoint | No | Yes |

## D. Things she takes, gives or throws

| # | What she does | What changes | Stays? | Reset when | Saved |
|---|---|---|---|---|---|
| 29 | She throws a tangerine | It lies where it stopped, or is lost to the sea | Until she picks it up | Never | Yes (`loose`) |
| 30 | A tangerine thrown to the gull with Bumbot's owl toy | It drops the owl and is off with the fruit | For good | Never | Yes (its flag) |
| 31 | She gives a book back to the Library | It fills its gap on the shelf | For good | Never | Yes (`books`) |
| 32 | A delivery handed over (the vase, the tea, the pillows) | Delivered, the thanks given | For good | Never | Yes |
| 33 | She lets a folded ladder down | It hangs down | For good | Never | Yes (its flag) |

## E. The near-catches (the story's beats)

Each leaves its place as the scene ended, for good, saved by its flag.

| # | Near-catch | What stays |
|---|---|---|
| 34 | 1, the Seven Seas' pass | The bowl on the floor, its fruit spilled |
| 35 | 2, the Library's aft end | The stand lying in the doorway, the door open |
| 36 | 3, the stage | The hatch open, the lamp low and swinging |
| 37 | 5, the pool | The pool drained |
| 38 | 6, the bridge | The escape hatch open |

## F. Added since the tables were made

| # | What she does | What changes | Stays? | Reset when | Saved | Again? |
|---|---|---|---|---|---|---|
| 39 | The cat photo (21): she looks at it | Bumbot walks out of the photo; it is empty | Until her next respawn | A respawn (or a reload) | No (the secret is) | Yes, once he is back; the chime only the first time |
| 40 | Deck 10 aft's linen cart (28): she folds a towel animal, a tangerine for it | The cart does nothing more (no pulse) | Until her next respawn | A respawn (or a reload; the user, 2026-12-13) | No (the secret is, and the tangerine) | Yes, the next animal; the chime only the first time |

## The pattern so far

- What she sets off for the story, and the secrets that change a thing, stay for good and are saved (1 to 7, 20, 21,
  29 to 38).
- A hazard's mess clears itself (23, 25 to 28), or at her next respawn (19, the towel stacks; 22, the balloons; 39; 40).
